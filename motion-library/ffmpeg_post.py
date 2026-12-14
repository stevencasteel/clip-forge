#!/usr/bin/env python3
"""Tip 5 Optics + Spatial Audio Post-Pass & GitHub Delivery Encoder for clip-forge.

One-command CLI wrapping clip-forge's verified final finishing pipeline:
  1. Optics Pass (Video):
     - Subtle 35mm optical film grain (`noise`)
     - Soft highlight halation / lens bloom (`curves` + `gblur` + `blend=screen`)
     - Gentle optical vignette (`vignette`)
  2. Spatial Audio Pass (48 kHz Stereo):
     - Archival broadcast vocal chain (HPF 85 Hz, 260 Hz mud cut, 3.2 kHz presence, comp)
     - Optional sidechain-ducked music bed (2 kHz vocal pocket + automatic ducking)
     - Continuous quiet physical room-tone bed (file OR synthesized room-air profile)
     - L/R constant-power stereo-panned SFX (`pan` in [-1..+1] or screen `x_px` in [0..1080])
       with short room early-reflection reverb (`aecho`) on the foley bus
     - 2-pass EBU R128 `loudnorm` mastering to `-14.0 LUFS` / `-1.5 dBTP`
  3. GitHub Delivery Encode:
     - `1080x1920`, `yuv420p`, H.264 CRF-22 (`+faststart`), AAC 192 kbps 48 kHz
     - Automatic `< 40 MB` size guardrail (steps CRF cleanly if dense grain exceeds budget)

Examples:
    # Full optics + 4-stem spatial audio master + <40 MB delivery encode:
    python3 motion-library/ffmpeg_post.py \
        --video render_raw.mp4 \
        --voice clip_raw.mp4 \
        --music music_bed.mp3 \
        --sfx sfx_cues.json \
        --synth-room-tone studio \
        --optics-preset editorial \
        --out renders/07-episode.mp4

    # Optics + room-tone + loudnorm on a video that already has pre-mixed audio:
    python3 motion-library/ffmpeg_post.py \
        --video render_with_audio.mp4 \
        --synth-room-tone lightbox \
        --optics-preset subtle \
        --out renders/07-episode.mp4
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import tempfile
from typing import Any, Dict, List, Optional, Tuple


OPTICS_PRESETS: Dict[str, Dict[str, float]] = {
    "off": {"grain": 0.0, "bloom_opacity": 0.0, "bloom_sigma": 0.0, "vignette": 0.0},
    "subtle": {"grain": 3.0, "bloom_opacity": 0.09, "bloom_sigma": 14.0, "vignette": 0.22},
    "editorial": {"grain": 5.0, "bloom_opacity": 0.14, "bloom_sigma": 18.0, "vignette": 0.30},
    "cinema": {"grain": 7.0, "bloom_opacity": 0.18, "bloom_sigma": 22.0, "vignette": 0.40},
}

ROOM_REVERB_PRESETS: Dict[str, Optional[str]] = {
    "off": None,
    "tight": "aecho=0.88:0.78:14|27|43:0.16|0.10|0.06",
    "studio": "aecho=0.86:0.76:19|37|61:0.20|0.13|0.08",
    "museum": "aecho=0.84:0.74:24|49|83|121:0.24|0.16|0.10|0.06",
}

SYNTH_ROOM_TONE_PROFILES: Dict[str, str] = {
    # Subtle continuous physical air beds (no harsh hiss, zero loop seams)
    "studio": "highpass=f=65,lowpass=f=1800,equalizer=f=180:t=q:w=1.0:g=2.0",
    "print-shop": "highpass=f=90,lowpass=f=2400,equalizer=f=320:t=q:w=1.2:g=1.5",
    "lightbox": "highpass=f=75,lowpass=f=1400,equalizer=f=120:t=q:w=3.0:g=3.5",
    "museum": "highpass=f=50,lowpass=f=850,equalizer=f=140:t=q:w=1.0:g=2.5",
}


def probe_media(path: str) -> Dict[str, Any]:
    """Probes duration, dimensions, fps, and stream presence via ffprobe."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration,size:stream=codec_type,width,height,r_frame_rate",
        "-of",
        "json",
        path,
    ]
    out = subprocess.check_output(cmd, text=True)
    data = json.loads(out)
    fmt = data.get("format", {})
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    return {
        "duration": max(0.1, float(fmt.get("duration", 0.1))),
        "size_bytes": int(fmt.get("size", 0) or 0),
        "has_video": v_stream is not None,
        "has_audio": a_stream is not None,
        "width": int(v_stream["width"]) if v_stream and "width" in v_stream else 0,
        "height": int(v_stream["height"]) if v_stream and "height" in v_stream else 0,
        "r_frame_rate": v_stream.get("r_frame_rate", "") if v_stream else "",
    }


