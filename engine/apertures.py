"""Layer 1: Live archival footage decoding, color grading, grain, and physical aperture masking."""

from __future__ import annotations

import math
import os
from typing import Any, Dict, List, Optional, Tuple

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .easing import clamp, eval_track, integrate_speed_ramp


def _build_grain_bank(
    size: Tuple[int, int],
    count: int = 8,
    seed: int = 1337,
) -> List[np.ndarray]:
    """Pre-bake looping film-grain int16 tiles so per-frame grain costs <1 ms."""
    rng = np.random.default_rng(seed)
    w, h = size
    # Generate at half-res then upscale nearest/bilinear for organic 16mm grain chunkiness
    gw, gh = max(32, w // 2), max(32, h // 2)
    bank: List[np.ndarray] = []
    for _ in range(count):
        base = rng.normal(0.0, 1.0, (gh, gw)).astype(np.float32)
        im = Image.fromarray(np.clip(base * 48.0 + 128.0, 0, 255).astype(np.uint8), mode="L")
        up = im.resize((w, h), Image.Resampling.BILINEAR)
        arr = np.asarray(up, dtype=np.int16) - 128
        bank.append(arr)
    return bank


_GRADE_LUTS: Dict[str, Tuple[np.ndarray, np.ndarray, np.ndarray]] = {}


def _get_grade_luts(preset: str) -> Optional[Tuple[np.ndarray, np.ndarray, np.ndarray]]:
    if preset in _GRADE_LUTS:
        return _GRADE_LUTS[preset]
    x = np.arange(256, dtype=np.float32)
    if preset == "kodachrome":
        # Warm golden highlights, rich teal-cyan shadows, crisp contrast
        hi = np.clip((x - 128.0) / 128.0, 0.0, 1.0)
        lo = np.clip((128.0 - x) / 128.0, 0.0, 1.0)
        lr = np.clip((x - 128.0) * 1.15 + 132.0 + hi * 12.0 - lo * 6.0, 0, 255).astype(np.uint8)
        lg = np.clip((x - 128.0) * 1.12 + 129.0 + hi * 5.0 + lo * 2.0, 0, 255).astype(np.uint8)
        lb = np.clip((x - 128.0) * 1.10 + 122.0 - hi * 10.0 + lo * 8.0, 0, 255).astype(np.uint8)
        _GRADE_LUTS[preset] = (lr, lg, lb)
        return _GRADE_LUTS[preset]
    if preset == "comic_print":
        lc = np.clip((x - 128.0) * 1.20 + 128.0, 0, 255).astype(np.uint8)
        _GRADE_LUTS[preset] = (lc, lc, lc)
        return _GRADE_LUTS[preset]
    if preset == "bw_archival":
        lum = (x - 128.0) * 1.18 + 128.0
        lr = np.clip(lum * 0.99, 0, 255).astype(np.uint8)
        lg = np.clip(lum * 1.00, 0, 255).astype(np.uint8)
        lb = np.clip(lum * 1.02, 0, 255).astype(np.uint8)
        _GRADE_LUTS[preset] = (lr, lg, lb)
        return _GRADE_LUTS[preset]
    if preset == "sepia_cabinet":
        lum = (x - 120.0) * 1.15 + 122.0
        lr = np.clip(lum * 1.06 + 6.0, 0, 255).astype(np.uint8)
        lg = np.clip(lum * 0.96 + 2.0, 0, 255).astype(np.uint8)
        lb = np.clip(lum * 0.84 - 4.0, 0, 255).astype(np.uint8)
        _GRADE_LUTS[preset] = (lr, lg, lb)
        return _GRADE_LUTS[preset]
    return None


def apply_color_grade(
    rgb: np.ndarray,
    preset: str = "none",
    grain_amount: float = 0.0,
    grain_tile: Optional[np.ndarray] = None,
) -> np.ndarray:
    """Ultra-fast LUT color grading + optional pre-baked int16 film grain on an (H, W, 3) uint8 ROI."""
    if preset == "none" and grain_amount <= 1e-4:
        return rgb

    luts = _get_grade_luts(preset)
    if luts is not None:
        lr, lg, lb = luts
        if preset in ("bw_archival", "sepia_cabinet"):
            # Fast integer luma approximation: (77*R + 150*G + 29*B) >> 8
            lum = ((rgb[:, :, 0].astype(np.uint16) * 77 + rgb[:, :, 1].astype(np.uint16) * 150 + rgb[:, :, 2].astype(np.uint16) * 29) >> 8)
            out = np.empty_like(rgb)
            out[:, :, 0] = lr[lum]
            out[:, :, 1] = lg[lum]
            out[:, :, 2] = lb[lum]
        else:
            out = np.empty_like(rgb)
            out[:, :, 0] = lr[rgb[:, :, 0]]
            out[:, :, 1] = lg[rgb[:, :, 1]]
            out[:, :, 2] = lb[rgb[:, :, 2]]
    else:
        out = rgb.copy()

    if grain_amount > 1e-4 and grain_tile is not None:
        h, w = out.shape[:2]
        scale = int(round(grain_amount * 45.0))
        if scale > 0:
            gt = (grain_tile[:h, :w] * scale) // 100
            tmp = out.astype(np.int16) + gt[:, :, None]
            np.clip(tmp, 0, 255, out=tmp)
            out = tmp.astype(np.uint8)

    return out


class VideoSource:
    """Fast PyAV sequential video decoder with speed-ramp, looping, and image fallback."""

    def __init__(
        self,
        path: Optional[str],
        start_offset: float = 0.0,
        loop: bool = True,
        speed_track: Any = 1.0,
    ):
        self.path = path
        self.start_offset = float(start_offset)
        self.loop = bool(loop)
        self.speed_track = speed_track

        self._container: Optional[av.container.InputContainer] = None
        self._stream: Optional[av.video.stream.VideoStream] = None
        self._frame_iter = None
        self._duration: float = 0.0
        self._fps: float = 30.0
        self._curr_t: float = -1.0
        self._curr_img: Optional[Image.Image] = None
        self._next_t: float = -1.0
        self._next_img: Optional[Image.Image] = None
        self._static_img: Optional[Image.Image] = None

        if path and os.path.exists(path):
            ext = os.path.splitext(path)[1].lower()
            if ext in (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"):
                self._static_img = Image.open(path).convert("RGB")
            else:
                self._open_video(path)

    def _open_video(self, path: str) -> None:
        self._container = av.open(path)
        self._stream = self._container.streams.video[0]
        self._stream.thread_type = "AUTO"
        if self._stream.average_rate:
            self._fps = float(self._stream.average_rate)
        if self._container.duration is not None:
            self._duration = float(self._container.duration) / av.time_base
        elif self._stream.duration is not None and self._stream.time_base is not None:
            self._duration = float(self._stream.duration * self._stream.time_base)
        self._seek_to(self.start_offset)

    def _seek_to(self, target_t: float) -> None:
        if self._container is None or self._stream is None:
            return
        ts = max(0, int(target_t / float(self._stream.time_base)))
        try:
            self._container.seek(ts, stream=self._stream, backward=True, any_frame=False)
        except Exception:
            self._container.seek(0)
        self._frame_iter = self._container.decode(self._stream)
        self._curr_t = -1.0
        self._curr_img = None
        self._next_t = -1.0
        self._next_img = None

    def _pull_next(self) -> bool:
        if self._frame_iter is None:
            return False
        try:
            frame = next(self._frame_iter)
            pts = float(frame.pts * frame.time_base) if frame.pts is not None else (self._next_t + 1.0 / self._fps)
            self._curr_t, self._curr_img = self._next_t, self._next_img
            self._next_t = pts
            self._next_img = frame.to_image().convert("RGB")
            return True
        except StopIteration:
            return False

    def get_frame(self, timeline_t: float) -> Image.Image:
        """Return RGB PIL.Image corresponding to timeline time `timeline_t`."""
        if self._static_img is not None:
            return self._static_img
        if self._container is None:
            # Fallback synthetic archival test frame if no path provided
            return self._synthetic_frame(timeline_t)

        src_t = integrate_speed_ramp(self.speed_track, timeline_t, self.start_offset)
        if self.loop and self._duration > 0.05:
            src_t = src_t % self._duration

        # If target went backwards or jumped far ahead, seek
        if self._curr_t >= 0 and (src_t < self._curr_t - 0.05 or src_t > self._next_t + 2.0):
            self._seek_to(src_t)

        # Advance sequentially until _next_t >= src_t
        while self._next_t < src_t:
            if not self._pull_next():
                if self.loop:
                    self._seek_to(0.0)
                    if not self._pull_next():
                        break
                    # Avoid infinite loop if src_t >= duration
                    if self._next_t >= src_t or self._duration <= 0.05:
                        break
                    break
                else:
                    break

        if self._curr_img is not None and abs(src_t - self._curr_t) < abs(self._next_t - src_t):
            return self._curr_img
        if self._next_img is not None:
            return self._next_img
        if self._curr_img is not None:
            return self._curr_img
        return self._synthetic_frame(timeline_t)

    def _synthetic_frame(self, t: float) -> Image.Image:
        w, h = 480, 480
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        v = 110 + 45 * np.sin(x * 0.025 + t * 3.0) * np.cos(y * 0.025 - t * 2.0)
        arr = np.stack([v * 1.05, v * 0.98, v * 0.92], axis=-1)
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")

    def close(self) -> None:
        if self._container is not None:
            try:
                self._container.close()
            except Exception:
                pass
            self._container = None


def cover_crop_resize(
    img: Image.Image,
    target_w: int,
    target_h: int,
    zoom: float = 1.0,
    focus_x: float = 0.5,
    focus_y: float = 0.5,
) -> Image.Image:
    """Aspect-ratio-preserving cover crop with sub-frame punch-in zoom (zero distortion)."""
    sw, sh = img.size
    target_aspect = target_w / max(1, target_h)
    src_aspect = sw / max(1, sh)

    if src_aspect > target_aspect:
        crop_h = sh
        crop_w = sh * target_aspect
    else:
        crop_w = sw
        crop_h = sw / target_aspect

    z = max(1.0, float(zoom))
    crop_w /= z
    crop_h /= z

    cx = sw * clamp(focus_x, 0.0, 1.0)
    cy = sh * clamp(focus_y, 0.0, 1.0)

    x0 = clamp(cx - crop_w * 0.5, 0.0, max(0.0, sw - crop_w))
    y0 = clamp(cy - crop_h * 0.5, 0.0, max(0.0, sh - crop_h))
    box = (x0, y0, x0 + crop_w, y0 + crop_h)
    return img.resize((target_w, target_h), Image.Resampling.BILINEAR, box=box)


def _jagged_polygon(
    pts: List[Tuple[float, float]],
    jitter_px: float = 7.0,
    segment_len: float = 14.0,
    seed: int = 42,
) -> List[Tuple[float, float]]:
    """Subdivide polygon edges with deterministic paper-tear jagged displacement."""
    rng = np.random.default_rng(seed)
    out: List[Tuple[float, float]] = []
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy)
        steps = max(2, int(dist / max(4.0, segment_len)))
        nx, ny = (-dy / max(1e-6, dist)), (dx / max(1e-6, dist))
        for s in range(steps):
            u = s / steps
            px = x0 + dx * u
            py = y0 + dy * u
            if s > 0:
                # Asymmetric ragged tear bias
                disp = float(rng.uniform(-jitter_px, jitter_px))
                px += nx * disp
                py += ny * disp
            out.append((px, py))
    return out


class PhysicalAperture:
    """Pre-baked physical aperture mask + rim/bevel overlay + optional radial lens LUT."""

    def __init__(self, cfg: Dict[str, Any], canvas_w: int, canvas_h: int):
        self.cfg = cfg
        self.canvas_w = canvas_w
        self.canvas_h = canvas_h
        self.shape = str(cfg.get("shape", "rect")).lower()
        self.grade = str(cfg.get("grade", "none")).lower()
        self.grain_amount = float(cfg.get("grain", 0.0))
        self.focus_x = float(cfg.get("focus_x", 0.5))
        self.focus_y = float(cfg.get("focus_y", 0.5))
        self.zoom_track = cfg.get("punch_in", cfg.get("zoom", 1.0))

        self.video = VideoSource(
            path=cfg.get("source"),
            start_offset=float(cfg.get("start_offset", 0.0)),
            loop=bool(cfg.get("loop", True)),
            speed_track=cfg.get("speed_ramp", 1.0),
        )

        # Bounding box in canvas pixels: (x0, y0, w, h)
        self.bbox: Tuple[int, int, int, int] = (0, 0, canvas_w, canvas_h)
        self.mask_l: Image.Image  # L mode (w, h)
        self.rim_rgba: Optional[Image.Image] = None  # Foreground physical rim/bevel (w, h)
        self._barrel_map: Optional[Tuple[np.ndarray, np.ndarray]] = None

        self._bake_geometry()
        bw, bh = self.bbox[2], self.bbox[3]
        self._grain_bank = _build_grain_bank((bw, bh), count=8, seed=int(cfg.get("seed", 1337))) if self.grain_amount > 1e-4 else []

    def _norm_rect(self) -> Tuple[int, int, int, int]:
        rect = self.cfg.get("rect", [0.25, 0.30, 0.50, 0.36])
        x0 = int(round(rect[0] * self.canvas_w))
        y0 = int(round(rect[1] * self.canvas_h))
        w = max(16, int(round(rect[2] * self.canvas_w)))
        h = max(16, int(round(rect[3] * self.canvas_h)))
        return x0, y0, w, h

    def _bake_geometry(self) -> None:
        cw, ch = self.canvas_w, self.canvas_h

        if self.shape == "custom_mask_png" and self.cfg.get("mask_path"):
            m = Image.open(self.cfg["mask_path"]).convert("L")
            if m.size != (cw, ch):
                m = m.resize((cw, ch), Image.Resampling.BILINEAR)
            bb = m.getbbox() or (0, 0, cw, ch)
            self.bbox = (bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1])
            self.mask_l = m.crop(bb)
            return

        if self.shape == "brass_loupe":
            cx = int(round(float(self.cfg.get("cx", 0.5)) * cw))
            cy = int(round(float(self.cfg.get("cy", 0.45)) * ch))
            radius = int(round(float(self.cfg.get("radius", 0.22)) * cw))
            bezel_w = int(round(float(self.cfg.get("bezel_px", max(14, radius * 0.11)))))
            pad = bezel_w + 18
            x0 = max(0, cx - radius - pad)
            y0 = max(0, cy - radius - pad)
            x1 = min(cw, cx + radius + pad)
            y1 = min(ch, cy + radius + pad)
            bw, bh = max(32, x1 - x0), max(32, y1 - y0)
            self.bbox = (x0, y0, bw, bh)
            lcx, lcy = cx - x0, cy - y0

            # Crisp anti-aliased circular mask (2x supersampled)
            m2 = Image.new("L", (bw * 2, bh * 2), 0)
            d2 = ImageDraw.Draw(m2)
            r2 = radius * 2
            d2.ellipse([lcx * 2 - r2, lcy * 2 - r2, lcx * 2 + r2, lcy * 2 + r2], fill=255)
            self.mask_l = m2.resize((bw, bh), Image.Resampling.LANCZOS)

            # Precompute subtle convex lens radial magnification LUT
            lens_strength = float(self.cfg.get("lens_strength", 0.16))
            if abs(lens_strength) > 1e-4:
                yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
                nx = (xx - lcx) / max(1.0, float(radius))
                ny = (yy - lcy) / max(1.0, float(radius))
                r2_arr = nx * nx + ny * ny
                # Convex magnifier pulls center outward (sample closer to center)
                scale = 1.0 - lens_strength * np.clip(1.0 - r2_arr, 0.0, 1.0)
                sx = np.clip(np.round(lcx + (xx - lcx) * scale), 0, bw - 1).astype(np.int32)
                sy = np.clip(np.round(lcy + (yy - lcy) * scale), 0, bh - 1).astype(np.int32)
                self._barrel_map = (sy, sx)

            # Pre-bake glass specular bevel + machined brass loupe bezel ring
            if bool(self.cfg.get("draw_rim", True)):
                rim = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
                yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
                dx = xx - lcx
                dy = yy - lcy
                dist = np.hypot(dx, dy)
                ang = np.arctan2(dy, dx)

                arr = np.zeros((bh, bw, 4), dtype=np.float32)

                # Inner glass lens bevel vignette & specular crescent
                in_glass = dist <= radius
                r_norm = dist / max(1.0, float(radius))
                # Soft inner bevel darkening near edge
                edge_dark = np.clip((r_norm - 0.80) / 0.20, 0.0, 1.0) ** 1.6
                arr[in_glass, 3] = np.maximum(arr[in_glass, 3], edge_dark[in_glass] * 115.0)
                # Specular glass arc upper-left
                spec = (
                    np.exp(-((r_norm - 0.84) / 0.06) ** 2)
                    * np.clip(np.cos(ang + 2.35), 0.0, 1.0) ** 3.0
                )
                spec_mask = in_glass & (spec > 0.02)
                arr[spec_mask, 0] = 248.0
                arr[spec_mask, 1] = 252.0
                arr[spec_mask, 2] = 255.0
                arr[spec_mask, 3] = np.clip(arr[spec_mask, 3] + spec[spec_mask] * 185.0, 0, 255)

                # Machined brass bezel ring
                in_bezel = (dist >= radius - 1.5) & (dist <= radius + bezel_w)
                if np.any(in_bezel):
                    t_b = (dist[in_bezel] - radius) / max(1.0, float(bezel_w))
                    # Curved machined metal profile + directional studio highlight
                    profile = np.sin(t_b * math.pi)
                    sheen = 0.62 + 0.38 * np.cos(ang[in_bezel] * 2.0 + 1.2)
                    knurl = 0.94 + 0.06 * np.sin(ang[in_bezel] * 72.0) * (t_b > 0.55)
                    lit = np.clip((0.35 + 0.75 * profile) * sheen * knurl, 0.15, 1.25)
                    arr[in_bezel, 0] = np.clip(182.0 * lit, 0, 255)
                    arr[in_bezel, 1] = np.clip(146.0 * lit, 0, 255)
                    arr[in_bezel, 2] = np.clip(78.0 * lit, 0, 255)
                    arr[in_bezel, 3] = 255.0

                # Subtle drop shadow outside brass ring
                in_shadow = (dist > radius + bezel_w) & (dist < radius + bezel_w + 14)
                if np.any(in_shadow):
                    st = 1.0 - (dist[in_shadow] - (radius + bezel_w)) / 14.0
                    arr[in_shadow, 3] = (st ** 2.0) * 110.0

                rim = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")
                self.rim_rgba = rim
            return

        if self.shape in ("torn_polygon", "polygon"):
            raw_pts = self.cfg.get("points")
            if not raw_pts:
                # Default center comic panel window
                x0, y0, w, h = self._norm_rect()
                pts = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
            else:
                pts = [(p[0] * cw, p[1] * ch) for p in raw_pts]

            is_torn = self.shape == "torn_polygon"
            seed = int(self.cfg.get("seed", 77))
            jitter = float(self.cfg.get("tear_jitter_px", 10.0)) if is_torn else 0.0
            tear_border = float(self.cfg.get("tear_border_px", 16.0)) if is_torn else 0.0

            inner_pts = _jagged_polygon(pts, jitter_px=jitter, segment_len=16.0, seed=seed) if is_torn else pts

            xs = [p[0] for p in inner_pts]
            ys = [p[1] for p in inner_pts]
            pad = int(tear_border + jitter + 22)
            bx0 = max(0, int(min(xs)) - pad)
            by0 = max(0, int(min(ys)) - pad)
            bx1 = min(cw, int(max(xs)) + pad)
            by1 = min(ch, int(max(ys)) + pad)
            bw, bh = max(32, bx1 - bx0), max(32, by1 - by0)
            self.bbox = (bx0, by0, bw, bh)

            local_inner = [(x - bx0, y - by0) for x, y in inner_pts]
            m2 = Image.new("L", (bw * 2, bh * 2), 0)
            ImageDraw.Draw(m2).polygon([(x * 2, y * 2) for x, y in local_inner], fill=255)
            self.mask_l = m2.resize((bw, bh), Image.Resampling.LANCZOS)

            if is_torn and bool(self.cfg.get("draw_rim", True)):
                # Outer ragged white Bristol-board tear edge + drop shadow
                cx = sum(x for x, _ in local_inner) / len(local_inner)
                cy = sum(y for _, y in local_inner) / len(local_inner)
                rng = np.random.default_rng(seed + 99)
                outer_pts = []
                for px, py in local_inner:
                    vx, vy = px - cx, py - cy
                    d = max(1.0, math.hypot(vx, vy))
                    ext = tear_border * float(rng.uniform(0.55, 1.35))
                    outer_pts.append((px + vx / d * ext, py + vy / d * ext))

                rim = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
                # Drop shadow under torn paper edge
                shad = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
                ImageDraw.Draw(shad).polygon([(x + 4, y + 6) for x, y in outer_pts], fill=(0, 0, 0, 125))
                shad = shad.filter(ImageFilter.GaussianBlur(radius=6))

                # Paper ring = outer_mask minus inner_mask
                outer_m = Image.new("L", (bw, bh), 0)
                ImageDraw.Draw(outer_m).polygon(outer_pts, fill=255)
                paper_ring_arr = np.clip(
                    np.asarray(outer_m, dtype=np.int16) - np.asarray(self.mask_l, dtype=np.int16),
                    0,
                    255,
                ).astype(np.uint8)
                # Subtle fibrous off-white paper color with inner shadow bevel
                paper_rgb = np.zeros((bh, bw, 4), dtype=np.uint8)
                paper_rgb[:, :, 0] = 242
                paper_rgb[:, :, 1] = 239
                paper_rgb[:, :, 2] = 232
                paper_rgb[:, :, 3] = paper_ring_arr
                paper_im = Image.fromarray(paper_rgb, mode="RGBA")

                # Punch hole out of shadow so footage inside isn't darkened except right at edge
                inv_inner = Image.fromarray(255 - np.asarray(self.mask_l, dtype=np.uint8), mode="L")
                shad_a = np.minimum(np.asarray(shad.split()[3]), np.asarray(inv_inner))
                shad.putalpha(Image.fromarray(shad_a, mode="L"))

                rim = Image.alpha_composite(shad, paper_im)
                # Subtle inner shadow cast onto footage from torn paper lip
                inner_edge = self.mask_l.filter(ImageFilter.GaussianBlur(radius=5))
                lip_a = np.clip(
                    (np.asarray(self.mask_l, dtype=np.int16) - np.asarray(inner_edge, dtype=np.int16)) * 2,
                    0,
                    120,
                ).astype(np.uint8)
                lip = Image.new("RGBA", (bw, bh), (10, 10, 14, 0))
                lip.putalpha(Image.fromarray(lip_a, mode="L"))
                self.rim_rgba = Image.alpha_composite(rim, lip)
            return

        # Default: rect or beveled_glass
        x0, y0, w, h = self._norm_rect()
        rad = int(round(float(self.cfg.get("corner_radius", 8 if self.shape == "beveled_glass" else 0))))
        self.bbox = (x0, y0, w, h)

        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        if rad > 0:
            d.rounded_rectangle([0, 0, w - 1, h - 1], radius=rad, fill=255)
        else:
            d.rectangle([0, 0, w - 1, h - 1], fill=255)
        self.mask_l = m

        if self.shape == "beveled_glass" and bool(self.cfg.get("draw_rim", True)):
            bevel = int(self.cfg.get("bevel_px", 10))
            rim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            rd = ImageDraw.Draw(rim)
            # Crisp light top/left bevel, dark bottom/right bevel
            rd.line([(0, 0), (w - 1, 0), (w - 1 - bevel, bevel), (bevel, bevel)], fill=(255, 255, 255, 85), width=2)
            rd.line([(0, 0), (0, h - 1), (bevel, h - 1 - bevel), (bevel, bevel)], fill=(255, 255, 255, 65), width=2)
            rd.line([(0, h - 1), (w - 1, h - 1), (w - 1 - bevel, h - 1 - bevel), (bevel, h - 1 - bevel)], fill=(0, 0, 0, 110), width=2)
            rd.line([(w - 1, 0), (w - 1, h - 1), (w - 1 - bevel, h - 1 - bevel), (w - 1 - bevel, bevel)], fill=(0, 0, 0, 95), width=2)
            # Subtle studio diagonal glass reflection sheen
            sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sheen)
            sd.polygon(
                [(int(w * 0.05), 0), (int(w * 0.42), 0), (0, int(h * 0.36)), (0, int(h * 0.14))],
                fill=(235, 244, 255, 36),
            )
            sheen = sheen.filter(ImageFilter.GaussianBlur(radius=6))
            rim = Image.alpha_composite(rim, sheen)
            # Mask rim to aperture shape
            ra = np.minimum(np.asarray(rim.split()[3]), np.asarray(self.mask_l))
            rim.putalpha(Image.fromarray(ra, mode="L"))
            self.rim_rgba = rim

    def render_into(
        self,
        canvas: Image.Image,
        t: float,
        frame_idx: int,
        dx: float = 0.0,
        dy: float = 0.0,
    ) -> None:
        """Decode, grade, mask, and composite the archival footage onto `canvas` in place."""
        x0, y0, bw, bh = self.bbox
        src_img = self.video.get_frame(t)
        zoom = eval_track(self.zoom_track, t, 1.0)
        fitted = cover_crop_resize(src_img, bw, bh, zoom=zoom, focus_x=self.focus_x, focus_y=self.focus_y)

        # Optional radial convex lens warp (brass loupe)
        if self._barrel_map is not None or self.grade != "none" or self.grain_amount > 1e-4:
            arr = np.asarray(fitted, dtype=np.uint8)
            if self._barrel_map is not None:
                sy, sx = self._barrel_map
                arr = arr[sy, sx]
            tile = self._grain_bank[frame_idx % len(self._grain_bank)] if self._grain_bank else None
            arr = apply_color_grade(arr, preset=self.grade, grain_amount=self.grain_amount, grain_tile=tile)
            fitted = Image.fromarray(arr, mode="RGB")

        px = int(round(x0 + dx))
        py = int(round(y0 + dy))

        # Paste masked archival footage cleanly onto canvas
        canvas.paste(fitted, (px, py), self.mask_l)

        # Overlay physical rim/bevel/paper tear if present
        if self.rim_rgba is not None:
            if canvas.mode == "RGBA":
                canvas.alpha_composite(self.rim_rgba, (px, py))
            else:
                canvas.paste(self.rim_rgba, (px, py), self.rim_rgba)

    def close(self) -> None:
        self.video.close()
