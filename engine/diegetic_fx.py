"""Layer 4: Procedural diegetic writing & motion-graphics modules synced to Whisper words.json.

Modules:
  1. ComicInkCMYKModule      (#01 Alan Moore)  — hand-inked brush reveal, CMYK micro-slip,
                                                 halftone starbursts, non-photo blue pencil marks.
  2. GreasePencilSlideModule (#02 Carl Jung)   — waxy red Chinagraph strokes on glass,
                                                 35mm slide-mount mechanical slam, optical glass filter.
  3. CalligraphySephirotModule (#03 Manly Hall)— dip-pen ink-mask reveal, brass plate stamp,
                                                 backlit Sephirot jewel glow, brass specular glint.
"""

from __future__ import annotations

import json
import math
import os
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from .easing import clamp, ease, eval_track

# ---------------------------------------------------------------------------
# Font discovery (fallbacks guaranteed on Ubuntu 24.04)
# ---------------------------------------------------------------------------
FONT_PRESETS: Dict[str, List[str]] = {
    "comic": [
        "/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "swiss": [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "grease": [
        "/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "calligraphy": [
        "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ],
    "brass_serif": [
        "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ],
    "mono": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    ],
}

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}


def load_font(style_or_path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (style_or_path, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    candidates = [style_or_path] if os.path.exists(style_or_path) else FONT_PRESETS.get(style_or_path, FONT_PRESETS["swiss"])
    for path in candidates:
        if os.path.exists(path):
            f = ImageFont.truetype(path, size=size)
            _FONT_CACHE[key] = f
            return f
    f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


# ---------------------------------------------------------------------------
# Whisper / Gemini Transcribe words.json loader
# ---------------------------------------------------------------------------
def load_words_json(path: Optional[str]) -> List[Dict[str, Any]]:
    """Load word timestamps from Whisper or scripts/parse_aistudio.py JSON formats."""
    if not path or not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    raw_words: List[Dict[str, Any]] = []
    if isinstance(data, list):
        raw_words = data
    elif isinstance(data, dict):
        if isinstance(data.get("words"), list):
            raw_words = data["words"]
        elif isinstance(data.get("segments"), list):
            for seg in data["segments"]:
                if isinstance(seg.get("words"), list):
                    raw_words.extend(seg["words"])
    out: List[Dict[str, Any]] = []
    for w in raw_words:
        txt = str(w.get("word", w.get("text", ""))).strip()
        if not txt:
            continue
        out.append({
            "word": txt,
            "start": float(w.get("start", 0.0)),
            "end": float(w.get("end", float(w.get("start", 0.0)) + 0.25)),
        })
    return out


def group_words_into_cues(
    words: List[Dict[str, Any]],
    max_words: int = 3,
    max_gap: float = 0.45,
    time_offset: float = 0.0,
) -> List[Dict[str, Any]]:
    """Group raw word timestamps into punchy 1-3 word kinetic phrases."""
    cues: List[Dict[str, Any]] = []
    buf: List[Dict[str, Any]] = []
    for w in words:
        s = w["start"] - time_offset
        e = w["end"] - time_offset
        if e < 0.0:
            continue
        item = {"word": w["word"], "start": max(0.0, s), "end": max(0.05, e)}
        if buf and (len(buf) >= max_words or (item["start"] - buf[-1]["end"]) > max_gap or buf[-1]["word"].endswith((".", "!", "?", "—"))):
            cues.append({
                "text": " ".join(x["word"] for x in buf),
                "start": buf[0]["start"],
                "end": buf[-1]["end"],
                "hold_until": item["start"],
            })
            buf = []
        buf.append(item)
    if buf:
        cues.append({
            "text": " ".join(x["word"] for x in buf),
            "start": buf[0]["start"],
            "end": buf[-1]["end"],
            "hold_until": buf[-1]["end"] + 0.65,
        })
    return cues


# ---------------------------------------------------------------------------
# Shared fast compositing & procedural texture helpers
# ---------------------------------------------------------------------------
def _paste_rgba_clipped(dst: Image.Image, src: Image.Image, x: int, y: int) -> None:
    """Fast clipped alpha paste of an RGBA sprite onto an RGB or RGBA canvas."""
    dw, dh = dst.size
    sw, sh = src.size
    if x >= dw or y >= dh or x + sw <= 0 or y + sh <= 0:
        return
    sx0 = max(0, -x)
    sy0 = max(0, -y)
    sx1 = min(sw, dw - x)
    sy1 = min(sh, dh - y)
    dx0 = max(0, x)
    dy0 = max(0, y)
    patch = src if (sx0 == 0 and sy0 == 0 and sx1 == sw and sy1 == sh) else src.crop((sx0, sy0, sx1, sy1))
    if dst.mode == "RGBA":
        dst.alpha_composite(patch, (dx0, dy0))
    else:
        dst.paste(patch, (dx0, dy0), patch)


def _add_rgba_clipped(dst_rgb: Image.Image, glow_rgba: Image.Image, x: int, y: int, strength: float = 1.0) -> None:
    """Fast ROI additive glow compositing (premultiplied by glow alpha * strength)."""
    if strength <= 1e-3:
        return
    dw, dh = dst_rgb.size
    sw, sh = glow_rgba.size
    if x >= dw or y >= dh or x + sw <= 0 or y + sh <= 0:
        return
    sx0 = max(0, -x)
    sy0 = max(0, -y)
    sx1 = min(sw, dw - x)
    sy1 = min(sh, dh - y)
    dx0 = max(0, x)
    dy0 = max(0, y)
    dx1 = dx0 + (sx1 - sx0)
    dy1 = dy0 + (sy1 - sy0)

    base = np.asarray(dst_rgb.crop((dx0, dy0, dx1, dy1)), dtype=np.float32)
    gpatch = np.asarray(glow_rgba.crop((sx0, sy0, sx1, sy1)), dtype=np.float32)
    a = (gpatch[:, :, 3:4] / 255.0) * float(strength)
    out = np.clip(base + gpatch[:, :, :3] * a, 0.0, 255.0).astype(np.uint8)
    dst_rgb.paste(Image.fromarray(out, mode="RGB"), (dx0, dy0))


def apply_cmyk_slip(
    canvas: Image.Image,
    shift_px: float,
    angle_deg: float = -18.0,
    strength: float = 0.72,
) -> Image.Image:
    """Blazing-fast subtractive CMYK print-plate micro-slip on an RGB canvas (~5 ms at 1080x1920)."""
    if abs(shift_px) < 1.0 or strength <= 1e-3:
        return canvas
    rad = math.radians(angle_deg)
    cx = int(round(math.cos(rad) * shift_px))
    cy = int(round(math.sin(rad) * shift_px))
    mx = int(round(-math.cos(rad + 1.1) * shift_px * 0.85))
    my = int(round(-math.sin(rad + 1.1) * shift_px * 0.85))
    yx = int(round(math.sin(rad) * shift_px * 0.75))
    yy = int(round(-math.cos(rad) * shift_px * 0.75))

    r, g, b = canvas.split()
    r_sh = ImageChops.offset(r, cx, cy) if (cx or cy) else r
    g_sh = ImageChops.offset(g, mx, my) if (mx or my) else g
    b_sh = ImageChops.offset(b, yx, yy) if (yx or yy) else b
    shifted = Image.merge("RGB", (r_sh, g_sh, b_sh))
    s = clamp(strength, 0.0, 1.0)
    return shifted if s >= 0.99 else Image.blend(canvas, shifted, s)


def _progressive_brush_reveal(
    sprite: Image.Image,
    progress: float,
    angle_slope: float = 0.28,
    feather_px: int = 22,
    edge_noise: Optional[np.ndarray] = None,
) -> Image.Image:
    """Slice-reveal an RGBA sprite left-to-right with an organic angled nib/brush edge."""
    if progress >= 0.999:
        return sprite
    if progress <= 0.001:
        return Image.new("RGBA", sprite.size, (0, 0, 0, 0))

    w, h = sprite.size
    arr = np.asarray(sprite, dtype=np.uint8).copy()
    yy = np.arange(h, dtype=np.float32)[:, None]
    xx = np.arange(w, dtype=np.float32)[None, :]

    # Angled pen/brush sweep frontier
    sweep_w = w + abs(angle_slope) * h + feather_px * 2
    front = progress * sweep_w - feather_px
    pos = xx + angle_slope * (yy - h * 0.5)
    if edge_noise is not None:
        pos = pos + edge_noise[:h, :w]

    mask = np.clip((front - pos) / max(1.0, float(feather_px)), 0.0, 1.0)
    arr[:, :, 3] = (arr[:, :, 3].astype(np.float32) * mask).astype(np.uint8)
    return Image.fromarray(arr, mode="RGBA")


def _make_organic_noise_field(w: int, h: int, amp: float = 10.0, seed: int = 11) -> np.ndarray:
    """Pre-baked smooth organic bristle/edge jitter field for brush/nib reveals."""
    rng = np.random.default_rng(seed)
    small = rng.uniform(-amp, amp, (max(4, h // 8), max(4, w // 12))).astype(np.float32)
    im = Image.fromarray(np.clip((small / max(1e-5, amp)) * 127.0 + 128.0, 0, 255).astype(np.uint8), mode="L")
    up = im.resize((w, h), Image.Resampling.BILINEAR)
    return ((np.asarray(up, dtype=np.float32) - 128.0) / 127.0) * amp


# ===========================================================================
# MODULE 1: #01 ALAN MOORE — Comic Brush-Ink, CMYK Slip, Halftone & Non-Photo Blue
# ===========================================================================
class ComicInkCMYKModule:
    """Hand-inked comic lettering reveal, CMYK registration micro-slip,
    halftone starbursts, registration crosshairs, and non-photo blue pencil marks.
    """

    def __init__(self, cfg: Dict[str, Any], canvas_w: int, canvas_h: int):
        self.cfg = cfg
        self.w = canvas_w
        self.h = canvas_h
        self.font_path = str(cfg.get("font", "comic"))
        self.default_angle = float(cfg.get("angle_deg", -6.5))

        # Load cues from explicit config or auto-build from words_json
        self.cues: List[Dict[str, Any]] = list(cfg.get("cues", []))
        words_path = cfg.get("words_json")
        if not self.cues and words_path:
            words = load_words_json(words_path)
            grouped = group_words_into_cues(
                words,
                max_words=int(cfg.get("max_words", 2)),
                time_offset=float(cfg.get("time_offset", 0.0)),
            )
            for idx, g in enumerate(grouped):
                self.cues.append({
                    "text": g["text"].upper(),
                    "start": g["start"],
                    "end": g["end"],
                    "hold_until": g["hold_until"],
                    "x": float(cfg.get("default_x", 0.5)),
                    "y": float(cfg.get("default_y", 0.78)),
                    "size": int(cfg.get("font_size", 84)),
                    "angle": self.default_angle + ((-1.5) if idx % 2 else 1.5),
                    "starburst": (idx % 3 == 0),
                    "blue_underline": True,
                })

        self.cmyk_pulses: List[Dict[str, Any]] = list(cfg.get("cmyk_pulses", []))
        self.base_cmyk_drift: float = float(cfg.get("base_cmyk_drift_px", 0.0))
        self.draw_reg_marks: bool = bool(cfg.get("registration_marks", True))

        self._baked_cues: List[Dict[str, Any]] = []
        self._starburst_sprite: Optional[Image.Image] = None
        self._reg_sprites: List[Tuple[int, int, Image.Image]] = []
        self._bake_all()

    def _bake_halftone_starburst(self, radius: int = 190) -> Image.Image:
        """Pre-bake a comic Ben-Day halftone starburst sprite."""
        size = radius * 2
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cx = cy = radius
        # 18-point comic burst polygon
        pts: List[Tuple[float, float]] = []
        n_spikes = 18
        for i in range(n_spikes * 2):
            ang = (i * math.pi) / n_spikes
            r = radius * (0.94 if i % 2 == 0 else (0.50 + 0.08 * math.sin(i * 1.7)))
            pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
        # Black ink outline + acid chartreuse/cyan comic fill
        d.polygon(pts, fill=(134, 219, 102, 235), outline=(18, 18, 22, 255), width=6)

        # Overlay rotated Ben-Day dot screen inside polygon
        yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
        # Rotate grid 30 deg
        rx = (xx - cx) * 0.866 - (yy - cy) * 0.5
        ry = (xx - cx) * 0.5 + (yy - cy) * 0.866
        pitch = 13.0
        gx = (rx % pitch) - pitch * 0.5
        gy = (ry % pitch) - pitch * 0.5
        dist_dot = np.hypot(gx, gy)
        rad_from_center = np.hypot(xx - cx, yy - cy) / radius
        dot_r = 1.6 + 3.0 * np.clip(rad_from_center, 0.0, 1.0)
        is_dot = dist_dot < dot_r

        arr = np.asarray(im, dtype=np.uint8).copy()
        inside = arr[:, :, 3] > 200
        m = inside & is_dot
        # Deeper comic magenta/emerald Ben-Day dots
        arr[m, 0] = (arr[m, 0] * 0.45).astype(np.uint8)
        arr[m, 1] = (arr[m, 1] * 0.72).astype(np.uint8)
        arr[m, 2] = np.clip(arr[m, 2] * 0.55 + 40, 0, 255).astype(np.uint8)
        return Image.fromarray(arr, mode="RGBA")

    def _bake_registration_marks(self) -> List[Tuple[int, int, Image.Image]]:
        """Pre-bake tiny localized CMYK crop crosshairs + swatch bar (<0.3 ms/frame to paste!)."""
        ink = (225, 228, 232, 165)
        r = 14
        cs = 56
        c_mid = cs // 2
        cross = Image.new("RGBA", (cs, cs), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cross)
        cd.ellipse([c_mid - r, c_mid - r, c_mid + r, c_mid + r], outline=ink, width=2)
        cd.line([(c_mid - r - 10, c_mid), (c_mid + r + 10, c_mid)], fill=ink, width=2)
        cd.line([(c_mid, c_mid - r - 10), (c_mid, c_mid + r + 10)], fill=ink, width=2)

        sprites: List[Tuple[int, int, Image.Image]] = []
        for cx, cy in [
            (int(self.w * 0.08), int(self.h * 0.07)),
            (int(self.w * 0.92), int(self.h * 0.07)),
            (int(self.w * 0.08), int(self.h * 0.93)),
            (int(self.w * 0.92), int(self.h * 0.93)),
        ]:
            sprites.append((cx - c_mid, cy - c_mid, cross))

        # Mini CMYK print registration swatch strip at bottom-left margin
        bar = Image.new("RGBA", (100, 20), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bar)
        swatches = [
            (0, 174, 239, 210),   # C
            (236, 0, 140, 210),   # M
            (255, 242, 0, 210),   # Y
            (24, 24, 28, 220),    # K
        ]
        for i, col in enumerate(swatches):
            bd.rectangle([2 + i * 24, 2, 2 + i * 24 + 20, 18], fill=col, outline=(240, 240, 240, 140), width=1)
        sprites.append((int(self.w * 0.14), int(self.h * 0.922), bar))
        return sprites

    def _bake_comic_word_sprite(self, cue: Dict[str, Any], idx: int) -> Dict[str, Any]:
        text = str(cue.get("text", "")).strip()
        font_size = int(cue.get("size", 82))
        font = load_font(self.font_path, font_size)
        fill_color = tuple(cue.get("fill", [235, 52, 46, 255]))  # Punchy vermilion-red comic ink
        outline_color = tuple(cue.get("outline", [18, 16, 20, 255]))
        shadow_color = tuple(cue.get("shadow", [34, 178, 122, 245]))  # Emerald halftone shadow
        paper_bg = bool(cue.get("sticker_box", True))

        lines = text.split("\n")
        dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        line_metrics = []
        max_lw = 0
        total_lh = 0
        line_gap = int(font_size * 0.14)
        for ln in lines:
            bb = dummy.textbbox((0, 0), ln, font=font, stroke_width=6)
            lw = bb[2] - bb[0]
            lh = bb[3] - bb[1]
            line_metrics.append((ln, lw, lh, bb[0], bb[1]))
            max_lw = max(max_lw, lw)
            total_lh += lh + line_gap
        total_lh = max(1, total_lh - line_gap)

        pad_x = int(font_size * 0.55)
        pad_y = int(font_size * 0.42)
        sw = max_lw + pad_x * 2 + 28
        sh = total_lh + pad_y * 2 + 36
        sprite = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        d = ImageDraw.Draw(sprite)

        if paper_bg:
            # Offset emerald halftone shadow box + Bristol paper comic plaque
            bx0, by0 = 14, 14
            bx1, by1 = sw - 22, sh - 26
            d.rectangle([bx0 + 12, by0 + 12, bx1 + 12, by1 + 12], fill=shadow_color, outline=outline_color, width=4)
            d.rectangle([bx0, by0, bx1, by1], fill=(246, 244, 236, 252), outline=outline_color, width=5)

        # Slight CMYK registration ghost under the comic ink
        cy = pad_y
        for ln, lw, lh, ox, oy in line_metrics:
            tx = (sw - 8 - lw) // 2 - ox
            ty = cy - oy
            # Cyan + Yellow subtle ink misregistration behind black outline
            d.text((tx - 4, ty - 2), ln, font=font, fill=(0, 174, 239, 130))
            d.text((tx + 4, ty + 2), ln, font=font, fill=(255, 226, 0, 130))
            # Thick ink drop shadow
            d.text((tx + 5, ty + 6), ln, font=font, fill=outline_color, stroke_width=5, stroke_fill=outline_color)
            # Hand-inked bold fill + crisp black ink contour
            d.text((tx, ty), ln, font=font, fill=fill_color, stroke_width=5, stroke_fill=outline_color)
            cy += lh + line_gap

        # Micro ink splatter dots around edges (tactile brush-pen finish)
        rng = np.random.default_rng(400 + idx * 17)
        for _ in range(14):
            sx = int(rng.uniform(18, sw - 24))
            sy = int(rng.uniform(12, sh - 22))
            rr = int(rng.integers(2, 5))
            d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=outline_color)

        # Optional non-photo blue editorial pencil underline underneath!
        blue_sprite = None
        if bool(cue.get("blue_underline", True)):
            bw = sw
            bh = 44
            blue_sprite = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
            bd = ImageDraw.Draw(blue_sprite)
            nb_col = (72, 178, 228, 225)  # Authentic non-photo blue pencil
            # Double hand-drawn slightly arched editorial underline
            for line_i, y_base in enumerate([16, 28]):
                pts = []
                steps = 18
                for s in range(steps + 1):
                    u = s / steps
                    px = 24 + u * (bw - 52)
                    py = y_base - 4.0 * math.sin(u * math.pi) + float(rng.uniform(-1.8, 1.8))
                    pts.append((px, py))
                bd.line(pts, fill=nb_col, width=5 if line_i == 0 else 3, joint="curve")
            # Pencil grain break-up
            barr = np.asarray(blue_sprite, dtype=np.uint8).copy()
            grain = rng.uniform(0.55, 1.0, (bh, bw))
            barr[:, :, 3] = (barr[:, :, 3].astype(np.float32) * grain).astype(np.uint8)
            blue_sprite = Image.fromarray(barr, mode="RGBA")

        angle = float(cue.get("angle", self.default_angle))
        noise = _make_organic_noise_field(sw, sh, amp=14.0, seed=700 + idx)

        final_sprite = sprite.rotate(angle, resample=Image.Resampling.BILINEAR, expand=True) if abs(angle) > 0.1 else sprite
        final_blue = (
            blue_sprite.rotate(angle, resample=Image.Resampling.BILINEAR, expand=True)
            if (blue_sprite is not None and abs(angle) > 0.1)
            else blue_sprite
        )

        return {
            "cue": cue,
            "sprite": sprite,
            "final_sprite": final_sprite,
            "blue_sprite": blue_sprite,
            "final_blue": final_blue,
            "noise": noise,
            "angle": angle,
        }

    def _bake_all(self) -> None:
        self._starburst_sprite = self._bake_halftone_starburst(radius=int(self.w * 0.175))
        if self.draw_reg_marks:
            self._reg_sprites = self._bake_registration_marks()
        for i, cue in enumerate(self.cues):
            self._baked_cues.append(self._bake_comic_word_sprite(cue, i))

    def render(self, canvas: Image.Image, t: float) -> Image.Image:
        """Render diegetic comic elements & optional CMYK slip onto `canvas`."""
        # 1. Registration marks on outer margins (tiny localized sprites)
        for rx, ry, rsp in self._reg_sprites:
            _paste_rgba_clipped(canvas, rsp, rx, ry)

        # 2. Word-synced comic brush-ink reveals, starbursts & non-photo blue underlines
        for item in self._baked_cues:
            cue = item["cue"]
            t0 = float(cue.get("start", 0.0))
            t1 = float(cue.get("end", t0 + 0.4))
            hold = float(cue.get("hold_until", t1 + 0.55))
            if t < t0 or t > hold:
                continue

            cx = int(round(float(cue.get("x", 0.5)) * self.w))
            cy = int(round(float(cue.get("y", 0.78)) * self.h))
            angle = item["angle"]

            # Pop-in halftone starburst behind emphatic cue
            if bool(cue.get("starburst", False)) and self._starburst_sprite is not None:
                sb_u = ease("ease_out_back", clamp((t - t0) / 0.22, 0.0, 1.0))
                sb_scale = max(0.05, sb_u * float(cue.get("starburst_scale", 1.0)))
                if abs(sb_scale - 1.0) < 0.01:
                    sb = self._starburst_sprite
                else:
                    sb = self._starburst_sprite.resize(
                        (max(8, int(self._starburst_sprite.width * sb_scale)), max(8, int(self._starburst_sprite.height * sb_scale))),
                        Image.Resampling.BILINEAR,
                    )
                sb_x = int(round(float(cue.get("starburst_x", cue.get("x", 0.5) - 0.18)) * self.w)) - sb.width // 2
                sb_y = int(round(float(cue.get("starburst_y", cue.get("y", 0.78) - 0.07)) * self.h)) - sb.height // 2
                _paste_rgba_clipped(canvas, sb, sb_x, sb_y)

            # Progressive hand-inked stroke reveal synced to [start, end]
            reveal_u = ease("ease_out_cubic", clamp((t - t0) / max(0.08, t1 - t0), 0.0, 1.0))
            pop_scale = 0.92 + 0.08 * ease("ease_out_back", clamp((t - t0) / 0.18, 0.0, 1.0))

            if reveal_u >= 0.999 and abs(pop_scale - 1.0) <= 0.005:
                sp = item["final_sprite"]
            else:
                sp = _progressive_brush_reveal(
                    item["sprite"],
                    reveal_u,
                    angle_slope=0.30,
                    feather_px=26,
                    edge_noise=item["noise"],
                )
                if abs(angle) > 0.1:
                    sp = sp.rotate(angle, resample=Image.Resampling.BILINEAR, expand=True)
                if abs(pop_scale - 1.0) > 0.005:
                    sp = sp.resize(
                        (max(4, int(sp.width * pop_scale)), max(4, int(sp.height * pop_scale))),
                        Image.Resampling.BILINEAR,
                    )
            _paste_rgba_clipped(canvas, sp, cx - sp.width // 2, cy - sp.height // 2)

            # Non-photo blue pencil underline draws right after word lands
            if item["blue_sprite"] is not None:
                u_blue = ease("ease_out_cubic", clamp((t - (t0 + 0.08)) / max(0.14, (t1 - t0) * 0.9), 0.0, 1.0))
                if u_blue >= 0.999:
                    bsp = item["final_blue"]
                    _paste_rgba_clipped(canvas, bsp, cx - bsp.width // 2, cy + item["sprite"].height // 2 - 14)
                elif u_blue > 0.01:
                    bsp = _progressive_brush_reveal(item["blue_sprite"], u_blue, angle_slope=0.12, feather_px=14)
                    if abs(angle) > 0.1:
                        bsp = bsp.rotate(angle, resample=Image.Resampling.BILINEAR, expand=True)
                    _paste_rgba_clipped(canvas, bsp, cx - bsp.width // 2, cy + item["sprite"].height // 2 - 14)

        # 3. Global CMYK registration micro-slip on beat pulses / subtle print drift
        slip = self.base_cmyk_drift * math.sin(t * 7.0)
        for p in self.cmyk_pulses:
            pt = float(p.get("t", p.get("time", 0.0)))
            dt = t - pt
            if 0.0 <= dt <= 0.7:
                amp = float(p.get("shift_px", 10.0))
                decay = float(p.get("decay", 8.5))
                slip += amp * math.exp(-decay * dt) * math.cos(dt * 38.0)

        if abs(slip) >= 1.0:
            canvas = apply_cmyk_slip(canvas, shift_px=slip, angle_deg=-22.0, strength=0.80)
        return canvas


# ===========================================================================
# MODULE 2: #02 CARL JUNG — Red Wax Grease-Pencil, 35mm Slide Slam & Glass Filter
# ===========================================================================
class GreasePencilSlideModule:
    """Tactile waxy red Chinagraph grease-pencil writing on backlit glass,
    Kodak 35mm slide-mount mechanical slam, and optical glass filter slide + flare.
    """

    def __init__(self, cfg: Dict[str, Any], canvas_w: int, canvas_h: int):
        self.cfg = cfg
        self.w = canvas_w
        self.h = canvas_h
        self.wax_color = tuple(cfg.get("wax_color", [198, 28, 36]))  # Chinagraph crimson wax

        # Pre-bake fibrous waxy crayon texture tile (256x256 seamless-ish)
        rng = np.random.default_rng(2026)
        coarse = rng.uniform(0.35, 1.0, (64, 64)).astype(np.float32)
        fine = rng.uniform(0.55, 1.0, (256, 256)).astype(np.float32)
        c_up = np.asarray(
            Image.fromarray((coarse * 255).astype(np.uint8), mode="L").resize((256, 256), Image.Resampling.BILINEAR),
            dtype=np.float32,
        ) / 255.0
        # Directional dry-wax grain streaks
        streaks = 0.82 + 0.18 * np.sin(np.arange(256, dtype=np.float32)[:, None] * 0.85)
        self._wax_tile = np.clip(c_up * fine * streaks, 0.0, 1.0)

        self.cues: List[Dict[str, Any]] = list(cfg.get("cues", []))
        words_path = cfg.get("words_json")
        if not self.cues and words_path:
            words = load_words_json(words_path)
            grouped = group_words_into_cues(words, max_words=int(cfg.get("max_words", 3)), time_offset=float(cfg.get("time_offset", 0.0)))
            for g in grouped:
                self.cues.append({
                    "text": g["text"].upper(),
                    "start": g["start"],
                    "end": g["end"],
                    "hold_until": g["hold_until"],
                    "x": float(cfg.get("default_x", 0.5)),
                    "y": float(cfg.get("default_y", 0.81)),
                    "size": int(cfg.get("font_size", 74)),
                    "angle": float(cfg.get("angle_deg", -4.0)),
                    "underline": True,
                })

        self.slides: List[Dict[str, Any]] = list(cfg.get("slide_slams", []))
        self.filters: List[Dict[str, Any]] = list(cfg.get("optical_filters", []))
        self.crop_brackets: Optional[Dict[str, Any]] = cfg.get("crop_brackets")

        self._baked_cues: List[Dict[str, Any]] = []
        self._baked_slides: List[Dict[str, Any]] = []
        self._baked_brackets: Optional[Image.Image] = None
        self._bake_all()

    def _apply_wax_texture(self, rgba_img: Image.Image) -> Image.Image:
        """Modulate RGBA alpha & edge roughness with realistic Chinagraph wax grain."""
        arr = np.asarray(rgba_img, dtype=np.uint8).copy()
        h, w = arr.shape[:2]
        ty = np.arange(h) % 256
        tx = np.arange(w) % 256
        tex = self._wax_tile[np.ix_(ty, tx)]
        # Make edges crumble while keeping stroke cores saturated wax
        a_norm = arr[:, :, 3].astype(np.float32) / 255.0
        wax_a = np.clip((a_norm * (0.48 + 0.72 * tex) - 0.06) * 1.18, 0.0, 1.0)
        arr[:, :, 3] = (wax_a * 255.0).astype(np.uint8)
        return Image.fromarray(arr, mode="RGBA")

    def _bake_grease_cue(self, cue: Dict[str, Any], idx: int) -> Dict[str, Any]:
        text = str(cue.get("text", "")).strip()
        font_size = int(cue.get("size", 74))
        font = load_font(str(self.cfg.get("font", "grease")), font_size)
        r, g, b = self.wax_color

        lines = text.split("\n")
        dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        metrics = []
        max_lw = 0
        total_lh = 0
        gap = int(font_size * 0.16)
        for ln in lines:
            bb = dummy.textbbox((0, 0), ln, font=font)
            lw, lh = bb[2] - bb[0], bb[3] - bb[1]
            metrics.append((ln, lw, lh, bb[0], bb[1]))
            max_lw = max(max_lw, lw)
            total_lh += lh + gap
        total_lh = max(1, total_lh - gap)

        pad = 38
        sw = max_lw + pad * 2
        sh = total_lh + pad * 2 + (32 if cue.get("underline", True) else 0)
        raw = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        d = ImageDraw.Draw(raw)

        # Multi-pass slightly offset hand-pressed wax strokes (organic thickness!)
        cy = pad
        for ln, lw, lh, ox, oy in metrics:
            tx = (sw - lw) // 2 - ox
            ty = cy - oy
            for ox_j, oy_j, alpha_j in [(-1, -1, 140), (1, 1, 160), (0, 0, 245)]:
                d.text((tx + ox_j, ty + oy_j), ln, font=font, fill=(r, g, b, alpha_j))
            cy += lh + gap

        if bool(cue.get("underline", True)):
            rng = np.random.default_rng(900 + idx)
            uy = sh - 22
            pts = []
            for s in range(20):
                u = s / 19.0
                px = pad + u * (sw - pad * 2)
                py = uy - 6.0 * math.sin(u * math.pi) + float(rng.uniform(-1.5, 1.5))
                pts.append((px, py))
            d.line(pts, fill=(r, g, b, 235), width=9, joint="curve")

        # Slight blur + waxy Chinagraph grain texture
        raw = raw.filter(ImageFilter.GaussianBlur(radius=0.6))
        wax = self._apply_wax_texture(raw)
        noise = _make_organic_noise_field(sw, sh, amp=12.0, seed=1100 + idx)
        return {
            "cue": cue,
            "sprite": wax,
            "noise": noise,
            "angle": float(cue.get("angle", -4.0)),
        }

    def _bake_slide_mount(self, scfg: Dict[str, Any]) -> Dict[str, Any]:
        """Pre-bake a Kodak/Gepe 35mm slide mount card with photo aperture + drop shadow."""
        size = int(round(float(scfg.get("size", 0.42)) * self.w))
        pad = 24
        cw = ch = size + pad * 2
        card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

        # Soft lightbox drop shadow
        shad = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ImageDraw.Draw(shad).rounded_rectangle(
            [pad + 6, pad + 10, pad + size + 6, pad + size + 10],
            radius=16,
            fill=(15, 22, 32, 95),
        )
        shad = shad.filter(ImageFilter.GaussianBlur(radius=9))
        card = Image.alpha_composite(card, shad)

        # Warm putty-grey Gepe 35mm mount body
        d = ImageDraw.Draw(card)
        d.rounded_rectangle(
            [pad, pad, pad + size, pad + size],
            radius=16,
            fill=(218, 215, 208, 255),
            outline=(152, 148, 140, 255),
            width=3,
        )
        # Inner bevel line
        d.rounded_rectangle(
            [pad + 5, pad + 5, pad + size - 5, pad + size - 5],
            radius=12,
            outline=(240, 238, 234, 200),
            width=2,
        )

        # Recessed inner photo aperture
        margin = int(size * 0.14)
        ax0, ay0 = pad + margin, pad + margin
        aw, ah = size - margin * 2, size - margin * 2
        img_path = scfg.get("image")
        if img_path and os.path.exists(img_path):
            im = Image.open(img_path).convert("RGB")
            # Cover crop
            iw, ih = im.size
            s_min = min(iw, ih)
            crop = im.crop(((iw - s_min) // 2, (ih - s_min) // 2, (iw + s_min) // 2, (ih + s_min) // 2))
            crop = crop.resize((aw, ah), Image.Resampling.BILINEAR)
            card.paste(crop, (ax0, ay0))
        else:
            d.rectangle([ax0, ay0, ax0 + aw, ay0 + ah], fill=(32, 36, 42, 255))

        d.rectangle([ax0, ay0, ax0 + aw, ay0 + ah], outline=(62, 60, 58, 220), width=3)

        # Stamped Swiss sans header/footer on slide mount
        label_top = str(scfg.get("label_top", ""))
        label_bot = str(scfg.get("label_bottom", ""))
        f_lbl = load_font("swiss", max(14, int(size * 0.052)))
        if label_top:
            bb = d.textbbox((0, 0), label_top, font=f_lbl)
            d.text((pad + (size - (bb[2] - bb[0])) // 2, pad + int(margin * 0.32)), label_top, font=f_lbl, fill=(44, 44, 48, 235))
        if label_bot:
            bb = d.textbbox((0, 0), label_bot, font=f_lbl)
            d.text((pad + (size - (bb[2] - bb[0])) // 2, pad + size - int(margin * 0.72)), label_bot, font=f_lbl, fill=(44, 44, 48, 220))

        return {"cfg": scfg, "sprite": card}

    def _bake_crop_brackets(self, bcfg: Dict[str, Any]) -> Image.Image:
        """Pre-bake waxy red grease-pencil corner crop brackets around a lightbox frame."""
        rect = bcfg.get("rect", [0.16, 0.30, 0.68, 0.40])
        x0 = int(rect[0] * self.w)
        y0 = int(rect[1] * self.h)
        x1 = int((rect[0] + rect[2]) * self.w)
        y1 = int((rect[1] + rect[3]) * self.h)
        arm = int(bcfg.get("arm_px", 90))
        ov = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        col = (*self.wax_color, 235)
        w = 8
        # Four overhanging hand-drawn grease-pencil crop corners
        corners = [
            ([(x0 - 16, y0), (x0 + arm, y0)], [(x0, y0 - 16), (x0, y0 + arm)]),
            ([(x1 + 16, y0), (x1 - arm, y0)], [(x1, y0 - 16), (x1, y0 + arm)]),
            ([(x0 - 16, y1), (x0 + arm, y1)], [(x0, y1 + 16), (x0, y1 - arm)]),
            ([(x1 + 16, y1), (x1 - arm, y1)], [(x1, y1 + 16), (x1, y1 - arm)]),
        ]
        for h_line, v_line in corners:
            d.line(h_line, fill=col, width=w)
            d.line(v_line, fill=col, width=w)
        return self._apply_wax_texture(ov)

    def _bake_all(self) -> None:
        for i, cue in enumerate(self.cues):
            self._baked_cues.append(self._bake_grease_cue(cue, i))
        for scfg in self.slides:
            self._baked_slides.append(self._bake_slide_mount(scfg))
        if self.crop_brackets:
            self._baked_brackets = self._bake_crop_brackets(self.crop_brackets)

    def _render_optical_filter(self, canvas: Image.Image, fcfg: Dict[str, Any], t: float) -> None:
        """Render a sliding ruby/cobalt optical glass filter with multiplicative glass tint + specular flare."""
        t0 = float(fcfg.get("start", 0.0))
        t1 = float(fcfg.get("end", 999.0))
        if t < t0 or t > t1:
            return
        u = ease(str(fcfg.get("ease", "ease_out_cubic")), clamp((t - t0) / max(0.15, float(fcfg.get("slide_dur", 0.65))), 0.0, 1.0))
        sx = float(fcfg.get("from_x", 1.25)) + (float(fcfg.get("to_x", 0.62)) - float(fcfg.get("from_x", 1.25))) * u
        sy = float(fcfg.get("from_y", 0.18)) + (float(fcfg.get("to_y", 0.18)) - float(fcfg.get("from_y", 0.18))) * u
        size = int(round(float(fcfg.get("size", 0.34)) * self.w))
        cx, cy = int(round(sx * self.w)), int(round(sy * self.h))
        x0, y0 = cx - size // 2, cy - size // 2
        x1, y1 = x0 + size, y0 + size

        # Clip to canvas ROI for fast multiplicative glass tinting
        rx0, ry0 = max(0, x0), max(0, y0)
        rx1, ry1 = min(self.w, x1), min(self.h, y1)
        if rx1 <= rx0 or ry1 <= ry0:
            return

        tint = fcfg.get("tint", [0.96, 0.18, 0.22])  # Ruby optical filter default
        density = float(fcfg.get("density", 0.72))
        roi = np.asarray(canvas.crop((rx0, ry0, rx1, ry1)), dtype=np.float32)
        t_vec = np.array([1.0 - density + density * tint[0], 1.0 - density + density * tint[1], 1.0 - density + density * tint[2]], dtype=np.float32)
        tinted = roi * t_vec[None, None, :]

        # Subtle diagonal optical glass sheen
        rh, rw = tinted.shape[:2]
        yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
        diag = (xx / max(1.0, rw) + yy / max(1.0, rh)) * 0.5
        flare = np.exp(-((diag - (0.35 + 0.15 * u)) / 0.09) ** 2) * 58.0
        tinted = np.clip(tinted + flare[:, :, None], 0.0, 255.0).astype(np.uint8)
        canvas.paste(Image.fromarray(tinted, mode="RGB"), (rx0, ry0))

        # Matte anodized aluminum filter bezel
        bezel = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bezel)
        bd.rounded_rectangle([0, 0, size - 1, size - 1], radius=10, outline=(26, 28, 32, 255), width=14)
        bd.rounded_rectangle([4, 4, size - 5, size - 5], radius=8, outline=(84, 88, 96, 180), width=2)
        _paste_rgba_clipped(canvas, bezel, x0, y0)

    def render(self, canvas: Image.Image, t: float) -> Image.Image:
        # 1. Optical glass filters
        for fcfg in self.filters:
            self._render_optical_filter(canvas, fcfg, t)

        # 2. Kodak 35mm slide-mount mechanical slams
        for item in self._baked_slides:
            sc = item["cfg"]
            t0 = float(sc.get("start", 0.0))
            if t < t0:
                continue
            slam_dur = float(sc.get("slam_dur", 0.38))
            u = ease("spring_overshoot", clamp((t - t0) / max(0.08, slam_dur), 0.0, 1.0))
            x = float(sc.get("from_x", 1.35)) + (float(sc.get("to_x", 0.78)) - float(sc.get("from_x", 1.35))) * u
            y = float(sc.get("from_y", 0.50)) + (float(sc.get("to_y", 0.50)) - float(sc.get("from_y", 0.50))) * u
            rot = float(sc.get("from_rot", 18.0)) + (float(sc.get("to_rot", -8.0)) - float(sc.get("from_rot", 18.0))) * u
            sp = item["sprite"]
            if abs(rot) > 0.1:
                sp = sp.rotate(rot, resample=Image.Resampling.BILINEAR, expand=True)
            _paste_rgba_clipped(canvas, sp, int(round(x * self.w)) - sp.width // 2, int(round(y * self.h)) - sp.height // 2)

        # 3. Red wax corner crop brackets
        if self._baked_brackets is not None and self.crop_brackets is not None:
            bt0 = float(self.crop_brackets.get("start", 0.0))
            bdur = float(self.crop_brackets.get("dur", 0.45))
            if t >= bt0:
                bu = ease("ease_out_cubic", clamp((t - bt0) / max(0.08, bdur), 0.0, 1.0))
                if bu >= 0.99:
                    _paste_rgba_clipped(canvas, self._baked_brackets, 0, 0)
                else:
                    part = _progressive_brush_reveal(self._baked_brackets, bu, angle_slope=0.15, feather_px=24)
                    _paste_rgba_clipped(canvas, part, 0, 0)

        # 4. Waxy red Chinagraph grease-pencil writing synced to words
        for item in self._baked_cues:
            cue = item["cue"]
            t0 = float(cue.get("start", 0.0))
            t1 = float(cue.get("end", t0 + 0.45))
            hold = float(cue.get("hold_until", t1 + 0.8))
            if t < t0 or t > hold:
                continue
            u = ease("ease_out_quad", clamp((t - t0) / max(0.10, t1 - t0), 0.0, 1.0))
            sp = _progressive_brush_reveal(item["sprite"], u, angle_slope=0.22, feather_px=24, edge_noise=item["noise"])
            if abs(item["angle"]) > 0.1:
                sp = sp.rotate(item["angle"], resample=Image.Resampling.BILINEAR, expand=True)
            cx = int(round(float(cue.get("x", 0.5)) * self.w))
            cy = int(round(float(cue.get("y", 0.81)) * self.h))
            _paste_rgba_clipped(canvas, sp, cx - sp.width // 2, cy - sp.height // 2)

        return canvas


# ===========================================================================
# MODULE 3: #03 MANLY P. HALL — Dip-Pen Calligraphy, Brass Stamp & Sephirot Glow
# ===========================================================================
# Default normalized coordinates calibrated to leg2_03_manly_hall.jpg's Tree of Life stained glass panel
DEFAULT_SEPHIROT_NODES: List[Tuple[float, float, Tuple[int, int, int]]] = [
    (0.768, 0.106, (85, 225, 255)),   # Keter (crown cyan-diamond)
    (0.862, 0.141, (165, 110, 255)),  # Chokhmah (violet)
    (0.674, 0.141, (90, 185, 255)),   # Binah (sapphire)
    (0.862, 0.207, (70, 235, 225)),   # Chesed (turquoise)
    (0.674, 0.207, (175, 95, 255)),   # Gevurah (amethyst)
    (0.768, 0.239, (255, 232, 195)),  # Tiferet (radiant pearl-gold)
    (0.862, 0.274, (95, 175, 255)),   # Netzach (cobalt)
    (0.674, 0.274, (255, 85, 190)),   # Hod (ruby-magenta)
    (0.768, 0.305, (255, 78, 165)),   # Yesod (rose-crimson)
    (0.768, 0.369, (75, 165, 255)),   # Malkuth (deep azure)
]


class CalligraphySephirotModule:
    """Dip-pen calligraphic ink-mask reveal, engraved brass plate stamp,
    backlit stained-glass Sephirot jewel glow, and brass cabinet specular glint.
    """

    def __init__(self, cfg: Dict[str, Any], canvas_w: int, canvas_h: int):
        self.cfg = cfg
        self.w = canvas_w
        self.h = canvas_h

        self.cues: List[Dict[str, Any]] = list(cfg.get("cues", []))
        words_path = cfg.get("words_json")
        if not self.cues and words_path:
            words = load_words_json(words_path)
            grouped = group_words_into_cues(words, max_words=int(cfg.get("max_words", 3)), time_offset=float(cfg.get("time_offset", 0.0)))
            for g in grouped:
                self.cues.append({
                    "text": g["text"],
                    "start": g["start"],
                    "end": g["end"],
                    "hold_until": g["hold_until"],
                    "x": float(cfg.get("default_x", 0.5)),
                    "y": float(cfg.get("default_y", 0.84)),
                    "size": int(cfg.get("font_size", 68)),
                })

        self.sephirot_enabled = bool(cfg.get("sephirot_glow", True))
        self.sephirot_nodes = cfg.get("sephirot_nodes") or DEFAULT_SEPHIROT_NODES
        self.sephirot_strength = float(cfg.get("sephirot_strength", 0.85))
        self.brass_glint_cfg = cfg.get("brass_glint", {"enabled": True, "period": 3.5, "intensity": 0.42})
        self.brass_stamps: List[Dict[str, Any]] = list(cfg.get("brass_stamps", []))

        self._baked_cues: List[Dict[str, Any]] = []
        self._baked_stamps: List[Dict[str, Any]] = []
        self._glow_sprites: List[Tuple[int, int, Image.Image]] = []
        self._bake_all()

    def _bake_glow_sprite(self, color: Tuple[int, int, int], radius: int = 84) -> Image.Image:
        """Pre-bake a jewel-like stained-glass backlit radial bloom sprite."""
        size = radius * 2
        yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
        dist = np.hypot(xx - radius, yy - radius) / float(radius)
        core = np.exp(-(dist / 0.28) ** 2)
        halo = np.exp(-(dist / 0.68) ** 2) * 0.55
        intensity = np.clip(core + halo, 0.0, 1.0)
        arr = np.zeros((size, size, 4), dtype=np.uint8)
        # White-hot jewel core blending to rich stained-glass hue
        arr[:, :, 0] = np.clip(color[0] + core * (255 - color[0]) * 0.65, 0, 255).astype(np.uint8)
        arr[:, :, 1] = np.clip(color[1] + core * (255 - color[1]) * 0.65, 0, 255).astype(np.uint8)
        arr[:, :, 2] = np.clip(color[2] + core * (255 - color[2]) * 0.65, 0, 255).astype(np.uint8)
        arr[:, :, 3] = (intensity * 255.0).astype(np.uint8)
        return Image.fromarray(arr, mode="RGBA")

    def _bake_calligraphy_cue(self, cue: Dict[str, Any], idx: int) -> Dict[str, Any]:
        text = str(cue.get("text", "")).strip()
        font_size = int(cue.get("size", 68))
        font = load_font(str(self.cfg.get("font", "calligraphy")), font_size)
        ink = tuple(cue.get("ink_color", [244, 224, 174, 250]))  # Illuminated gold-vellum ink on midnight velvet
        shadow = tuple(cue.get("shadow_color", [10, 14, 34, 210]))

        dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        bb = dummy.textbbox((0, 0), text, font=font)
        lw, lh = bb[2] - bb[0], bb[3] - bb[1]
        pad = 36
        sw, sh = lw + pad * 2, lh + pad * 2 + 18
        sp = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        d = ImageDraw.Draw(sp)
        tx, ty = pad - bb[0], pad - bb[1]

        # Soft embossed drop shadow + subtle calligraphic nib double-stroke
        d.text((tx + 3, ty + 4), text, font=font, fill=shadow)
        d.text((tx, ty), text, font=font, fill=ink)
        # Fine calligraphic flourish rule underneath
        fy = sh - 16
        d.line([(pad + 10, fy), (sw - pad - 10, fy)], fill=(ink[0], ink[1], ink[2], 170), width=2)
        # Small diamond ornament at center of rule
        mx = sw // 2
        d.polygon([(mx, fy - 6), (mx + 7, fy), (mx, fy + 6), (mx - 7, fy)], fill=(ink[0], ink[1], ink[2], 215))

        noise = _make_organic_noise_field(sw, sh, amp=6.0, seed=1500 + idx)
        return {"cue": cue, "sprite": sp, "noise": noise}

    def _bake_brass_stamp(self, scfg: Dict[str, Any]) -> Dict[str, Any]:
        """Pre-bake an engraved riveted satin-brass nameplate."""
        text = str(scfg.get("text", "HERMETICA")).upper()
        font_size = int(scfg.get("size", 42))
        font = load_font("brass_serif", font_size)
        dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        bb = dummy.textbbox((0, 0), text, font=font)
        lw, lh = bb[2] - bb[0], bb[3] - bb[1]
        pw, ph = lw + 96, lh + 48
        plate = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))

        # Horizontal brushed satin brass gradient
        xx = np.linspace(0.0, 1.0, pw, dtype=np.float32)[None, :]
        yy = np.linspace(0.0, 1.0, ph, dtype=np.float32)[:, None]
        sheen = 0.80 + 0.20 * np.cos((xx * 1.4 + yy * 0.4) * math.pi)
        arr = np.zeros((ph, pw, 4), dtype=np.uint8)
        arr[:, :, 0] = np.clip(198 * sheen, 0, 255).astype(np.uint8)
        arr[:, :, 1] = np.clip(164 * sheen, 0, 255).astype(np.uint8)
        arr[:, :, 2] = np.clip(92 * sheen, 0, 255).astype(np.uint8)
        arr[:, :, 3] = 255
        plate = Image.fromarray(arr, mode="RGBA")
        d = ImageDraw.Draw(plate)
        d.rectangle([0, 0, pw - 1, ph - 1], outline=(112, 88, 42, 255), width=4)
        d.rectangle([6, 6, pw - 7, ph - 7], outline=(232, 206, 138, 220), width=2)
        # Corner brass rivets
        for rx, ry in [(18, 18), (pw - 18, 18), (18, ph - 18), (pw - 18, ph - 18)]:
            d.ellipse([rx - 5, ry - 5, rx + 5, ry + 5], fill=(154, 122, 58, 255), outline=(240, 215, 148, 255), width=1)
        # Engraved midnight-navy/black serif lettering
        tx = (pw - lw) // 2 - bb[0]
        ty = (ph - lh) // 2 - bb[1]
        d.text((tx + 1, ty + 1), text, font=font, fill=(235, 212, 150, 180))
        d.text((tx, ty), text, font=font, fill=(22, 28, 52, 245))
        return {"cfg": scfg, "sprite": plate}

    def _bake_all(self) -> None:
        for i, cue in enumerate(self.cues):
            self._baked_cues.append(self._bake_calligraphy_cue(cue, i))
        for scfg in self.brass_stamps:
            self._baked_stamps.append(self._bake_brass_stamp(scfg))
        if self.sephirot_enabled:
            rad = int(round(self.w * 0.082))
            for node in self.sephirot_nodes:
                nx, ny, col = node[0], node[1], tuple(node[2])
                sp = self._bake_glow_sprite(col, radius=rad)
                self._glow_sprites.append((int(round(nx * self.w)) - rad, int(round(ny * self.h)) - rad, sp))

    def render(self, canvas: Image.Image, t: float) -> Image.Image:
        # 1. Backlit stained-glass Sephirot node pulse (fast ROI additive bloom)
        if self.sephirot_enabled and self._glow_sprites:
            for idx, (gx, gy, sp) in enumerate(self._glow_sprites):
                # Harmonic travelling pulse down the Tree of Life
                wave = 0.5 + 0.5 * math.sin(t * 2.8 - idx * 0.55)
                pulse = (0.22 + 0.78 * (wave ** 2.2)) * self.sephirot_strength
                _add_rgba_clipped(canvas, sp, gx, gy, strength=pulse)

        # 2. Brass cabinet diagonal specular glint sweep
        if isinstance(self.brass_glint_cfg, dict) and self.brass_glint_cfg.get("enabled", False):
            period = max(0.8, float(self.brass_glint_cfg.get("period", 3.2)))
            intensity = float(self.brass_glint_cfg.get("intensity", 0.35))
            phase = (t % period) / period
            if 0.05 < phase < 0.55:
                u = (phase - 0.05) / 0.50
                # Fast low-res specular diagonal band upscaled bilinearly
                sw, sh = 180, 320
                yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
                diag = (xx / sw) * 0.75 + (yy / sh) * 0.65
                band = np.exp(-((diag - (u * 1.45 - 0.1)) / 0.065) ** 2) * intensity * math.sin(u * math.pi)
                # Restrict glint mostly toward cabinet outer brass frame & central vertical divider
                frame_mask = np.clip(
                    (xx < sw * 0.06).astype(np.float32)
                    + (xx > sw * 0.94).astype(np.float32)
                    + (np.abs(xx - sw * 0.585) < sw * 0.035).astype(np.float32)
                    + (yy < sh * 0.03).astype(np.float32)
                    + (yy > sh * 0.90).astype(np.float32),
                    0.0,
                    1.0,
                )
                g_low = np.clip(band * (0.20 + 0.80 * frame_mask) * 255.0, 0, 255).astype(np.uint8)
                g_up = np.asarray(Image.fromarray(g_low, mode="L").resize((self.w, self.h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
                base = np.asarray(canvas, dtype=np.float32)
                # Warm champagne-brass specular tint
                base[:, :, 0] += g_up * 255.0
                base[:, :, 1] += g_up * 224.0
                base[:, :, 2] += g_up * 155.0
                canvas = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), mode="RGB")

        # 3. Engraved brass plate stamps
        for item in self._baked_stamps:
            sc = item["cfg"]
            t0 = float(sc.get("start", 0.0))
            if t < t0:
                continue
            u = ease("ease_out_back", clamp((t - t0) / 0.28, 0.0, 1.0))
            sp = item["sprite"]
            if u < 0.995:
                scale = 0.85 + 0.15 * u
                sp = sp.resize((max(4, int(sp.width * scale)), max(4, int(sp.height * scale))), Image.Resampling.BILINEAR)
            cx = int(round(float(sc.get("x", 0.5)) * self.w))
            cy = int(round(float(sc.get("y", 0.92)) * self.h))
            _paste_rgba_clipped(canvas, sp, cx - sp.width // 2, cy - sp.height // 2)

        # 4. Dip-pen calligraphy ink-mask reveals
        for item in self._baked_cues:
            cue = item["cue"]
            t0 = float(cue.get("start", 0.0))
            t1 = float(cue.get("end", t0 + 0.5))
            hold = float(cue.get("hold_until", t1 + 0.9))
            if t < t0 or t > hold:
                continue
            u = ease("ease_in_out_cubic", clamp((t - t0) / max(0.12, t1 - t0), 0.0, 1.0))
            # 38-degree calligraphic nib sweep angle
            sp = _progressive_brush_reveal(item["sprite"], u, angle_slope=0.55, feather_px=20, edge_noise=item["noise"])
            cx = int(round(float(cue.get("x", 0.5)) * self.w))
            cy = int(round(float(cue.get("y", 0.84)) * self.h))
            _paste_rgba_clipped(canvas, sp, cx - sp.width // 2, cy - sp.height // 2)

        return canvas


def build_diegetic_module(cfg: Dict[str, Any], canvas_w: int, canvas_h: int):
    """Factory for Layer 4 diegetic modules from JSON config."""
    mtype = str(cfg.get("module", cfg.get("type", ""))).lower()
    if mtype in ("comic_ink_cmyk", "comic", "alan_moore"):
        return ComicInkCMYKModule(cfg, canvas_w, canvas_h)
    if mtype in ("grease_pencil_slide", "grease_pencil", "carl_jung"):
        return GreasePencilSlideModule(cfg, canvas_w, canvas_h)
    if mtype in ("calligraphy_sephirot", "calligraphy", "manly_hall"):
        return CalligraphySephirotModule(cfg, canvas_w, canvas_h)
    raise ValueError(f"Unknown diegetic module: {mtype!r}")