def resolve_cue_pan(cue: Dict[str, Any], canvas_width: float = 1080.0) -> float:
    """Computes stereo pan in [-0.90, +0.90] from explicit `pan` or screen `x_px`."""
    if "pan" in cue and cue["pan"] is not None:
        p = float(cue["pan"])
    elif "x_px" in cue and cue["x_px"] is not None:
        norm = (float(cue["x_px"]) / max(1.0, canvas_width)) * 2.0 - 1.0
        p = norm * 0.85
    else:
        p = 0.0
    return max(-0.90, min(0.90, p))


def build_stereo_pan_filter(pan_val: float) -> Optional[str]:
    """Constant-power L/R stereo pan filter (returns None near center to keep native width)."""
    if abs(pan_val) < 0.02:
        return None
    angle = (pan_val + 1.0) * (math.pi * 0.25)
    g_l = math.sqrt(2.0) * math.cos(angle)
    g_r = math.sqrt(2.0) * math.sin(angle)
    return (
        f"pan=stereo|"
        f"c0={0.5 * g_l:.4f}*c0+{0.5 * g_l:.4f}*c1|"
        f"c1={0.5 * g_r:.4f}*c0+{0.5 * g_r:.4f}*c1"
    )


def build_optics_filter(
    width: int = 1080,
    height: int = 1920,
    grain: float = 5.0,
    bloom_opacity: float = 0.14,
    bloom_sigma: float = 18.0,
    vignette: float = 0.30,
    fps: Optional[int] = None,
) -> Tuple[str, str]:
    """Builds the Tip 5 Optics video filter_complex and returns (filter_graph, output_label)."""
    steps: List[str] = [
        f"scale={width}:{height}:flags=lanczos:force_original_aspect_ratio=increase",
        f"crop={width}:{height}",
        "setsar=1",
    ]
    if fps is not None and fps > 0:
        steps.append(f"fps={fps}")

    parts: List[str] = [f"[0:v]{','.join(steps)}[v_prep]"]
    cur = "[v_prep]"

    # 1. Soft optical highlight halation / bloom (planar RGB avoids chroma shift!)
    if bloom_opacity > 0.005 and bloom_sigma > 0.5:
        op = max(0.0, min(0.6, bloom_opacity))
        sig = max(1.0, min(60.0, bloom_sigma))
        parts.append(f"{cur}format=gbrp,split[v_base][v_hi]")
        parts.append(f"[v_hi]curves=all='0/0 0.65/0 0.85/0.35 1/1',gblur=sigma={sig:.1f}[v_bloom]")
        parts.append(f"[v_base][v_bloom]blend=all_mode=screen:all_opacity={op:.3f}[v_lit]")
        cur = "[v_lit]"

    # 2. Gentle lens vignette + 35mm optical film grain
    post_ops: List[str] = []
    if vignette > 0.005:
        post_ops.append(f"vignette=angle={min(1.2, vignette):.4f}")
    post_ops.append("format=yuv420p")
    if grain > 0.1:
        g_int = max(1, min(30, int(round(grain))))
        post_ops.append(f"noise=alls={g_int}:allf=t+u")

    parts.append(f"{cur}{','.join(post_ops)}[v_out]")
    return ";".join(parts), "[v_out]"


