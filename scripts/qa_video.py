#!/usr/bin/env python3
"""
Render-agnostic Gauntlet evidence pack + telemetry for a finished 9:16 episode MP4.

It measures what the eye and ear actually get, not what the beat sheet claims:
  - World fingerprint: how long the video stays inside one visual "world"
    (palette-histogram similarity). dominant_world_pct (share of runtime in the
    single largest world) is the gate that catches "the whole episode lives inside
    the hero frame". Pixel-motion % misses that failure, because slow camera drift
    counts as motion even when the layout never changes. hero_world_dwell_pct is
    informational only: shifting overlays can make the hero-still match fragile.
  - Shot cadence (ffmpeg scdet), black/frozen spans, active-motion %.
  - Speech pacing from words.json: first-word time, words/sec, dead-air gaps.
  - Loudness (EBU R128 integrated LUFS, LRA, true peak) and delivery spec.

Evidence images (what the Blind Critic judge sees):
  00_contact_2s.jpg        one frame every 2 s (the 2-second law, at a glance)
  01_hook_strip.jpg        0.0-3.0 s at hook resolution (thumb-stop moment)
  02_phone_safezone.jpg    5 frames at real phone scale with platform-UI zones tinted red
  03_climax_strip.jpg      around --climax (default: final 8 s)
  04_loop_seam.jpg         last frame | first frame (does the end flow into the start?)
  telemetry.json           every metric below plus pass/fail gates

Usage:
  python3 scripts/qa_video.py renders/01-alan-moore.mp4 \
      --words clips/01-alan-moore/words.json \
      --hero assets/hero-frames/01-alan-moore.jpg \
      --out renders/qa/gauntlet/round-00/01-alan-moore \
      --label "R0 baseline (v1 render)"

Requires: ffmpeg/ffprobe on PATH, numpy, Pillow.
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Thresholds. World similarity is histogram intersection of 8x8x8 RGB bins on a
# 54x96 thumbnail; 0.70 separated "same set, new props/zoom" from "new world"
# when calibrated against episodes #01-#06 v1 renders (Dec 2026).
# ---------------------------------------------------------------------------
WORLD_SIM = 0.70
HERO_FOUND_SIM = 0.45  # still-vs-render match needed to say the hero world appears at all
BUCKET_SEC = 2.0
FP_FPS = 2  # world-fingerprint sample rate

# Platform UI overlay zones on a 1080x1920 canvas (approximate union of the
# TikTok / YouTube Shorts / Reels chrome: top tabs, right action rail, bottom
# caption + username + audio strip). Keep captions and key faces/text out.
UNSAFE_TOP = 220
UNSAFE_BOTTOM = 480
UNSAFE_RIGHT = 140
UNSAFE_LEFT = 60

GATES = {
    "resolution": (1080, 1920),
    "max_size_mb": 45.0,
    "max_duration_sec": 62.0,
    "lufs_range": (-15.0, -13.0),
    "max_true_peak_dbtp": -1.0,
    "max_black_sec": 0.10,
    "max_freeze_sec": 0.50,
    "max_first_word_sec": 0.50,
    "max_dead_air_gap_sec": 0.80,
    "max_dominant_world_pct": 25.0,
    "max_same_world_run_sec": 6.0,
    "min_distinct_worlds": 10,
    "max_same_world_bucket_pct": 40.0,
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=False)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    info = json.loads(r.stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    num, den = v["r_frame_rate"].split("/")
    return {
        "duration_sec": round(float(info["format"]["duration"]), 3),
        "width": int(v["width"]),
        "height": int(v["height"]),
        "fps": round(float(num) / float(den), 3),
        "video_codec": v["codec_name"],
        "audio_codec": a["codec_name"] if a else None,
        "size_mb": round(int(info["format"]["size"]) / 1e6, 2),
        "bitrate_kbps": round(int(info["format"].get("bit_rate", 0)) / 1000),
    }


def frames_rgb(path, fps, w, h, start=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", path]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vf", f"fps={fps},scale={w}:{h}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    raw = run(cmd).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def frame_at(path, t, w=1080, h=1920):
    raw = run(["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", path, "-frames:v", "1",
               "-vf", f"scale={w}:{h}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]).stdout
    if len(raw) < w * h * 3:
        return Image.new("RGB", (w, h), "black")
    return Image.frombuffer("RGB", (w, h), raw[: w * h * 3])


def hist(img):
    q = (np.asarray(img) // 32).reshape(-1, 3).astype(int)
    h = np.bincount(q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2], minlength=512).astype(float)
    return h / h.sum()


def inter(a, b):
    return float(np.minimum(a, b).sum())


def world_metrics(path, duration, hero_path=None):
    fr = frames_rgb(path, FP_FPS, 54, 96)
    hs = [hist(f) for f in fr]
    opening = np.mean(hs[:FP_FPS], axis=0)  # first second
    out = {}
    # Primary "one-container" signal: share of runtime inside the single largest world
    # cluster. Needs no hero still, so it also catches a non-hero room hogging the edit.
    # Calibration: v1 renders #01-#06 read 48-87%; a 2 s world-switch montage reads 17%.
    centers, counts = [], []
    for h in hs:
        sims = [inter(h, c) for c in centers]
        if sims and max(sims) > WORLD_SIM:
            counts[int(np.argmax(sims))] += 1
        else:
            centers.append(h)
            counts.append(1)
    out["dominant_world_pct"] = round(100 * max(counts) / len(hs), 1)
    out["opening_world_dwell_pct"] = round(100 * float(np.mean([inter(h, opening) > WORLD_SIM for h in hs])), 1)
    if hero_path and os.path.exists(hero_path):
        # The render's grade/grain/overlays shift the palette, so a raw still-vs-frame
        # comparison under-reads. Anchor on the rendered frame that best matches the hero
        # still, then measure dwell render-to-render with the normal threshold.
        hero = hist(Image.open(hero_path).convert("RGB").resize((54, 96)))
        sims = [inter(h, hero) for h in hs]
        best = int(np.argmax(sims))
        if sims[best] < HERO_FOUND_SIM:
            out["hero_world_dwell_pct"] = 0.0
            out["hero_world_note"] = f"hero world not found in render (best match {sims[best]:.2f})"
        else:
            anchor = hs[best]
            out["hero_world_dwell_pct"] = round(100 * float(np.mean([inter(h, anchor) > WORLD_SIM for h in hs])), 1)
            out["hero_anchor_sec"] = round(best / FP_FPS, 2)
            out["hero_anchor_match"] = round(sims[best], 2)
    else:
        out["hero_world_dwell_pct"] = out["opening_world_dwell_pct"]
        out["hero_world_dwell_note"] = "no --hero given; measured against the opening second"

    step = int(BUCKET_SEC * FP_FPS)
    buckets = hs[::step]
    same = [inter(buckets[i], buckets[i - 1]) > WORLD_SIM for i in range(1, len(buckets))]
    run_len, longest = 1, 1
    for s in same:
        run_len = run_len + 1 if s else 1
        longest = max(longest, run_len)
    # greedy clustering of 2 s buckets into distinct worlds
    centers = []
    for b in buckets:
        if not any(inter(b, c) > WORLD_SIM for c in centers):
            centers.append(b)
    switches = sum(1 for s in same if not s)
    out.update({
        "buckets_2s": len(buckets),
        "same_world_bucket_pct": round(100 * float(np.mean(same)) if same else 0.0, 1),
        "longest_same_world_run_sec": round(longest * BUCKET_SEC, 1),
        "distinct_worlds": len(centers),
        "world_switches": switches,
        "world_switches_per_min": round(switches * 60.0 / max(duration, 1e-6), 1),
        "bucket_similarity_to_previous": [round(inter(buckets[i], buckets[i - 1]), 2) for i in range(1, len(buckets))],
    })
    return out


def motion_metrics(path):
    fr = frames_rgb(path, 10, 54, 96).astype(np.float32)
    if len(fr) < 2:
        return {}
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2, 3))
    return {
        "active_motion_pct": round(100 * float(np.mean(d > 0.6)), 1),
        "motion_note": "weak signal: slow drift inside one static layout still counts as motion; trust world metrics",
    }


def shot_metrics(path, duration):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-an", "-vf", "scdet=threshold=12", "-f", "null", "-"])
    times = [float(x) for x in re.findall(rb"lavfi\.scd\.time:\s*([0-9.]+)", r.stderr)]
    gaps = np.diff([0.0] + times + [duration]) if duration else []
    return {
        "hard_cut_count": len(times),
        "hard_cut_times": [round(t, 2) for t in times],
        "longest_shot_sec": round(float(max(gaps)), 2) if len(gaps) else None,
    }


def detect_spans(path, vf, start_key, end_key):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-an", "-vf", vf, "-f", "null", "-"])
    err = r.stderr.decode("utf-8", "ignore")
    starts = [float(x) for x in re.findall(start_key + r"[:=]\s*([0-9.]+)", err)]
    ends = [float(x) for x in re.findall(end_key + r"[:=]\s*([0-9.]+)", err)]
    return [[round(s, 2), round(e, 2)] for s, e in zip(starts, ends + [None] * (len(starts) - len(ends))) if e is not None]


def loudness(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    err = r.stderr.decode("utf-8", "ignore")
    summ = err[err.rfind("Summary:"):] if "Summary:" in err else ""

    def grab(label):
        m = re.search(label + r"\s*(-?[0-9.]+|-inf)", summ)
        return None if not m or m.group(1) == "-inf" else float(m.group(1))

    return {"integrated_lufs": grab(r"I:"), "lra_lu": grab(r"LRA:"), "true_peak_dbtp": grab(r"Peak:")}


def speech_metrics(words_path):
    w = json.load(open(words_path))
    if isinstance(w, dict):
        w = w.get("words", [])
    if not w:
        return {}
    gaps = [(round(w[i]["start"] - w[i - 1]["end"], 2), round(w[i - 1]["end"], 2)) for i in range(1, len(w))]
    dead = [{"gap_sec": g, "at_sec": t} for g, t in gaps if g > 0.45]
    span = w[-1]["end"] - w[0]["start"]
    return {
        "words": len(w),
        "first_word_sec": round(w[0]["start"], 2),
        "last_word_end_sec": round(w[-1]["end"], 2),
        "words_per_sec": round(len(w) / max(span, 1e-6), 2),
        "dead_air_gaps_over_0_45s": dead,
        "dead_air_total_sec": round(sum(d["gap_sec"] for d in dead), 2),
        "longest_gap_sec": max((g for g, _ in gaps), default=0.0),
        "note": "words.json must be re-timed to the CURRENT edit or these numbers are fiction",
    }


# ---------------------------------------------------------------------------
# Evidence images
# ---------------------------------------------------------------------------
def font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def grid(images, labels, cols, title, out_path, cell_w):
    cell_h = int(cell_w * 16 / 9)
    pad, lab, head = 6, 22, 40
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cell_w + pad) + pad, head + rows * (cell_h + lab + pad) + pad), (245, 245, 245))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 8), title, fill=(20, 20, 20), font=font(22))
    for i, (im, label) in enumerate(zip(images, labels)):
        x = pad + (i % cols) * (cell_w + pad)
        y = head + (i // cols) * (cell_h + lab + pad)
        d.text((x + 2, y + 2), label, fill=(20, 20, 20), font=font(15))
        sheet.paste(im.resize((cell_w, cell_h), Image.LANCZOS), (x, y + lab))
    sheet.save(out_path, quality=82, optimize=True)


def safezone_overlay(img, phone_w=390):
    s = phone_w / 1080
    h = int(1920 * s)
    base = img.resize((phone_w, h), Image.LANCZOS).convert("RGBA")
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    red = (230, 30, 30, 80)
    d.rectangle([0, 0, phone_w, int(UNSAFE_TOP * s)], fill=red)
    d.rectangle([0, h - int(UNSAFE_BOTTOM * s), phone_w, h], fill=red)
    d.rectangle([phone_w - int(UNSAFE_RIGHT * s), int(UNSAFE_TOP * s), phone_w, h - int(UNSAFE_BOTTOM * s)], fill=red)
    d.rectangle([0, int(UNSAFE_TOP * s), int(UNSAFE_LEFT * s), h - int(UNSAFE_BOTTOM * s)], fill=(230, 30, 30, 45))
    return Image.alpha_composite(base, ov).convert("RGB")


def evidence(path, duration, out_dir, label, climax):
    ts = [t for t in np.arange(0, duration, BUCKET_SEC)]
    grid([frame_at(path, t, 216, 384) for t in ts], [f"{t:.0f}s" for t in ts], 10,
         f"{label} | 00 contact sheet, 1 frame / 2 s ({len(ts)} panels)", os.path.join(out_dir, "00_contact_2s.jpg"), 180)

    hook_t = [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
    grid([frame_at(path, t, 432, 768) for t in hook_t], [f"{t:.2f}s" for t in hook_t], 8,
         f"{label} | 01 hook strip 0-3 s", os.path.join(out_dir, "01_hook_strip.jpg"), 270)

    phone_t = [duration * f for f in (0.1, 0.3, 0.5, 0.7, 0.9)]
    imgs = [safezone_overlay(frame_at(path, t)) for t in phone_t]
    grid(imgs, [f"{t:.1f}s @ phone scale" for t in phone_t], 5,
         f"{label} | 02 phone-scale legibility, red = platform UI covers this", os.path.join(out_dir, "02_phone_safezone.jpg"), 390)

    c0 = max(0.0, (climax if climax is not None else duration - 8.0) - (2.0 if climax is not None else 0.0))
    c_t = [min(c0 + 0.5 * i, duration - 0.05) for i in range(12)]
    grid([frame_at(path, t, 432, 768) for t in c_t], [f"{t:.1f}s" for t in c_t], 6,
         f"{label} | 03 climax strip", os.path.join(out_dir, "03_climax_strip.jpg"), 240)

    grid([frame_at(path, duration - 0.05, 432, 768), frame_at(path, 0.0, 432, 768)],
         [f"END {duration - 0.05:.2f}s", "START 0.00s"], 2,
         f"{label} | 04 loop seam", os.path.join(out_dir, "04_loop_seam.jpg"), 360)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--words", help="words.json re-timed to THIS edit")
    ap.add_argument("--hero", help="hero frame still, to measure hero-world dwell")
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="")
    ap.add_argument("--climax", type=float, help="climax timestamp (sec) for the climax strip")
    ap.add_argument("--no-images", action="store_true")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    label = a.label or os.path.basename(a.video)
    meta = probe(a.video)
    dur = meta["duration_sec"]

    tel = {"video": a.video, "label": label, "container": meta}
    tel["world"] = world_metrics(a.video, dur, a.hero)
    tel["shots"] = shot_metrics(a.video, dur)
    tel["motion"] = motion_metrics(a.video)
    tel["black_spans"] = detect_spans(a.video, "blackdetect=d=0.05:pix_th=0.08", "black_start", "black_end")
    tel["freeze_spans"] = detect_spans(a.video, "freezedetect=n=0.003:d=0.5", "freeze_start", "freeze_end")
    tel["audio"] = loudness(a.video)
    if a.words:
        tel["speech"] = speech_metrics(a.words)

    g, w, au, sp = GATES, tel["world"], tel["audio"], tel.get("speech", {})
    gates = {
        "resolution_1080x1920": (meta["width"], meta["height"]) == g["resolution"],
        "size_under_45mb": meta["size_mb"] <= g["max_size_mb"],
        "duration_ok": dur <= g["max_duration_sec"],
        "lufs_minus14_pm1": au["integrated_lufs"] is not None and g["lufs_range"][0] <= au["integrated_lufs"] <= g["lufs_range"][1],
        "true_peak_ok": au["true_peak_dbtp"] is not None and au["true_peak_dbtp"] <= g["max_true_peak_dbtp"],
        "no_black_frames": all(e - s <= g["max_black_sec"] for s, e in tel["black_spans"]),
        "no_frozen_frames": all(e - s <= g["max_freeze_sec"] for s, e in tel["freeze_spans"]),
        "dominant_world_le_25pct": w["dominant_world_pct"] <= g["max_dominant_world_pct"],
        "same_world_run_le_6s": w["longest_same_world_run_sec"] <= g["max_same_world_run_sec"],
        "distinct_worlds_ge_10": w["distinct_worlds"] >= g["min_distinct_worlds"],
        "same_world_buckets_le_40pct": w["same_world_bucket_pct"] <= g["max_same_world_bucket_pct"],
    }
    if sp:
        gates["first_word_le_0_5s"] = sp["first_word_sec"] <= g["max_first_word_sec"]
        gates["no_dead_air_over_0_8s"] = sp["longest_gap_sec"] <= g["max_dead_air_gap_sec"]
    tel["gates"] = gates
    tel["gates_passed"] = f"{sum(gates.values())}/{len(gates)}"
    tel["thresholds"] = g

    with open(os.path.join(a.out, "telemetry.json"), "w") as f:
        json.dump(tel, f, indent=2)
    if not a.no_images:
        evidence(a.video, dur, a.out, label, a.climax)

    print(f"{label}: gates {tel['gates_passed']} | dominant world {w['dominant_world_pct']}% | "
          f"hero-world dwell {w['hero_world_dwell_pct']}% | "
          f"longest same-world run {w['longest_same_world_run_sec']}s | distinct worlds {w['distinct_worlds']} | "
          f"LUFS {au['integrated_lufs']} TP {au['true_peak_dbtp']}"
          + (f" | dead air {sp['dead_air_total_sec']}s (max gap {sp['longest_gap_sec']}s)" if sp else ""))
    failed = [k for k, v in gates.items() if not v]
    if failed:
        print("  FAILED:", ", ".join(failed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
