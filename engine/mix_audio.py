"""Broadcast Audio Mixer for clip-forge (-14 LUFS, Voice EQ/Comp, Sidechain Ducking, Timed SFX).

Usage:
    python3 -m engine.mix_audio \
        --voice speaker.wav \
        --music bed.mp3 \
        --sfx cues.json \
        --out mix_master.wav \
        --music-gain -14 \
        --target-lufs -14
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from typing import Any, Dict, List, Optional


def _probe_duration(path: str) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        path,
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return max(0.1, float(out))


def mix_broadcast_audio(
    voice_path: str,
    out_path: str,
    music_path: Optional[str] = None,
    sfx_cues: Optional[List[Dict[str, Any]]] = None,
    duration: Optional[float] = None,
    voice_start: float = 0.0,
    voice_gain_db: float = 0.0,
    music_gain_db: float = -14.0,
    music_start: float = 0.0,
    duck_threshold: float = 0.025,
    duck_ratio: float = 6.0,
    duck_attack_ms: float = 25.0,
    duck_release_ms: float = 350.0,
    target_lufs: float = -14.0,
    target_tp: float = -1.5,
    target_lra: float = 11.0,
    two_pass_loudnorm: bool = True,
) -> Dict[str, Any]:
    """Mix voice + sidechain-ducked music bed + exact-timestamp SFX cues and normalize to -14 LUFS."""
    if not os.path.exists(voice_path):
        raise FileNotFoundError(f"Voice file not found: {voice_path}")

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    eff_dur = float(duration) if duration is not None else max(0.5, _probe_duration(voice_path) - voice_start)

    inputs: List[str] = []
    # Input 0: Speaker voice
    if voice_start > 0.0:
        inputs += ["-ss", f"{voice_start:.3f}"]
    inputs += ["-t", f"{eff_dur:.3f}", "-i", voice_path]

    next_idx = 1
    music_idx: Optional[int] = None
    if music_path and os.path.exists(music_path):
        music_idx = next_idx
        next_idx += 1
        inputs += ["-stream_loop", "-1"]
        if music_start > 0.0:
            inputs += ["-ss", f"{music_start:.3f}"]
        inputs += ["-t", f"{eff_dur:.3f}", "-i", music_path]

    valid_sfx: List[Dict[str, Any]] = []
    for cue in (sfx_cues or []):
        p = str(cue.get("path", ""))
        if p and os.path.exists(p):
            valid_sfx.append({
                "idx": next_idx,
                "path": p,
                "time_sec": max(0.0, float(cue.get("time_sec", cue.get("t", 0.0)))),
                "gain_db": float(cue.get("gain_db", -6.0)),
                "fade_in": float(cue.get("fade_in", 0.0)),
                "fade_out": float(cue.get("fade_out", 0.0)),
            })
            inputs += ["-i", p]
            next_idx += 1

    # Build filter_complex
    fc_parts: List[str] = []

    # 1. Broadcast vocal chain: 48kHz stereo -> highpass -> de-mud -> presence -> leveling comp
    v_chain = (
        f"[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
        f"atrim=0:{eff_dur:.3f},asetpts=PTS-STARTPTS,"
        f"highpass=f=80,"
        f"equalizer=f=240:t=q:w=1.2:g=-1.8,"
        f"equalizer=f=3200:t=q:w=1.1:g=2.5,"
        f"acompressor=threshold=-18dB:ratio=3:attack=10:release=120:makeup=2.5,"
        f"volume={voice_gain_db:.2f}dB"
    )
    if music_idx is not None:
        fc_parts.append(f"{v_chain},asplit=2[v_mix][v_sc]")
    else:
        fc_parts.append(f"{v_chain}[v_mix]")

    mix_labels: List[str] = ["[v_mix]"]

    # 2. Background music bed with automatic sidechain ducking beneath speech
    if music_idx is not None:
        fade_out_st = max(0.0, eff_dur - min(1.2, eff_dur * 0.2))
        fade_out_d = max(0.1, eff_dur - fade_out_st)
        fc_parts.append(
            f"[{music_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{eff_dur:.3f},asetpts=PTS-STARTPTS,"
            f"equalizer=f=1800:t=q:w=1.0:g=-3.0,"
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

    # 3. Exact-beat timed SFX cues
    for i, sfx in enumerate(valid_sfx):
        delay_ms = int(round(sfx["time_sec"] * 1000.0))
        lbl = f"[sfx_{i}]"
        chain = (
            f"[{sfx['idx']}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"volume={sfx['gain_db']:.2f}dB"
        )
        if sfx["fade_in"] > 0.0:
            chain += f",afade=t=in:st=0:d={sfx['fade_in']:.3f}"
        if delay_ms > 0:
            chain += f",adelay={delay_ms}|{delay_ms}"
        chain += f",apad=whole_dur={eff_dur:.3f},atrim=0:{eff_dur:.3f},asetpts=PTS-STARTPTS{lbl}"
        fc_parts.append(chain)
        mix_labels.append(lbl)

    # 4. Unity-gain sum (normalize=0 preserves exact vocal + music + SFX gain staging!)
    if len(mix_labels) > 1:
        fc_parts.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:dropout_transition=0:normalize=0[bus]"
        )
    else:
        fc_parts.append("[v_mix]anull[bus]")

    base_fc = ";".join(fc_parts)

    # 5. EBU R128 loudness normalization (-14 LUFS)
    loudnorm_stats: Dict[str, Any] = {}
    if two_pass_loudnorm:
        pass1_fc = f"{base_fc};[bus]loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:print_format=json[out]"
        p1_cmd = ["ffmpeg", "-y", "-hide_banner", *inputs, "-filter_complex", pass1_fc, "-map", "[out]", "-f", "null", "-"]
        p1 = subprocess.run(p1_cmd, capture_output=True, text=True, check=True)
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)
        if m:
            loudnorm_stats = json.loads(m.group(0))

    if loudnorm_stats and loudnorm_stats.get("input_i") not in (None, "-inf"):
        ln_filter = (
            f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:"
            f"measured_I={loudnorm_stats['input_i']}:"
            f"measured_TP={loudnorm_stats['input_tp']}:"
            f"measured_LRA={loudnorm_stats['input_lra']}:"
            f"measured_thresh={loudnorm_stats['input_thresh']}:"
            f"offset={loudnorm_stats['target_offset']}:linear=true:print_format=summary"
        )
    else:
        ln_filter = f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}"

    final_fc = f"{base_fc};[bus]{ln_filter}[out]"
    ext = os.path.splitext(out_path)[1].lower()
    codec_args = ["-c:a", "aac", "-b:a", "192k"] if ext in (".m4a", ".aac", ".mp4") else ["-c:a", "pcm_s16le"]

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
        *codec_args,
        out_path,
    ]
    subprocess.run(p2_cmd, check=True)

    return {
        "out_path": out_path,
        "duration_sec": round(eff_dur, 3),
        "music_enabled": music_idx is not None,
        "sfx_count": len(valid_sfx),
        "target_lufs": target_lufs,
        "measured_pass1": loudnorm_stats,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="clip-forge broadcast audio mixer (-14 LUFS + sidechain ducking)")
    parser.add_argument("--voice", required=True, help="Speaker audio or video file (WAV/MP3/MP4)")
    parser.add_argument("--music", default=None, help="Optional background music bed (MP3/WAV)")
    parser.add_argument("--sfx", default=None, help="Optional JSON file with [{path, time_sec, gain_db}] cues")
    parser.add_argument("--out", required=True, help="Output mixed audio path (.wav or .m4a)")
    parser.add_argument("--duration", type=float, default=None, help="Target mix duration in seconds")
    parser.add_argument("--voice-start", type=float, default=0.0, help="Trim start offset for voice (sec)")
    parser.add_argument("--voice-gain", type=float, default=0.0, help="Voice pre-mix gain (dB)")
    parser.add_argument("--music-gain", type=float, default=-14.0, help="Music bed base gain (dB)")
    parser.add_argument("--music-start", type=float, default=0.0, help="Start offset into music bed (sec)")
    parser.add_argument("--target-lufs", type=float, default=-14.0, help="Integrated loudness target (LUFS)")
    parser.add_argument("--single-pass", action="store_true", help="Skip 2-pass loudnorm measurement")
    args = parser.parse_args()

    sfx_list: List[Dict[str, Any]] = []
    if args.sfx and os.path.exists(args.sfx):
        with open(args.sfx, "r", encoding="utf-8") as fh:
            loaded = json.load(fh)
            sfx_list = loaded if isinstance(loaded, list) else loaded.get("cues", [])

    result = mix_broadcast_audio(
        voice_path=args.voice,
        out_path=args.out,
        music_path=args.music,
        sfx_cues=sfx_list,
        duration=args.duration,
        voice_start=args.voice_start,
        voice_gain_db=args.voice_gain,
        music_gain_db=args.music_gain,
        music_start=args.music_start,
        target_lufs=args.target_lufs,
        two_pass_loudnorm=not args.single_pass,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