def build_spatial_audio_graph(
    voice_path: Optional[str],
    audio_in_path: Optional[str],
    duration: float,
    music_path: Optional[str] = None,
    sfx_cues: Optional[List[Dict[str, Any]]] = None,
    room_tone_path: Optional[str] = None,
    synth_room_tone: Optional[str] = None,
    voice_start: float = 0.0,
    voice_gain_db: float = 0.0,
    music_start: float = 0.0,
    music_gain_db: float = -15.0,
    room_tone_gain_db: float = -34.0,
    room_reverb: str = "studio",
    duck_threshold: float = 0.025,
    duck_ratio: float = 6.0,
    duck_attack_ms: float = 20.0,
    duck_release_ms: float = 320.0,
) -> Tuple[List[str], str, int]:
    """Constructs FFmpeg inputs and filter_complex producing `[bus]` before loudnorm."""
    inputs: List[str] = []
    fc_parts: List[str] = []
    mix_labels: List[str] = []
    next_idx = 0

    use_voice_chain = voice_path is not None
    primary_audio = voice_path if use_voice_chain else audio_in_path
    if not primary_audio:
        raise ValueError("Either --voice or --audio-in (or --video with audio) is required.")

    # Input 0: Primary voice or pre-mixed audio
    if use_voice_chain and voice_start > 0.0:
        inputs += ["-ss", f"{voice_start:.3f}"]
    inputs += ["-t", f"{duration:.3f}", "-i", primary_audio]
    voice_idx = next_idx
    next_idx += 1

    # Music input
    music_idx: Optional[int] = None
    if music_path and os.path.exists(music_path):
        inputs += ["-stream_loop", "-1"]
        if music_start > 0.0:
            inputs += ["-ss", f"{music_start:.3f}"]
        inputs += ["-t", f"{duration:.3f}", "-i", music_path]
        music_idx = next_idx
        next_idx += 1

    # Room-tone file input
    rt_idx: Optional[int] = None
    if room_tone_path and os.path.exists(room_tone_path):
        inputs += ["-stream_loop", "-1", "-t", f"{duration:.3f}", "-i", room_tone_path]
        rt_idx = next_idx
        next_idx += 1

    # Validated SFX cue inputs
    valid_sfx: List[Dict[str, Any]] = []
    for cue in (sfx_cues or []):
        p = str(cue.get("path", ""))
        if not p or not os.path.exists(p):
            continue
        trim_args: List[str] = []
        if cue.get("trim_start") is not None:
            trim_args += ["-ss", f"{float(cue['trim_start']):.3f}"]
        if cue.get("trim_dur") is not None:
            trim_args += ["-t", f"{float(cue['trim_dur']):.3f}"]
        inputs += [*trim_args, "-i", p]
        valid_sfx.append({
            "idx": next_idx,
            "time_sec": max(0.0, float(cue.get("time_sec", cue.get("t", 0.0)))),
            "gain_db": float(cue.get("gain_db", -6.0)),
            "fade_in": float(cue.get("fade_in", 0.0)),
            "fade_out": float(cue.get("fade_out", 0.0)),
            "pan": resolve_cue_pan(cue),
            "reverb": bool(cue.get("reverb", True)),
        })
        next_idx += 1

    # 1. Primary voice (broadcast EQ/comp) or pre-mixed bed pass-through
    if use_voice_chain:
        v_chain = (
            f"[{voice_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
            f"highpass=f=85,lowpass=f=14000,"
            f"equalizer=f=260:t=q:w=1.2:g=-2.2,"
            f"equalizer=f=3200:t=q:w=1.1:g=2.5,"
            f"acompressor=threshold=-19dB:ratio=3:attack=9:release=120:makeup=2.5,"
            f"volume={voice_gain_db:.2f}dB"
        )
    else:
        v_chain = (
            f"[{voice_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
            f"volume={voice_gain_db:.2f}dB"
        )

    if music_idx is not None:
        fc_parts.append(f"{v_chain},asplit=2[v_mix][v_sc]")
    else:
        fc_parts.append(f"{v_chain}[v_mix]")
    mix_labels.append("[v_mix]")

    # 2. Sidechain-ducked background music bed
    if music_idx is not None:
        fade_out_st = max(0.0, duration - min(1.2, duration * 0.2))
        fade_out_d = max(0.1, duration - fade_out_st)
        fc_parts.append(
            f"[{music_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
            f"highpass=f=45,"
            f"equalizer=f=2000:t=q:w=1.0:g=-3.0,"
            f"afade=t=in:st=0:d=0.35,"
            f"afade=t=out:st={fade_out_st:.3f}:d={fade_out_d:.3f},"
            f"volume={music_gain_db:.2f}dB[m_pre]"
        )
        fc_parts.append(
            f"[m_pre][v_sc]sidechaincompress="
            f"threshold={duck_threshold}:ratio={duck_ratio}:"
            f"attack={duck_attack_ms}:release={duck_release_ms}:knee=4[m_ducked]"
        )
        mix_labels.append("[m_ducked]")

    # 3. Continuous quiet physical room-tone bed (file or synthesized profile)
    rt_fade_out_st = max(0.0, duration - 0.5)
    if rt_idx is not None:
        fc_parts.append(
            f"[{rt_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.25,afade=t=out:st={rt_fade_out_st:.3f}:d=0.5,"
            f"volume={room_tone_gain_db:.2f}dB[rt_bed]"
        )
        mix_labels.append("[rt_bed]")
    elif synth_room_tone and synth_room_tone in SYNTH_ROOM_TONE_PROFILES:
        eq_str = SYNTH_ROOM_TONE_PROFILES[synth_room_tone]
        fc_parts.append(
            f"anoisesrc=color=pink:sample_rate=48000:amplitude=0.05:duration={duration:.3f},"
            f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"{eq_str},"
            f"afade=t=in:st=0:d=0.25,afade=t=out:st={rt_fade_out_st:.3f}:d=0.5,"
            f"volume={room_tone_gain_db:.2f}dB[rt_bed]"
        )
        mix_labels.append("[rt_bed]")

    # 4. L/R stereo-panned SFX cues -> split into wet room-reflected bus & dry sub bus
    reverb_filter = ROOM_REVERB_PRESETS.get(room_reverb)
    wet_sfx_labels: List[str] = []
    dry_sfx_labels: List[str] = []

    for i, sfx in enumerate(valid_sfx):
        delay_ms = int(round(sfx["time_sec"] * 1000.0))
        lbl = f"[sfx_{i}]"
        ops = [
            "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo",
            f"volume={sfx['gain_db']:.2f}dB",
        ]
        pan_f = build_stereo_pan_filter(sfx["pan"])
        if pan_f:
            ops.append(pan_f)
        if sfx["fade_in"] > 0.0:
            ops.append(f"afade=t=in:st=0:d={sfx['fade_in']:.3f}")
        if delay_ms > 0:
            ops.append(f"adelay={delay_ms}|{delay_ms}")
        ops.append(f"apad=whole_dur={duration:.3f}")
        ops.append(f"atrim=0:{duration:.3f}")
        ops.append("asetpts=PTS-STARTPTS")
        fc_parts.append(f"[{sfx['idx']}:a]{','.join(ops)}{lbl}")
        if reverb_filter and sfx["reverb"]:
            wet_sfx_labels.append(lbl)
        else:
            dry_sfx_labels.append(lbl)

    if wet_sfx_labels:
        if len(wet_sfx_labels) > 1:
            fc_parts.append(
                f"{''.join(wet_sfx_labels)}amix=inputs={len(wet_sfx_labels)}:"
                f"duration=first:dropout_transition=0:normalize=0,{reverb_filter},"
                f"alimiter=limit=0.90[sfx_wet]"
            )
        else:
            fc_parts.append(f"{wet_sfx_labels[0]}{reverb_filter},alimiter=limit=0.90[sfx_wet]")
        mix_labels.append("[sfx_wet]")

    if dry_sfx_labels:
        if len(dry_sfx_labels) > 1:
            fc_parts.append(
                f"{''.join(dry_sfx_labels)}amix=inputs={len(dry_sfx_labels)}:"
                f"duration=first:dropout_transition=0:normalize=0,"
                f"alimiter=limit=0.90[sfx_dry]"
            )
        else:
            fc_parts.append(f"{dry_sfx_labels[0]}alimiter=limit=0.90[sfx_dry]")
        mix_labels.append("[sfx_dry]")

    # 5. Unity-gain sum (normalize=0 preserves exact vocal + music + room-tone + SFX balance!)
    if len(mix_labels) > 1:
        fc_parts.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:"
            f"duration=first:dropout_transition=0:normalize=0[bus]"
        )
    else:
        fc_parts.append("[v_mix]anull[bus]")

    return inputs, ";".join(fc_parts), len(valid_sfx)


