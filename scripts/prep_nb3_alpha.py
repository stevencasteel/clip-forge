#!/usr/bin/env python3
"""
Spill-suppressed chromakey alpha extractor & sprite slicer for Nano Banana 3 assets.

Supports:
  - green   (#00FF00 chromakey with green edge despill)
  - blue    (#0000FF chromakey with blue edge despill)
  - magenta (#FF00FF chromakey with magenta edge despill)
  - white   (#FFFFFF light-background luminance/saturation key for optical filters)
  - black   (#000000 dark-background luminance key)

Usage:
  python3 scripts/prep_nb3_alpha.py input.jpg output.png --key green [--feather 1.0] [--crop x,y,w,h]
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter


def key_image(im: Image.Image, mode: str, thresh: float = 0.22, softness: float = 0.14, feather: float = 0.8) -> Image.Image:
    rgb = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]

    if mode == "green":
        # Green dominance over max(R, B)
        rb_max = np.maximum(r, b)
        diff = g - rb_max
        # Matte: 1 = foreground, 0 = background
        alpha = 1.0 - np.clip((diff - thresh) / max(softness, 1e-4), 0.0, 1.0)
        # Also kill near-pure bright green pixels
        # Spill suppression: clamp G to max(R, B) proportional to green excess
        g_clean = np.minimum(g, rb_max + 0.02)
        spill_mix = np.clip((diff - (thresh * 0.45)) / max(softness * 1.5, 1e-4), 0.0, 1.0)
        g_out = g * (1.0 - spill_mix) + g_clean * spill_mix
        out_rgb = np.stack([r, g_out, b], axis=-1)

    elif mode == "blue":
        rg_max = np.maximum(r, g)
        diff = b - rg_max
        alpha = 1.0 - np.clip((diff - thresh) / max(softness, 1e-4), 0.0, 1.0)
        b_clean = np.minimum(b, rg_max + 0.02)
        spill_mix = np.clip((diff - (thresh * 0.45)) / max(softness * 1.5, 1e-4), 0.0, 1.0)
        b_out = b * (1.0 - spill_mix) + b_clean * spill_mix
        out_rgb = np.stack([r, g, b_out], axis=-1)

    elif mode == "magenta":
        # Magenta = high R and high B, low G
        rb_min = np.minimum(r, b)
        diff = rb_min - g
        alpha = 1.0 - np.clip((diff - thresh) / max(softness, 1e-4), 0.0, 1.0)
        # Despill: pull R & B slightly toward G on edge pixels
        spill_mix = np.clip((diff - (thresh * 0.45)) / max(softness * 1.5, 1e-4), 0.0, 1.0)
        r_out = r * (1.0 - spill_mix) + np.minimum(r, g + 0.05) * spill_mix
        b_out = b * (1.0 - spill_mix) + np.minimum(b, g + 0.05) * spill_mix
        out_rgb = np.stack([r_out, g, b_out], axis=-1)

    elif mode == "white":
        # Keep colored / darker foreground, fade pure white background to alpha 0
        dist_from_white = np.sqrt((1.0 - r) ** 2 + (1.0 - g) ** 2 + (1.0 - b) ** 2)
        alpha = np.clip((dist_from_white - thresh) / max(softness, 1e-4), 0.0, 1.0)
        out_rgb = rgb

    elif mode == "black":
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        alpha = np.clip((lum - thresh) / max(softness, 1e-4), 0.0, 1.0)
        out_rgb = rgb

    else:
        raise ValueError(f"Unsupported key mode: {mode}")

    a_img = Image.fromarray((np.clip(alpha, 0.0, 1.0) * 255.0).astype(np.uint8), mode="L")
    if feather > 0:
        a_img = a_img.filter(ImageFilter.GaussianBlur(radius=feather))

    rgb_img = Image.fromarray((np.clip(out_rgb, 0.0, 1.0) * 255.0).astype(np.uint8), mode="RGB")
    rgb_img.putalpha(a_img)
    return rgb_img


def main():
    p = argparse.ArgumentParser()
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--key", choices=["green", "blue", "magenta", "white", "black"], required=True)
    p.add_argument("--thresh", type=float, default=0.22)
    p.add_argument("--softness", type=float, default=0.14)
    p.add_argument("--feather", type=float, default=0.7)
    p.add_argument("--crop", help="Optional x,y,w,h normalized (0..1) or pixel ints")
    p.add_argument("--trim", action="store_true", help="Trim transparent border after keying")
    args = p.parse_args()

    im = Image.open(args.input).convert("RGB")
    if args.crop:
        vals = [float(v) for v in args.crop.split(",")]
        W, H = im.size
        if max(vals) <= 1.0:
            x, y, w, h = int(vals[0] * W), int(vals[1] * H), int(vals[2] * W), int(vals[3] * H)
        else:
            x, y, w, h = [int(v) for v in vals]
        im = im.crop((x, y, x + w, y + h))

    rgba = key_image(im, args.key, thresh=args.thresh, softness=args.softness, feather=args.feather)
    if args.trim:
        bbox = rgba.getbbox()
        if bbox:
            rgba = rgba.crop(bbox)
    rgba.save(args.output, "PNG")
    print(f"Saved {args.output} ({rgba.size[0]}x{rgba.size[1]} RGBA)")


if __name__ == "__main__":
    main()
