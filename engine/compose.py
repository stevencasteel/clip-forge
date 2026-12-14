"""Core 9:16 4-layer video production engine (1080x1920, 30/60 fps, CPU-optimized).

Usage:
    python3 -m engine.compose episode_config.json --out /tmp/render.mp4
    python3 -m engine.compose episode_config.json --out /tmp/draft.mp4 --draft
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import multiprocessing
import os
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageChops

from .apertures import PhysicalAperture, cover_crop_resize
from .diegetic_fx import build_diegetic_module
from .easing import clamp, eval_track, handheld_drift, impact_shake


def _solve_perspective_coeffs(
    dst_pts: List[Tuple[float, float]],
    src_pts: List[Tuple[float, float]],
) -> Tuple[float, ...]:
    """Solve 8-parameter projective homography mapping dst (output) -> src (input) for PIL."""
    mat = []
    rhs = []
    for (xd, yd), (xs, ys) in zip(dst_pts, src_pts):
        mat.append([xd, yd, 1.0, 0.0, 0.0, 0.0, -xs * xd, -xs * yd])
        mat.append([0.0, 0.0, 0.0, xd, yd, 1.0, -ys * xd, -ys * yd])
        rhs.append(xs)
        rhs.append(ys)
    a = np.asarray(mat, dtype=np.float64)
    b = np.asarray(rhs, dtype=np.float64)
    res = np.linalg.solve(a, b)
    return tuple(float(v) for v in res)


def apply_camera_transform(
    img: Image.Image,
    zoom: float = 1.0,
    pan_x_px: float = 0.0,
    pan_y_px: float = 0.0,
    rotate_deg: float = 0.0,
    tilt_x: float = 0.0,
    tilt_y: float = 0.0,
) -> Image.Image:
    """Fast C-backed 2.5D camera transform (zoom, pan, rotate, optional perspective tilt).

    `tilt_x` / `tilt_y` in [-0.18, 0.18] create crisp 2.5D perspective pitch/yaw tilt.
    """
    if (
        abs(zoom - 1.0) < 1e-4
        and abs(pan_x_px) < 0.25
        and abs(pan_y_px) < 0.25
        and abs(rotate_deg) < 0.02
        and abs(tilt_x) < 1e-4
        and abs(tilt_y) < 1e-4
    ):
        return img

    w, h = img.size
    cx, cy = w * 0.5, h * 0.5
    inv_z = 1.0 / max(0.1, float(zoom))

    # Ultra-fast SIMD crop-resize path when no rotation or 2.5D tilt is active (~45 ms vs ~100 ms)
    if abs(rotate_deg) < 0.06 and abs(tilt_x) < 1e-4 and abs(tilt_y) < 1e-4 and zoom >= 1.0:
        crop_w = w * inv_z
        crop_h = h * inv_z
        x0 = clamp(cx - pan_x_px * inv_z - crop_w * 0.5, 0.0, max(0.0, w - crop_w))
        y0 = clamp(cy - pan_y_px * inv_z - crop_h * 0.5, 0.0, max(0.0, h - crop_h))
        return img.resize((w, h), Image.Resampling.BILINEAR, box=(x0, y0, x0 + crop_w, y0 + crop_h))

    rad = math.radians(-rotate_deg)
    cos_a = math.cos(rad) * inv_z
    sin_a = math.sin(rad) * inv_z

    if abs(tilt_x) < 1e-4 and abs(tilt_y) < 1e-4:
        # Fast PIL AFFINE mapping output (x, y) -> input (xs, ys)
        tx = cx - pan_x_px * inv_z - (cos_a * cx - sin_a * cy)
        ty = cy - pan_y_px * inv_z - (sin_a * cx + cos_a * cy)
        return img.transform(
            (w, h),
            Image.Transform.AFFINE,
            (cos_a, -sin_a, tx, sin_a, cos_a, ty),
            resample=Image.Resampling.BILINEAR,
        )

    # 2.5D perspective tilt: warp 4 output corners through zoom/rotate/pan + trapezoid foreshortening
    dst_pts = [(0.0, 0.0), (float(w), 0.0), (float(w), float(h)), (0.0, float(h))]
    tx_k = clamp(tilt_x, -0.18, 0.18)
    ty_k = clamp(tilt_y, -0.18, 0.18)
    # Perspective inset corners in normalized [-1, 1] plane
    norm_corners = [
        (-1.0 + max(0.0, ty_k) + max(0.0, -tx_k), -1.0 + max(0.0, tx_k) + max(0.0, -ty_k)),
        (1.0 - max(0.0, ty_k) - max(0.0, tx_k), -1.0 + max(0.0, -tx_k) + max(0.0, -ty_k)),
        (1.0 - max(0.0, -ty_k) - max(0.0, tx_k), 1.0 - max(0.0, -tx_k) - max(0.0, ty_k)),
        (-1.0 + max(0.0, -ty_k) + max(0.0, -tx_k), 1.0 - max(0.0, tx_k) - max(0.0, ty_k)),
    ]
    src_pts: List[Tuple[float, float]] = []
    for nx, ny in norm_corners:
        ox = nx * cx
        oy = ny * cy
        sx = cx + (cos_a * ox - sin_a * oy) - pan_x_px * inv_z
        sy = cy + (sin_a * ox + cos_a * oy) - pan_y_px * inv_z
        src_pts.append((sx, sy))

    coeffs = _solve_perspective_coeffs(dst_pts, src_pts)
    return img.transform((w, h), Image.Transform.PERSPECTIVE, coeffs, resample=Image.Resampling.BILINEAR)


def _blend_paste(
    canvas: Image.Image,
    sprite_rgba: Image.Image,
    x: int,
    y: int,
    opacity: float = 1.0,
    blend_mode: str = "normal",
) -> None:
    """Fast clipped compositing with opacity and blend mode (normal/multiply/screen/add)."""
    if opacity <= 1e-3:
        return
    dw, dh = canvas.size
    sw, sh = sprite_rgba.size
    if x >= dw or y >= dh or x + sw <= 0 or y + sh <= 0:
        return
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(sw, dw - x), min(sh, dh - y)
    dx0, dy0 = max(0, x), max(0, y)
    dx1, dy1 = dx0 + (sx1 - sx0), dy0 + (sy1 - sy0)

    patch = sprite_rgba if (sx0 == 0 and sy0 == 0 and sx1 == sw and sy1 == sh) else sprite_rgba.crop((sx0, sy0, sx1, sy1))

    if blend_mode == "normal" and opacity >= 0.995:
        canvas.paste(patch, (dx0, dy0), patch)
        return

    base = np.asarray(canvas.crop((dx0, dy0, dx1, dy1)), dtype=np.float32)
    fg = np.asarray(patch, dtype=np.float32)
    a = (fg[:, :, 3:4] / 255.0) * float(clamp(opacity, 0.0, 1.0))
    fg_rgb = fg[:, :, :3]

    if blend_mode == "multiply":
        blended = (base * fg_rgb) / 255.0
        out = base * (1.0 - a) + blended * a
    elif blend_mode == "screen":
        blended = 255.0 - ((255.0 - base) * (255.0 - fg_rgb)) / 255.0
        out = base * (1.0 - a) + blended * a
    elif blend_mode == "add":
        out = base + fg_rgb * a
    else:
        out = base * (1.0 - a) + fg_rgb * a

    canvas.paste(Image.fromarray(np.clip(out, 0.0, 255.0).astype(np.uint8), mode="RGB"), (dx0, dy0))


# ---------------------------------------------------------------------------
# Layer wrappers (pre-loaded & cached in RAM for fast per-frame execution)
# ---------------------------------------------------------------------------
class StillPlateLayer:
    """Layer 2: Background/midground/foreground static still or transparent cutout PNG."""

    def __init__(self, cfg: Dict[str, Any], canvas_w: int, canvas_h: int):
        self.cfg = cfg
        self.w = canvas_w
        self.h = canvas_h
        self.depth = float(cfg.get("depth", 1.0))
        self.fit = str(cfg.get("fit", "cover" if cfg.get("type") == "plate" else "native")).lower()
        self.blend_mode = str(cfg.get("blend_mode", "normal")).lower()
        self.start = float(cfg.get("start", 0.0))
        self.end = float(cfg.get("end", 1e9))

        path = str(cfg["path"])
        raw = Image.open(path)
        if self.fit == "cover":
            # Pre-scale slightly oversized if parallax/zoom will move it cleanly
            overscan = float(cfg.get("overscan", 1.0))
            tw = max(canvas_w, int(round(canvas_w * overscan)))
            th = max(canvas_h, int(round(canvas_h * overscan)))
            if raw.mode == "RGBA":
                # Keep alpha if cutout plate
                self.base_img = raw.resize((tw, th), Image.Resampling.LANCZOS)
            else:
                self.base_img = cover_crop_resize(raw.convert("RGB"), tw, th)
        else:
            rgba = raw.convert("RGBA")
            target_w_norm = cfg.get("width_norm")
            if target_w_norm is not None:
                tw = max(8, int(round(float(target_w_norm) * canvas_w)))
                th = max(8, int(round(rgba.height * (tw / max(1, rgba.width)))))
                rgba = rgba.resize((tw, th), Image.Resampling.LANCZOS)
            self.base_img = rgba

    def render(self, canvas: Image.Image, t: float, cam: Dict[str, float]) -> None:
        if t < self.start or t > self.end:
            return
        opacity = eval_track(self.cfg.get("opacity", 1.0), t, 1.0)
        if opacity <= 1e-3:
            return

        scale = eval_track(self.cfg.get("scale", 1.0), t, 1.0)
        rot = eval_track(self.cfg.get("rotation", 0.0), t, 0.0)
        x_norm = eval_track(self.cfg.get("x", 0.5), t, 0.5)
        y_norm = eval_track(self.cfg.get("y", 0.5), t, 0.5)

        # Parallax response relative to hero depth=1.0 (camera master transform handles depth=1.0)
        rel_d = self.depth - 1.0
        px_shift = cam["pan_x_px"] * rel_d
        py_shift = cam["pan_y_px"] * rel_d
        z_scale = scale * (1.0 + (cam["zoom"] - 1.0) * rel_d)

        img = self.base_img
        if self.fit == "cover" and img.mode == "RGB" and abs(rot) < 0.05 and abs(z_scale - 1.0) < 1e-3 and abs(px_shift) < 0.5 and abs(py_shift) < 0.5 and opacity >= 0.995 and self.blend_mode == "normal":
            # Fast direct paste for static base plate
            ox = (self.w - img.width) // 2
            oy = (self.h - img.height) // 2
            canvas.paste(img, (ox, oy))
            return

        if abs(z_scale - 1.0) > 0.004:
            nw = max(4, int(round(img.width * z_scale)))
            nh = max(4, int(round(img.height * z_scale)))
            img = img.resize((nw, nh), Image.Resampling.BILINEAR)
        if abs(rot) > 0.05:
            img = img.rotate(rot, resample=Image.Resampling.BILINEAR, expand=True)

        cx = int(round(x_norm * self.w + px_shift))
        cy = int(round(y_norm * self.h + py_shift))
        x0 = cx - img.width // 2
        y0 = cy - img.height // 2

        if img.mode == "RGB" and opacity >= 0.995 and self.blend_mode == "normal":
            canvas.paste(img, (x0, y0))
        else:
            if img.mode != "RGBA":
                img = img.convert("RGBA")
            _blend_paste(canvas, img, x0, y0, opacity=opacity, blend_mode=self.blend_mode)


class PuppetSequenceLayer:
    """Layer 3: Multi-frame NB3 transparent PNG sequence played at tactile 6-12 fps stop-motion cadence
    inside smooth 30/60 fps camera moves and parallax!
    """

    def __init__(self, cfg: Dict[str, Any], canvas_w: int, canvas_h: int):
        self.cfg = cfg
        self.w = canvas_w
        self.h = canvas_h
        self.depth = float(cfg.get("depth", 1.15))
        self.cadence_fps = float(cfg.get("cadence_fps", 8.0))
        self.mode = str(cfg.get("mode", "loop")).lower()  # loop | pingpong | hold | triggers
        self.triggers: List[Dict[str, Any]] = list(cfg.get("triggers", []))
        self.blend_mode = str(cfg.get("blend_mode", "normal")).lower()
        self.start = float(cfg.get("start", 0.0))
        self.end = float(cfg.get("end", 1e9))

        frame_paths: List[str] = []
        if isinstance(cfg.get("frames"), list):
            frame_paths = [str(p) for p in cfg["frames"]]
        elif cfg.get("glob"):
            frame_paths = sorted(glob.glob(str(cfg["glob"])))

        target_w_norm = cfg.get("width_norm")
        self.frames: List[Image.Image] = []
        for p in frame_paths:
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert("RGBA")
            if target_w_norm is not None:
                tw = max(8, int(round(float(target_w_norm) * canvas_w)))
                th = max(8, int(round(im.height * (tw / max(1, im.width)))))
                im = im.resize((tw, th), Image.Resampling.LANCZOS)
            self.frames.append(im)

    def _select_frame_idx(self, t: float) -> int:
        n = len(self.frames)
        if n <= 1:
            return 0
        if self.mode == "triggers" and self.triggers:
            active = 0
            for tr in self.triggers:
                if t >= float(tr.get("t", 0.0)):
                    active = int(tr.get("frame", 0))
            return active % n

        dt = max(0.0, t - self.start)
        step = int(math.floor(dt * max(0.5, self.cadence_fps)))
        if self.mode == "hold":
            return min(step, n - 1)
        if self.mode == "pingpong":
            cycle = max(1, (n - 1) * 2)
            pos = step % cycle
            return pos if pos < n else (cycle - pos)
        return step % n

    def render(self, canvas: Image.Image, t: float, cam: Dict[str, float]) -> None:
        if not self.frames or t < self.start or t > self.end:
            return
        opacity = eval_track(self.cfg.get("opacity", 1.0), t, 1.0)
        if opacity <= 1e-3:
            return

        sp = self.frames[self._select_frame_idx(t)]
        scale = eval_track(self.cfg.get("scale", 1.0), t, 1.0)
        rot = eval_track(self.cfg.get("rotation", 0.0), t, 0.0)
        x_norm = eval_track(self.cfg.get("x", 0.5), t, 0.5)
        y_norm = eval_track(self.cfg.get("y", 0.5), t, 0.5)

        rel_d = self.depth - 1.0
        px_shift = cam["pan_x_px"] * rel_d
        py_shift = cam["pan_y_px"] * rel_d
        z_scale = scale * (1.0 + (cam["zoom"] - 1.0) * rel_d)

        if abs(z_scale - 1.0) > 0.004:
            sp = sp.resize((max(4, int(round(sp.width * z_scale))), max(4, int(round(sp.height * z_scale)))), Image.Resampling.BILINEAR)
        if abs(rot) > 0.05:
            sp = sp.rotate(rot, resample=Image.Resampling.BILINEAR, expand=True)

        cx = int(round(x_norm * self.w + px_shift))
        cy = int(round(y_norm * self.h + py_shift))
        _blend_paste(canvas, sp, cx - sp.width // 2, cy - sp.height // 2, opacity=opacity, blend_mode=self.blend_mode)


# ---------------------------------------------------------------------------
# Main 4-Layer Compositor
# ---------------------------------------------------------------------------
class ClipCompositor:
    """Data-driven 4-layer vertical video compositor."""

    def __init__(self, config: Dict[str, Any], draft: bool = False):
        self.cfg = config
        out_cfg = config.get("output", {})
        scale_div = 2 if draft else 1
        self.w = int(out_cfg.get("width", 1080)) // scale_div
        self.h = int(out_cfg.get("height", 1920)) // scale_div
        self.fps = int(out_cfg.get("fps", 30)) if not draft else min(24, int(out_cfg.get("fps", 30)))
        self.duration = float(out_cfg.get("duration", 3.0))
        self.crf = int(out_cfg.get("crf", 18 if not draft else 23))
        self.preset = str(out_cfg.get("preset", "veryfast"))
        self.bg_color = tuple(out_cfg.get("bg_color", [18, 18, 22]))

        self.cam_cfg = config.get("camera", {})
        self.post_cfg = config.get("post_fx", {})

        # Pre-instantiate ordered layer stack
        self.layers: List[Tuple[str, Any, Dict[str, Any]]] = []
        for lcfg in config.get("layers", []):
            ltype = str(lcfg.get("type", "still")).lower()
            if ltype in ("plate", "still", "cutout"):
                self.layers.append(("still", StillPlateLayer(lcfg, self.w, self.h), lcfg))
            elif ltype == "aperture_video":
                self.layers.append(("aperture", PhysicalAperture(lcfg, self.w, self.h), lcfg))
            elif ltype == "puppet_sequence":
                self.layers.append(("puppet", PuppetSequenceLayer(lcfg, self.w, self.h), lcfg))
            elif ltype == "diegetic_fx":
                self.layers.append(("diegetic", build_diegetic_module(lcfg, self.w, self.h), lcfg))
            else:
                raise ValueError(f"Unsupported layer type: {ltype!r}")

        # Pre-bake optional global post-FX assets (C-level PIL multiply/blend + FFmpeg SIMD grain)
        self._grain_amount = float(self.post_cfg.get("film_grain", 0.0))
        self._vignette_img = self._bake_vignette(float(self.post_cfg.get("vignette", 0.0)))
        self._flash_frames: List[Dict[str, Any]] = list(self.post_cfg.get("flash_frames", []))
        self._flash_solids: Dict[Tuple[int, int, int], Image.Image] = {}
        for fl in self._flash_frames:
            col = tuple(int(c) for c in fl.get("color", [255, 250, 240])[:3])
            if col not in self._flash_solids:
                self._flash_solids[col] = Image.new("RGB", (self.w, self.h), col)

    def _bake_vignette(self, strength: float) -> Optional[Image.Image]:
        if strength <= 1e-4:
            return None
        # Bake at 1/4 res and upscale smoothly for instant init + C-level ImageChops.multiply
        sw, sh = max(32, self.w // 4), max(32, self.h // 4)
        yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
        nx = (xx / sw - 0.5) * 2.0
        ny = (yy / sh - 0.5) * 2.0
        r2 = nx * nx + ny * ny
        vig = np.clip(1.0 - strength * np.clip(r2 - 0.35, 0.0, 2.0) * 0.55, 0.25, 1.0)
        v_u8 = (vig * 255.0).astype(np.uint8)
        im_l = Image.fromarray(v_u8, mode="L").resize((self.w, self.h), Image.Resampling.BILINEAR)
        return Image.merge("RGB", (im_l, im_l, im_l))

    def _eval_camera(self, t: float) -> Dict[str, float]:
        zoom = eval_track(self.cam_cfg.get("zoom", 1.0), t, 1.0)
        pan_x = eval_track(self.cam_cfg.get("pan_x", 0.0), t, 0.0) * self.w
        pan_y = eval_track(self.cam_cfg.get("pan_y", 0.0), t, 0.0) * self.h
        rot = eval_track(self.cam_cfg.get("rotate_deg", 0.0), t, 0.0)
        tilt_x = eval_track(self.cam_cfg.get("tilt_x", 0.0), t, 0.0)
        tilt_y = eval_track(self.cam_cfg.get("tilt_y", 0.0), t, 0.0)

        h_dx, h_dy, h_rot = handheld_drift(
            t,
            amp_px=float(self.cam_cfg.get("handheld_amp_px", 0.0)),
            rot_deg=float(self.cam_cfg.get("handheld_rot_deg", 0.0)),
        )
        i_dx, i_dy, i_rot = impact_shake(t, self.cam_cfg.get("impact_shakes", []))

        return {
            "zoom": zoom,
            "pan_x_px": pan_x + h_dx + i_dx,
            "pan_y_px": pan_y + h_dy + i_dy,
            "rotate_deg": rot + h_rot + i_rot,
            "tilt_x": tilt_x,
            "tilt_y": tilt_y,
        }

    def render_frame(self, frame_idx: int) -> Image.Image:
        t = frame_idx / float(self.fps)
        cam = self._eval_camera(t)
        canvas = Image.new("RGB", (self.w, self.h), self.bg_color)

        for kind, obj, lcfg in self.layers:
            if kind == "still":
                obj.render(canvas, t, cam)
            elif kind == "aperture":
                start = float(lcfg.get("start", 0.0))
                end = float(lcfg.get("end", 1e9))
                if start <= t <= end:
                    rel_d = float(lcfg.get("depth", 1.0)) - 1.0
                    obj.render_into(
                        canvas,
                        t,
                        frame_idx,
                        dx=cam["pan_x_px"] * rel_d,
                        dy=cam["pan_y_px"] * rel_d,
                    )
            elif kind == "puppet":
                obj.render(canvas, t, cam)
            elif kind == "diegetic":
                if not bool(lcfg.get("post_camera", False)):
                    canvas = obj.render(canvas, t)

        # Master 2.5D camera transform (zoom, pan, rotate, perspective tilt, micro-shake)
        canvas = apply_camera_transform(
            canvas,
            zoom=cam["zoom"],
            pan_x_px=cam["pan_x_px"],
            pan_y_px=cam["pan_y_px"],
            rotate_deg=cam["rotate_deg"],
            tilt_x=cam["tilt_x"],
            tilt_y=cam["tilt_y"],
        )

        # Optional screen-locked diegetic modules (e.g. post_camera=True HUD / title overlays)
        for kind, obj, lcfg in self.layers:
            if kind == "diegetic" and bool(lcfg.get("post_camera", False)):
                canvas = obj.render(canvas, t)

        # Global post-FX (native C PIL multiply vignette + blend flash; film grain runs in FFmpeg SIMD!)
        if self._vignette_img is not None:
            canvas = ImageChops.multiply(canvas, self._vignette_img)
        if self._flash_frames:
            for fl in self._flash_frames:
                ft = float(fl.get("t", 0.0))
                fdur = max(0.03, float(fl.get("dur", 0.10)))
                if ft <= t <= ft + fdur:
                    u = 1.0 - (t - ft) / fdur
                    fa = clamp(u * float(fl.get("alpha", 0.65)), 0.0, 1.0)
                    col = tuple(int(c) for c in fl.get("color", [255, 250, 240])[:3])
                    canvas = Image.blend(canvas, self._flash_solids[col], fa)

        return canvas

    def _build_ffmpeg_cmd(self, out_path: str, audio_path: Optional[str]) -> List[str]:
        eff_audio = audio_path or self.cfg.get("output", {}).get("audio_path")
        cmd = [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{self.w}x{self.h}",
            "-r",
            str(self.fps),
            "-i",
            "pipe:0",
        ]
        if eff_audio and os.path.exists(eff_audio):
            cmd += ["-i", eff_audio, "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k", "-shortest"]
        else:
            cmd += ["-an"]

        # Offload cohesive analog film grain to FFmpeg's C-SIMD noise filter (0 ms Python cost!)
        if self._grain_amount > 1e-4:
            alls = max(2, min(28, int(round(self._grain_amount * 36.0))))
            cmd += ["-vf", f"noise=alls={alls}:allf=t+u"]

        cmd += [
            "-c:v",
            "libx264",
            "-preset",
            self.preset,
            "-crf",
            str(self.crf),
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            out_path,
        ]
        return cmd

    def render_to_mp4(
        self,
        out_path: str,
        audio_path: Optional[str] = None,
        extract_times: Optional[List[float]] = None,
        extract_dir: Optional[str] = None,
        workers: int = 1,
    ) -> Dict[str, Any]:
        """Stream rendered frames directly to FFmpeg libx264 pipe (supports multi-worker rendering)."""
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        total_frames = max(1, int(round(self.duration * self.fps)))
        cmd = self._build_ffmpeg_cmd(out_path, audio_path)

        extract_indices: Dict[int, float] = {}
        if extract_times and extract_dir:
            os.makedirs(extract_dir, exist_ok=True)
            for ts in extract_times:
                fidx = int(clamp(round(ts * self.fps), 0, total_frames - 1))
                extract_indices[fidx] = ts

        t_start = time.perf_counter()
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        saved_frames: List[str] = []

        try:
            assert proc.stdin is not None
            if workers > 1 and total_frames >= 24:
                # Close parent video handles before spawning workers; each worker initializes once
                self.close()
                draft_flag = (self.w != int(self.cfg.get("output", {}).get("width", 1080)))
                chunk_size = 10
                chunks = [
                    list(range(start_i, min(total_frames, start_i + chunk_size)))
                    for start_i in range(0, total_frames, chunk_size)
                ]
                ctx = multiprocessing.get_context("spawn")
                with ctx.Pool(
                    processes=workers,
                    initializer=_worker_init,
                    initargs=(self.cfg, draft_flag),
                ) as pool:
                    for batch in pool.imap(_worker_render_batch, chunks):
                        for fidx, raw_bytes in batch:
                            proc.stdin.write(raw_bytes)
                            if fidx in extract_indices and extract_dir:
                                fp = os.path.join(extract_dir, f"frame_{extract_indices[fidx]:.2f}s.png")
                                Image.frombytes("RGB", (self.w, self.h), raw_bytes).save(fp)
                                saved_frames.append(fp)
            else:
                for i in range(total_frames):
                    frame = self.render_frame(i)
                    proc.stdin.write(frame.tobytes())
                    if i in extract_indices and extract_dir:
                        fp = os.path.join(extract_dir, f"frame_{extract_indices[i]:.2f}s.png")
                        frame.save(fp)
                        saved_frames.append(fp)

            proc.stdin.close()
            ret = proc.wait()
            if ret != 0:
                raise RuntimeError(f"FFmpeg exited with status {ret}")
        finally:
            self.close()

        elapsed = time.perf_counter() - t_start
        achieved_fps = total_frames / max(1e-6, elapsed)
        proj_60s = (60.0 * self.fps) / max(1e-6, achieved_fps)
        return {
            "out_path": out_path,
            "resolution": f"{self.w}x{self.h}",
            "fps": self.fps,
            "workers": workers,
            "total_frames": total_frames,
            "duration_sec": self.duration,
            "elapsed_sec": round(elapsed, 2),
            "render_fps": round(achieved_fps, 2),
            "projected_60s_sec": round(proj_60s, 1),
            "extracted_frames": saved_frames,
        }

    def close(self) -> None:
        for kind, obj, _ in self.layers:
            if kind == "aperture":
                obj.close()


# Persistent worker compositor for multiprocessing pool
_WORKER_COMP: Optional[ClipCompositor] = None


def _worker_init(cfg: Dict[str, Any], draft: bool) -> None:
    global _WORKER_COMP
    _WORKER_COMP = ClipCompositor(cfg, draft=draft)


def _worker_render_batch(frame_indices: List[int]) -> List[Tuple[int, bytes]]:
    assert _WORKER_COMP is not None
    return [(fi, _WORKER_COMP.render_frame(fi).tobytes()) for fi in frame_indices]


def main() -> None:
    parser = argparse.ArgumentParser(description="clip-forge 9:16 4-layer video compositor")
    parser.add_argument("config", help="Path to episode JSON config")
    parser.add_argument("--out", required=True, help="Output MP4 path (keep outside git repo!)")
    parser.add_argument("--audio", default=None, help="Optional mixed audio WAV/MP3/M4A to mux")
    parser.add_argument("--draft", action="store_true", help="Fast half-res 540x960 preview render")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 1) - 1), help="Parallel render workers")
    parser.add_argument("--extract-frames", default="", help="Comma-separated timestamps (sec) to save PNGs")
    parser.add_argument("--extract-dir", default="", help="Directory for extracted preview PNGs")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as fh:
        cfg = json.load(fh)

    extract_times = [float(x.strip()) for x in args.extract_frames.split(",") if x.strip()] if args.extract_frames else None
    extract_dir = args.extract_dir or (os.path.dirname(os.path.abspath(args.out)) if extract_times else None)

    comp = ClipCompositor(cfg, draft=args.draft)
    stats = comp.render_to_mp4(
        out_path=args.out,
        audio_path=args.audio,
        extract_times=extract_times,
        extract_dir=extract_dir,
        workers=max(1, int(args.workers)),
    )
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