def master_spatial_audio(
    out_wav: str,
    voice_path: Optional[str],
    audio_in_path: Optional[str],
    duration: float,
    music_path: Optional[str] = None,
    sfx_cues: Optional[List[Dict[str, Any]]] = None,
    room_tone_path: Optional[str] = None,
    synth_room_tone: Optional[str] = None,
    voice_start: float = 0.0,
    voice_gain_db: float = 0.0,
    music_start: float = 0.0,
    music_gain_db: float = -15.0,
    room_tone_gain_db: float = -34.0,
    room_reverb: str = "studio",
    target_lufs: float = -14.0,
    target_tp: float = -1.5,
    target_lra: float = 9.0,
    single_pass: bool = False,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Runs 2-pass EBU R128 loudnorm spatial audio mastering to a 48 kHz stereo WAV."""
    inputs, base_fc, sfx_count = build_spatial_audio_graph(
        voice_path=voice_path,
        audio_in_path=audio_in_path,
        duration=duration,
        music_path=music_path,
        sfx_cues=sfx_cues,
        room_tone_path=room_tone_path,
        synth_room_tone=synth_room_tone,
        voice_start=voice_start,
        voice_gain_db=voice_gain_db,
        music_start=music_start,
        music_gain_db=music_gain_db,
        room_tone_gain_db=room_tone_gain_db,
        room_reverb=room_reverb,
    )

    stats: Dict[str, Any] = {}
    pass1_fc = f"{base_fc};[bus]loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:print_format=json[out]"
    p1_cmd = ["ffmpeg", "-y", "-hide_banner", *inputs, "-filter_complex", pass1_fc, "-map", "[out]", "-f", "null", "-"]

    if dry_run:
        return {
            "dry_run": True,
            "audio_pass1_cmd": p1_cmd,
            "sfx_count": sfx_count,
            "target_lufs": target_lufs,
        }

    if not single_pass:
        p1 = subprocess.run(p1_cmd, capture_output=True, text=True, check=True)
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)
        if m:
            stats = json.loads(m.group(0))

    if stats and stats.get("input_i") not in (None, "-inf"):
        ln_filter = (
            f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:"
            f"measured_I={stats['input_i']}:"
            f"measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:"
            f"measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}:linear=true:print_format=summary"
        )
    else:
        ln_filter = f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}"

    final_fc = f"{base_fc};[bus]{ln_filter}[out]"
    p2_cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        *inputs,
        "-filter_complex",
        final_fc,
        "-map",
        "[out]",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-c:a",
        "pcm_s16le",
        out_wav,
    ]
    subprocess.run(p2_cmd, check=True)

    return {
        "out_wav": out_wav,
        "duration_sec": round(duration, 3),
        "sfx_count": sfx_count,
        "target_lufs": target_lufs,
        "measured_pass1": stats,
    }


def encode_delivery_mp4(
    video_path: str,
    master_audio_wav: Optional[str],
    out_mp4: str,
    width: int = 1080,
    height: int = 1920,
    grain: float = 5.0,
    bloom_opacity: float = 0.14,
    bloom_sigma: float = 18.0,
    vignette: float = 0.30,
    crf: int = 22,
    preset: str = "medium",
    audio_bitrate: str = "192k",
    fps: Optional[int] = None,
    max_mb: float = 40.0,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Applies Tip 5 Optics filter graph + muxes mastered audio + enforces <40 MB size cap."""
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    v_fc, v_out_lbl = build_optics_filter(
        width=width,
        height=height,
        grain=grain,
        bloom_opacity=bloom_opacity,
        bloom_sigma=bloom_sigma,
        vignette=vignette,
        fps=fps,
    )

    def _build_cmd(cur_crf: int) -> List[str]:
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", video_path]
        if master_audio_wav:
            cmd += ["-i", master_audio_wav]
        cmd += ["-filter_complex", v_fc, "-map", v_out_lbl]
        if master_audio_wav:
            cmd += ["-map", "1:a:0", "-c:a", "aac", "-b:a", audio_bitrate, "-ar", "48000", "-ac", "2"]
        else:
            cmd += ["-an"]
        cmd += [
            "-c:v",
            "libx264",
            "-preset",
            preset,
            "-crf",
            str(cur_crf),
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-shortest",
            out_mp4,
        ]
        return cmd

    if dry_run:
        return {"dry_run": True, "video_cmd": _build_cmd(crf), "optics_filter": v_fc}

    used_crf = crf
    crf_ladder = [crf, max(crf + 2, 24), max(crf + 4, 26), max(crf + 6, 28)]
    size_mb = 0.0

    for attempt_crf in crf_ladder:
        used_crf = attempt_crf
        subprocess.run(_build_cmd(attempt_crf), check=True)
        size_mb = os.path.getsize(out_mp4) / (1024.0 * 1024.0)
        if max_mb <= 0 or size_mb <= max_mb:
            break

    meta = probe_media(out_mp4)
    return {
        "out_mp4": out_mp4,
        "size_mb": round(size_mb, 2),
        "under_max_mb": max_mb <= 0 or size_mb <= max_mb,
        "max_mb": max_mb,
        "crf_used": used_crf,
        "width": meta["width"],
        "height": meta["height"],
        "duration_sec": round(meta["duration"], 3),
        "r_frame_rate": meta["r_frame_rate"],
    }


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="clip-forge Tip 5 Optics + Spatial Audio post-pass & <40 MB GitHub delivery encoder"
    )
    p.add_argument("--video", default=None, help="Input rendered HyperFrames video (.mp4/.mov)")
    p.add_argument("--out", required=True, help="Final delivery .mp4 (or .wav with --audio-only)")
    p.add_argument("--audio-only", action="store_true", help="Only run spatial audio mastering to WAV")

    # Audio stems
    p.add_argument("--voice", default=None, help="Archival speaker audio/video (applies broadcast vocal EQ/comp)")
    p.add_argument("--audio-in", default=None, help="Pre-mixed audio file (skips vocal EQ; adds room-tone/SFX/loudnorm)")
    p.add_argument("--music", default=None, help="Optional background music bed (sidechain-ducked under voice)")
    p.add_argument("--sfx", default=None, help="JSON cue list [{path, time_sec, gain_db, pan|x_px, reverb}]")
    p.add_argument("--room-tone", default=None, help="Optional physical room-tone WAV/MP3 bed")
    p.add_argument(
        "--synth-room-tone",
        choices=list(SYNTH_ROOM_TONE_PROFILES.keys()),
        default=None,
        help="Synthesize a quiet continuous physical room-tone bed if no --room-tone file is provided",
    )
    p.add_argument("--room-reverb", choices=list(ROOM_REVERB_PRESETS.keys()), default="studio", help="Short room early-reflection reverb on foley bus")
    p.add_argument("--duration", type=float, default=None, help="Override target duration in seconds")
    p.add_argument("--voice-start", type=float, default=0.0, help="Trim start offset for --voice (sec)")
    p.add_argument("--voice-gain", type=float, default=0.0, help="Primary voice/audio pre-gain (dB)")
    p.add_argument("--music-start", type=float, default=0.0, help="Start offset into --music (sec)")
    p.add_argument("--music-gain", type=float, default=-15.0, help="Music bed base gain (dB)")
    p.add_argument("--room-tone-gain", type=float, default=-34.0, help="Quiet room-tone bed gain (dB)")
    p.add_argument("--target-lufs", type=float, default=-14.0, help="EBU R128 integrated loudness target (LUFS)")
    p.add_argument("--target-tp", type=float, default=-1.5, help="True peak ceiling (dBTP)")
    p.add_argument("--single-pass-audio", action="store_true", help="Skip Pass 1 loudnorm analysis")

    # Optics & delivery encode
    p.add_argument("--optics-preset", choices=list(OPTICS_PRESETS.keys()), default="editorial", help="Tip 5 Optics lens preset")
    p.add_argument("--grain", type=float, default=None, help="Override 35mm optical film grain strength (0-20)")
    p.add_argument("--bloom", type=float, default=None, help="Override soft highlight bloom opacity (0.0-0.4)")
    p.add_argument("--bloom-sigma", type=float, default=None, help="Override highlight bloom blur sigma")
    p.add_argument("--vignette", type=float, default=None, help="Override optical vignette angle in radians (0 to disable)")
    p.add_argument("--width", type=int, default=1080, help="Delivery width (default 1080)")
    p.add_argument("--height", type=int, default=1920, help="Delivery height (default 1920)")
    p.add_argument("--fps", type=int, default=None, help="Optional output FPS override (e.g., 30 or 60)")
    p.add_argument("--crf", type=int, default=22, help="H.264 CRF target (default 22)")
    p.add_argument("--preset", default="medium", help="x264 encoder preset (default medium)")
    p.add_argument("--max-mb", type=float, default=40.0, help="GitHub delivery size ceiling in MB (default 40.0)")
    p.add_argument("--keep-audio-wav", default=None, help="Optional path to save the mastered 48kHz WAV")
    p.add_argument("--dry-run", action="store_true", help="Print FFmpeg commands as JSON without executing")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    if not args.audio_only and not args.video:
        raise SystemExit("Error: --video is required unless --audio-only is specified.")

    sfx_list: List[Dict[str, Any]] = []
    if args.sfx and os.path.exists(args.sfx):
        with open(args.sfx, "r", encoding="utf-8") as fh:
            loaded = json.load(fh)
            sfx_list = loaded if isinstance(loaded, list) else loaded.get("cues", [])

    # Determine duration & primary audio source
    video_info = probe_media(args.video) if (args.video and os.path.exists(args.video)) else None
    eff_audio_in = args.audio_in
    if not args.voice and not eff_audio_in and video_info and video_info["has_audio"]:
        eff_audio_in = args.video

    if args.duration is not None:
        duration = float(args.duration)
    elif video_info:
        duration = video_info["duration"]
    elif args.voice and os.path.exists(args.voice):
        duration = max(0.5, probe_media(args.voice)["duration"] - args.voice_start)
    elif eff_audio_in and os.path.exists(eff_audio_in):
        duration = probe_media(eff_audio_in)["duration"]
    else:
        duration = 60.0

    # Resolve optics parameters from preset + overrides
    opt = dict(OPTICS_PRESETS[args.optics_preset])
    if args.grain is not None:
        opt["grain"] = args.grain
    if args.bloom is not None:
        opt["bloom_opacity"] = args.bloom
    if args.bloom_sigma is not None:
        opt["bloom_sigma"] = args.bloom_sigma
    if args.vignette is not None:
        opt["vignette"] = args.vignette

    has_any_audio = bool(args.voice or eff_audio_in)
    report: Dict[str, Any] = {"optics": opt}

    if args.audio_only:
        if not has_any_audio:
            raise SystemExit("Error: --audio-only requires --voice or --audio-in.")
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        report["audio"] = master_spatial_audio(
            out_wav=args.out,
            voice_path=args.voice,
            audio_in_path=eff_audio_in,
            duration=duration,
            music_path=args.music,
            sfx_cues=sfx_list,
            room_tone_path=args.room_tone,
            synth_room_tone=args.synth_room_tone,
            voice_start=args.voice_start,
            voice_gain_db=args.voice_gain,
            music_start=args.music_start,
            music_gain_db=args.music_gain,
            room_tone_gain_db=args.room_tone_gain,
            room_reverb=args.room_reverb,
            target_lufs=args.target_lufs,
            target_tp=args.target_tp,
            single_pass=args.single_pass_audio,
            dry_run=args.dry_run,
        )
        print(json.dumps(report, indent=2))
        return

    with tempfile.TemporaryDirectory(prefix="clipforge_post_") as tmpdir:
        master_wav: Optional[str] = None
        if has_any_audio:
            master_wav = args.keep_audio_wav or os.path.join(tmpdir, "master_spatial_48k.wav")
            report["audio"] = master_spatial_audio(
                out_wav=master_wav,
                voice_path=args.voice,
                audio_in_path=eff_audio_in,
                duration=duration,
                music_path=args.music,
                sfx_cues=sfx_list,
                room_tone_path=args.room_tone,
                synth_room_tone=args.synth_room_tone,
                voice_start=args.voice_start,
                voice_gain_db=args.voice_gain,
                music_start=args.music_start,
                music_gain_db=args.music_gain,
                room_tone_gain_db=args.room_tone_gain,
                room_reverb=args.room_reverb,
                target_lufs=args.target_lufs,
                target_tp=args.target_tp,
                single_pass=args.single_pass_audio,
                dry_run=args.dry_run,
            )

        report["delivery"] = encode_delivery_mp4(
            video_path=args.video,
            master_audio_wav=master_wav if has_any_audio else None,
            out_mp4=args.out,
            width=args.width,
            height=args.height,
            grain=opt["grain"],
            bloom_opacity=opt["bloom_opacity"],
            bloom_sigma=opt["bloom_sigma"],
            vignette=opt["vignette"],
            crf=args.crf,
            preset=args.preset,
            fps=args.fps,
            max_mb=args.max_mb,
            dry_run=args.dry_run,
        )

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
