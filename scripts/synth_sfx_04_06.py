#!/usr/bin/env python3
"""
Procedural Foley & Transition SFX Synthesizer — Episodes #04, #05 & #06
=====================================================================
Generates 11 studio-grade, tactile, physical-DSP 48 kHz stereo 16-bit PCM WAV
sound effects for @stevencasteel Episodes:
  - #04 Alan Watts      (Sunlit Shoji Doors × Water Caustics × Wet Sumi Ink)
  - #05 Joseph Campbell (3D Theater Proscenium × Gel Spotlights × Fly-Wires)
  - #06 Ram Dass        (16mm Celluloid Strips × Glass Pebbles × Dymo Tape)

Uses NumPy for high-precision DSP (Minnaert bubble chirps, Helmholtz stick-slip
creak modeling, jawari-bridge harmonic formants, time-varying state-variable
filters, inharmonic modal banks, seamless circular-wrapped projector loops,
studio early reflections, and soft-knee peak limiting at -1.0 dBFS).

Usage:
    python3 scripts/synth_sfx_04_06.py --out-dir /path/to/procedural
    python3 scripts/synth_sfx_04_06.py --out-dir /path/to/procedural --only shoji_door_slide dymo_label_click
    python3 scripts/synth_sfx_04_06.py --out-dir /path/to/procedural --seed 108
"""

from __future__ import annotations

import argparse
import math
import wave
from pathlib import Path
from typing import Callable, Dict, Tuple

import numpy as np

SR_DEFAULT = 48_000


# ---------------------------------------------------------------------------
# Core DSP Primitives (matching scripts/synth_sfx.py standard)
# ---------------------------------------------------------------------------

def pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Spectral 1/f pink noise via FFT shaping."""
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0)
    scale = np.ones_like(freqs)
    scale[1:] = 1.0 / np.sqrt(freqs[1:])
    scale[0] = 0.0
    pink = np.fft.irfft(spec * scale, n=n)
    return pink / (np.max(np.abs(pink)) + 1e-12)


def brown_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """1/f^2 brownian noise via FFT shaping with DC removed."""
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0)
    scale = np.zeros_like(freqs)
    scale[1:] = 1.0 / freqs[1:]
    brown = np.fft.irfft(spec * scale, n=n)
    return brown / (np.max(np.abs(brown)) + 1e-12)


def biquad_filter(
    x: np.ndarray,
    sr: int,
    ftype: str,
    fc: float,
    q: float = 0.707,
    gain_db: float = 0.0,
    circular: bool = False,
) -> np.ndarray:
    """Direct Form II Transposed static biquad via FFT convolution (linear or circular)."""
    fc = float(np.clip(fc, 15.0, sr * 0.48))
    w0 = 2.0 * math.pi * fc / sr
    cos_w0 = math.cos(w0)
    sin_w0 = math.sin(w0)
    alpha = sin_w0 / (2.0 * max(q, 1e-4))

    if ftype == "lowpass":
        b0 = (1.0 - cos_w0) * 0.5
        b1 = 1.0 - cos_w0
        b2 = (1.0 - cos_w0) * 0.5
        a0 = 1.0 + alpha
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha
    elif ftype == "highpass":
        b0 = (1.0 + cos_w0) * 0.5
        b1 = -(1.0 + cos_w0)
        b2 = (1.0 + cos_w0) * 0.5
        a0 = 1.0 + alpha
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha
    elif ftype == "bandpass":
        b0 = alpha
        b1 = 0.0
        b2 = -alpha
        a0 = 1.0 + alpha
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha
    elif ftype == "peaking":
        A = 10.0 ** (gain_db / 40.0)
        b0 = 1.0 + alpha * A
        b1 = -2.0 * cos_w0
        b2 = 1.0 - alpha * A
        a0 = 1.0 + alpha / A
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha / A
    else:
        raise ValueError(f"Unknown filter type: {ftype}")

    b0 /= a0
    b1 /= a0
    b2 /= a0
    a1 /= a0
    a2 /= a0

    if circular:
        freqs = np.fft.rfftfreq(len(x), d=1.0 / sr)
        w = 2.0 * np.pi * freqs / sr
        ejw1 = np.exp(-1j * w)
        ejw2 = np.exp(-2j * w)
        H = (b0 + b1 * ejw1 + b2 * ejw2) / (1.0 + a1 * ejw1 + a2 * ejw2)
        return np.fft.irfft(np.fft.rfft(x) * H, n=len(x))

    ir_len = min(len(x), max(256, int(sr * min(1.5, max(0.08, q / max(fc, 20.0) * 8.0)))))
    ir = np.zeros(ir_len, dtype=np.float64)
    z1 = 0.0
    z2 = 0.0
    for i in range(ir_len):
        inp = 1.0 if i == 0 else 0.0
        out = b0 * inp + z1
        z1 = b1 * inp - a1 * out + z2
        z2 = b2 * inp - a2 * out
        ir[i] = out

    n_fft = 1 << (len(x) + ir_len - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, n_fft) * np.fft.rfft(ir, n_fft), n_fft)[: len(x)]


def svf_time_varying(
    x: np.ndarray,
    sr: int,
    fc_array: np.ndarray,
    q: float = 1.5,
    mode: str = "band",
) -> np.ndarray:
    """Overlap-add time-varying biquad filter for smooth, artifact-free frequency sweeps."""
    n = len(x)
    hop = 64
    win_len = 256
    window = np.hanning(win_len)
    out = np.zeros(n, dtype=np.float64)
    norm = np.zeros(n, dtype=np.float64)

    freqs = np.fft.rfftfreq(win_len * 2, d=1.0 / sr)
    w = 2.0 * np.pi * freqs / sr
    ejw1 = np.exp(-1j * w)
    ejw2 = np.exp(-2j * w)

    for start in range(0, n, hop):
        end = min(start + win_len, n)
        seg = np.zeros(win_len, dtype=np.float64)
        seg[: end - start] = x[start:end] * window[: end - start]
        center_idx = min(n - 1, start + win_len // 2)
        fc = float(np.clip(fc_array[center_idx], 25.0, sr * 0.45))

        w0 = 2.0 * math.pi * fc / sr
        cos_w0 = math.cos(w0)
        sin_w0 = math.sin(w0)
        alpha = sin_w0 / (2.0 * max(q, 0.2))
        if mode == "band":
            b0, b1, b2 = alpha, 0.0, -alpha
        elif mode == "low":
            b0, b1, b2 = (1.0 - cos_w0) * 0.5, 1.0 - cos_w0, (1.0 - cos_w0) * 0.5
        elif mode == "high":
            b0, b1, b2 = (1.0 + cos_w0) * 0.5, -(1.0 + cos_w0), (1.0 + cos_w0) * 0.5
        else:
            raise ValueError(mode)
        a0, a1, a2 = 1.0 + alpha, -2.0 * cos_w0, 1.0 - alpha

        H = (b0 + b1 * ejw1 + b2 * ejw2) / (a0 + a1 * ejw1 + a2 * ejw2)
        filt = np.fft.irfft(np.fft.rfft(seg, win_len * 2) * H, win_len * 2)[: end - start]
        w_slice = window[: end - start]
        out[start:end] += filt * w_slice
        norm[start:end] += w_slice * w_slice

    return out / np.maximum(norm, 1e-6)


def add_room_reflections(
    stereo: np.ndarray,
    sr: int,
    wet: float = 0.16,
    rt60: float = 0.35,
    lpf_hz: float = 5200.0,
    rng: np.random.Generator | None = None,
    circular: bool = False,
) -> np.ndarray:
    """Natural studio early reflections + damped stereo diffuse tail."""
    if rng is None:
        rng = np.random.default_rng(7)
    n = stereo.shape[1]
    ir_len = min(n, int(sr * min(1.6, rt60 * 2.2))) if circular else int(sr * min(1.6, rt60 * 2.2))
    t = np.arange(ir_len) / sr
    decay = np.exp(-6.907755 * t / max(rt60, 0.05))
    out = np.copy(stereo)

    for ch in range(2):
        ir = rng.standard_normal(ir_len) * decay * 0.25
        taps_ms = [4.2, 9.7, 15.1, 22.8, 31.4] if ch == 0 else [5.1, 11.3, 17.6, 25.2, 34.9]
        for idx, ms in enumerate(taps_ms):
            pos = int(sr * ms / 1000.0)
            if pos < ir_len:
                ir[pos] += ((-1) ** idx) * (0.55 / (idx + 1))
        ir = biquad_filter(ir, sr, "lowpass", lpf_hz, 0.707)
        ir = biquad_filter(ir, sr, "highpass", 110.0, 0.707)
        if circular:
            ir_pad = np.zeros(n, dtype=np.float64)
            ir_pad[:ir_len] = ir
            conv = np.fft.irfft(np.fft.rfft(stereo[ch]) * np.fft.rfft(ir_pad), n=n)
        else:
            n_fft = 1 << (n + ir_len - 1).bit_length()
            conv = np.fft.irfft(np.fft.rfft(stereo[ch], n_fft) * np.fft.rfft(ir, n_fft), n_fft)[:n]
        out[ch] = stereo[ch] * (1.0 - wet * 0.35) + conv * wet
    return out


def pan_mono(mono: np.ndarray, pan: np.ndarray | float) -> np.ndarray:
    """Equal-power pan (-1.0 left .. +1.0 right) returning shape (2, N)."""
    p = np.clip((np.asarray(pan, dtype=np.float64) + 1.0) * 0.5, 0.0, 1.0)
    return np.vstack([mono * np.cos(p * math.pi * 0.5), mono * np.sin(p * math.pi * 0.5)])


def finalize_stereo(
    stereo: np.ndarray,
    sr: int,
    target_peak_db: float = -1.0,
    fade_ms: float = 3.0,
    circular: bool = False,
) -> np.ndarray:
    """Remove DC offset, soft-limit, peak-normalize to target_peak_db, optional de-click fade."""
    out = np.array(stereo, dtype=np.float64, copy=True)
    if not np.all(np.isfinite(out)):
        raise ValueError("Non-finite samples detected during SFX synthesis")

    for ch in range(2):
        out[ch] -= np.mean(out[ch])
        out[ch] = biquad_filter(out[ch], sr, "highpass", 22.0, 0.707, circular=circular)

    peak = np.max(np.abs(out)) + 1e-12
    out = out / peak
    out = np.tanh(out * 1.15) / math.tanh(1.15)

    target_amp = 10.0 ** (target_peak_db / 20.0)
    out *= target_amp / (np.max(np.abs(out)) + 1e-12)

    if fade_ms > 0.0 and not circular:
        fade_n = min(int(sr * fade_ms / 1000.0), out.shape[1] // 8)
        if fade_n > 1:
            out[:, :fade_n] *= np.linspace(0.0, 1.0, fade_n)
            out[:, -fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    return out


def write_wav_stereo_16(path: Path, stereo: np.ndarray, sr: int) -> None:
    """Write shape (2, N) float array in [-1, 1] as 48 kHz stereo 16-bit PCM WAV."""
    clipped = np.clip(stereo, -0.9999, 0.9999)
    interleaved = np.empty(clipped.shape[1] * 2, dtype=np.int16)
    interleaved[0::2] = np.round(clipped[0] * 32767.0).astype(np.int16)
    interleaved[1::2] = np.round(clipped[1] * 32767.0).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(interleaved.tobytes())


# ---------------------------------------------------------------------------
# Episode #04 (Alan Watts) — Shoji, Water Caustics, Sumi Ink, Hanko Seal
# ---------------------------------------------------------------------------

def synth_shoji_door_slide(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Wooden cedar-track friction glide + washi-paper resonance for sunlit shoji doors."""
    dur = 0.88
    n = int(sr * dur)
    t = np.arange(n) / sr

    # Stage 1 (0.014s): Crisp cypress frame unstick tap + subtle washi drum tap
    knock = np.zeros(n, dtype=np.float64)
    idx0 = int(0.014 * sr)
    lt0 = np.arange(n - idx0) / sr
    knock[idx0:] = (
        0.52 * np.sin(2.0 * math.pi * 215.0 * lt0) * np.exp(-lt0 / 0.022)
        + 0.34 * np.sin(2.0 * math.pi * 485.0 * lt0) * np.exp(-lt0 / 0.014)
        + 0.18 * np.sin(2.0 * math.pi * 1120.0 * lt0) * np.exp(-lt0 / 0.008)
    )
    knock_p = pan_mono(knock, -0.45)

    # Stage 2 (0.028s - 0.720s): Cedar sill groove sliding friction gliding L -> R
    u = np.clip((t - 0.028) / 0.692, 0.0, 1.0)
    glide_env = np.where(
        (t >= 0.028) & (t <= 0.720),
        (np.sin(math.pi * u) ** 0.52) * (0.88 + 0.12 * np.sin(2.0 * math.pi * 3.8 * u)),
        0.0,
    )
    # Subtle wood-grain micro-modulation (38-58 Hz cedar groove texture)
    grain_mod = 0.74 + 0.26 * np.sin(2.0 * math.pi * (42.0 * t + 1.8 * np.sin(2.0 * math.pi * 2.1 * t)))

    fc_track = 285.0 + 115.0 * np.sin(math.pi * u)
    bL, bR = brown_noise(n, rng), brown_noise(n, rng)
    pL, pR = pink_noise(n, rng), pink_noise(n, rng)

    cedar_L = svf_time_varying(bL, sr, fc_track, q=2.8, mode="band") * 1.25
    cedar_R = svf_time_varying(bR, sr, fc_track * 1.04, q=2.8, mode="band") * 1.25
    sill_L = biquad_filter(pL, sr, "bandpass", 1320.0, 2.2) * grain_mod * 0.52
    sill_R = biquad_filter(pR, sr, "bandpass", 1390.0, 2.2) * grain_mod * 0.52
    washi_L = biquad_filter(pL, sr, "bandpass", 3100.0, 1.5) * 0.22
    washi_R = biquad_filter(pR, sr, "bandpass", 3280.0, 1.5) * 0.22

    pan_curve = -0.48 + 0.96 * u
    p = np.clip((pan_curve + 1.0) * 0.5, 0.0, 1.0)
    slide = np.vstack([
        (cedar_L + sill_L + washi_L) * glide_env * np.cos(p * math.pi * 0.5),
        (cedar_R + sill_R + washi_R) * glide_env * np.sin(p * math.pi * 0.5),
    ])

    # Stage 3 (0.725s): Soft cedar jamb stop-bump + airy washi-screen settle
    stop = np.zeros(n, dtype=np.float64)
    idx_s = int(0.725 * sr)
    lts = np.arange(n - idx_s) / sr
    stop[idx_s:] = (
        0.72 * np.sin(2.0 * math.pi * 142.0 * lts) * np.exp(-lts / 0.036)
        + 0.35 * np.sin(2.0 * math.pi * 296.0 * lts) * np.exp(-lts / 0.020)
        + 0.16 * np.sin(2.0 * math.pi * 640.0 * lts) * np.exp(-lts / 0.014)
    )
    stop_p = pan_mono(stop, 0.45)

    stereo = knock_p + slide + stop_p
    stereo = add_room_reflections(stereo, sr, wet=0.18, rt60=0.34, lpf_hz=4800.0, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_water_caustic_drip(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Minnaert resonant liquid bubble-drop chirps + translucent turquoise caustic shimmer."""
    dur = 1.28
    n = int(sr * dur)
    t = np.arange(n) / sr
    stereo = np.zeros((2, n), dtype=np.float64)

    def add_droplet(t0: float, f_start: float, f_end: float, dur_ms: float, amp: float, pan_val: float) -> None:
        idx = int(t0 * sr)
        if idx >= n:
            return
        lt = np.arange(n - idx) / sr
        tau_sweep = dur_ms / 1000.0
        # Physical Minnaert cavity collapse: rapid upward pitch chirp
        f_inst = f_start + (f_end - f_start) * (1.0 - np.exp(-lt / (tau_sweep * 0.55)))
        phase = 2.0 * math.pi * np.cumsum(f_inst) / sr
        env = (1.0 - np.exp(-lt / 0.0018)) * np.exp(-lt / tau_sweep)
        bubble = np.sin(phase) * env + 0.18 * np.sin(2.0 * phase) * np.exp(-lt / (tau_sweep * 0.55))

        # Tiny initial water-surface meniscus impact tick (2ms)
        splash = biquad_filter(
            rng.standard_normal(n - idx) * np.exp(-lt / 0.0045),
            sr,
            "bandpass",
            min(f_end * 1.6, 6500.0),
            2.4,
        ) * 0.25

        sig = np.zeros(n, dtype=np.float64)
        sig[idx:] = (bubble + splash) * amp
        stereo[:] += pan_mono(sig, pan_val)

    # Primary resonant drop + secondary crown bead + tiny sparkle satellite
    add_droplet(0.030, f_start=580.0, f_end=1540.0, dur_ms=42.0, amp=1.00, pan_val=-0.16)
    add_droplet(0.185, f_start=940.0, f_end=2180.0, dur_ms=30.0, amp=0.58, pan_val=0.24)
    add_droplet(0.320, f_start=1280.0, f_end=2650.0, dur_ms=22.0, amp=0.34, pan_val=-0.08)

    # Subtle turquoise caustic ripple shimmer tail (gentle undulating aqueous harmonics)
    shimmer_env = np.where(t >= 0.04, (1.0 - np.exp(-(t - 0.04) / 0.08)) * np.exp(-(t - 0.04) / 0.42), 0.0)
    fc_shim_L = 1950.0 + 750.0 * np.sin(2.0 * math.pi * 4.2 * t)
    fc_shim_R = 2150.0 + 750.0 * np.cos(2.0 * math.pi * 3.7 * t)
    sL = svf_time_varying(pink_noise(n, rng), sr, fc_shim_L, q=4.5, mode="band") * shimmer_env * 0.22
    sR = svf_time_varying(pink_noise(n, rng), sr, fc_shim_R, q=4.5, mode="band") * shimmer_env * 0.22
    # Gentle aqueous harmonic shimmer chord (D6 + A6 ultra-soft glass-water refraction)
    ring_L = (0.06 * np.sin(2.0 * math.pi * 1174.66 * t) + 0.04 * np.sin(2.0 * math.pi * 1760.0 * t)) * shimmer_env
    ring_R = (0.06 * np.sin(2.0 * math.pi * 1176.20 * t + 0.5) + 0.04 * np.sin(2.0 * math.pi * 1762.1 * t + 0.8)) * shimmer_env
    stereo[0] += sL + ring_L
    stereo[1] += sR + ring_R

    stereo = add_room_reflections(stereo, sr, wet=0.30, rt60=0.62, lpf_hz=6800.0, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_sumi_brush_stroke(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Wet velvety bamboo fude brush sweep across textured washi paper."""
    dur = 0.62
    n = int(sr * dur)
    t = np.arange(n) / sr
    u = t / dur

    # Calligraphic ink-loaded press -> lush wet sweep -> swift tapering flick
    env = np.where(
        u < 0.16,
        (u / 0.16) ** 1.25,
        np.exp(-3.6 * (u - 0.16)) * (0.92 + 0.16 * np.sin(math.pi * u)),
    )

    # Layer 1: Wet ink capillary slide (smooth lower-mid band 420 -> 1080 -> 520 Hz)
    fc_wet = 420.0 + 680.0 * np.exp(-((u - 0.28) / 0.22) ** 2)
    # Layer 2: Silky bamboo/goat-hair bristle drag (1150 -> 2850 -> 1300 Hz)
    fc_bristle = 1150.0 + 1750.0 * np.exp(-((u - 0.24) / 0.18) ** 2)

    pL, pR = pink_noise(n, rng), pink_noise(n, rng)
    wet_L = svf_time_varying(pL, sr, fc_wet, q=1.5, mode="band") * 1.15
    wet_R = svf_time_varying(pR, sr, fc_wet * 1.04, q=1.5, mode="band") * 1.15
    bris_L = svf_time_varying(pL, sr, fc_bristle, q=1.8, mode="band") * 0.90
    bris_R = svf_time_varying(pR, sr, fc_bristle * 1.05, q=1.8, mode="band") * 0.90

    # Layer 3: Washi fiber grain (softer & damper than dry Bristol board, 4.1 kHz)
    fiber_mod = 0.65 + 0.35 * np.sin(2.0 * math.pi * 88.0 * t + 0.9 * np.sin(2.0 * math.pi * 15.0 * t))
    fib_L = biquad_filter(rng.standard_normal(n), sr, "bandpass", 4100.0, 1.5) * fiber_mod * 0.28
    fib_R = biquad_filter(rng.standard_normal(n), sr, "bandpass", 4350.0, 1.5) * fiber_mod * 0.28

    # Dampened brush landing press on calligraphy mat (0.028s)
    press = np.sin(2.0 * math.pi * 185.0 * t) * np.exp(-((t - 0.028) / 0.020) ** 2) * 0.28

    pan = -0.55 + 1.10 * u
    p = np.clip((pan + 1.0) * 0.5, 0.0, 1.0)
    L = ((wet_L + bris_L + fib_L) * env + press) * np.cos(p * math.pi * 0.5)
    R = ((wet_R + bris_R + fib_R) * env + press) * np.sin(p * math.pi * 0.5)

    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.12, rt60=0.22, lpf_hz=4800.0, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_hanko_seal_thump(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Crisp carved soapstone hanko seal stamp thud + subtle cinnabar ink lift-off."""
    dur = 0.42
    n = int(sr * dur)
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    # Phase 1 (0.012s): Authoritative stone seal press onto paper & calligraphy desk
    idx1 = int(0.012 * sr)
    lt1 = np.arange(n - idx1) / sr
    # Low-mid desk body thud (112Hz -> 88Hz slight pitch drop for weight)
    f_desk = 88.0 + 36.0 * np.exp(-lt1 / 0.012)
    desk = np.tanh(np.sin(2.0 * math.pi * np.cumsum(f_desk) / sr) * 1.6) * np.exp(-lt1 / 0.036) * 0.92
    desk += 0.44 * np.sin(2.0 * math.pi * 235.0 * lt1) * np.exp(-lt1 / 0.022)
    # Dense soapstone internal modes (very tight, crisp non-metallic click)
    stone_L = (
        0.42 * np.sin(2.0 * math.pi * 1580.0 * lt1) * np.exp(-lt1 / 0.010)
        + 0.34 * np.sin(2.0 * math.pi * 2890.0 * lt1) * np.exp(-lt1 / 0.007)
        + 0.20 * np.sin(2.0 * math.pi * 4620.0 * lt1) * np.exp(-lt1 / 0.0045)
    )
    stone_R = (
        0.42 * np.sin(2.0 * math.pi * 1592.0 * lt1 + 0.25) * np.exp(-lt1 / 0.010)
        + 0.34 * np.sin(2.0 * math.pi * 2875.0 * lt1 + 0.4) * np.exp(-lt1 / 0.007)
        + 0.20 * np.sin(2.0 * math.pi * 4650.0 * lt1 + 0.3) * np.exp(-lt1 / 0.0045)
    )
    # Crisp paper/stone contact burst
    imp = biquad_filter(rng.standard_normal(n - idx1) * np.exp(-lt1 / 0.0032), sr, "bandpass", 2400.0, 1.1) * 0.72
    L[idx1:] += desk + stone_L + imp
    R[idx1:] += desk * 0.96 + stone_R + imp * 0.94

    # Phase 2 (0.155s): Delicate tacky cinnabar-paste lift-off peel
    idx2 = int(0.155 * sr)
    lt2 = np.arange(n - idx2) / sr
    peel_env = (1.0 - np.exp(-lt2 / 0.004)) * np.exp(-lt2 / 0.018)
    peel_n = biquad_filter(rng.standard_normal(n - idx2) * peel_env, sr, "bandpass", 3100.0, 1.8) * 0.22
    peel_pop = np.sin(2.0 * math.pi * (420.0 + 380.0 * np.exp(-lt2 / 0.008)) * lt2) * np.exp(-lt2 / 0.011) * 0.14
    L[idx2:] += peel_n + peel_pop
    R[idx2:] += peel_n * 0.92 + peel_pop * 1.05

    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.15, rt60=0.25, lpf_hz=4600.0, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


# ---------------------------------------------------------------------------
# Episode #05 (Joseph Campbell) — Theater Curtain, Spotlight Relay, Fly-Rig
# ---------------------------------------------------------------------------

def synth_theater_curtain_whoosh(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Heavy plush velvet drape parting + cascading brass curtain-ring slide."""
    dur = 1.15
    n = int(sr * dur)
    t = np.arange(n) / sr
    u = t / dur

    # Plush velvet curtain velocity curve (smooth heavy acceleration -> billowing settle)
    env = np.where(
        u < 0.34,
        (u / 0.34) ** 1.65,
        np.exp(-3.4 * (u - 0.34)) * (0.95 + 0.08 * np.sin(2.0 * math.pi * 2.5 * u)),
    )

    # Layer 1: Wide parting heavy velvet air-mass & cloth rustle (warm, never brittle)
    fc_velvet = 175.0 + 540.0 * np.exp(-((u - 0.34) / 0.22) ** 2)
    fc_nap = 780.0 + 1450.0 * np.exp(-((u - 0.32) / 0.19) ** 2)

    bL, bR = brown_noise(n, rng), brown_noise(n, rng)
    pL, pR = pink_noise(n, rng), pink_noise(n, rng)

    drape_L = svf_time_varying(bL, sr, fc_velvet, q=1.4, mode="band") * 1.25
    drape_R = svf_time_varying(bR, sr, fc_velvet * 1.05, q=1.4, mode="band") * 1.25
    nap_L = svf_time_varying(pL, sr, fc_nap, q=1.3, mode="band") * 0.58
    nap_R = svf_time_varying(pR, sr, fc_nap * 0.96, q=1.3, mode="band") * 0.58

    # Gentle center-to-wings widening stereo spread as left & right drapes part
    spread_L = 0.65 + 0.35 * u
    spread_R = 0.65 + 0.35 * u
    L = (drape_L + nap_L) * env * spread_L
    R = (drape_R + nap_R) * env * spread_R

    # Layer 2: Brass curtain-ring cascade sliding along steel/wood rod (26 delicate micro-rings)
    for k in range(26):
        # Rings clink faster in the middle of the pull, then bunch softly at the wings
        rk = k / 25.0
        t_ring = 0.08 + 0.66 * (rk ** 0.85) + float(rng.uniform(-0.012, 0.012))
        idx = int(np.clip(t_ring, 0.02, dur - 0.06) * sr)
        lt = np.arange(n - idx) / sr
        f_ring = float(rng.uniform(2650.0, 5600.0))
        ring_sig = (
            0.14 * np.sin(2.0 * math.pi * f_ring * lt) * np.exp(-lt / 0.014)
            + 0.09 * np.sin(2.0 * math.pi * (f_ring * 1.56) * lt) * np.exp(-lt / 0.009)
        ) * (0.45 + 0.55 * math.sin(math.pi * rk))
        # Alternate left & right drape wings moving outward
        wing_pan = ((-1) ** k) * (0.18 + 0.72 * rk)
        p_w = (wing_pan + 1.0) * 0.5
        L[idx:] += ring_sig * math.cos(p_w * math.pi * 0.5)
        R[idx:] += ring_sig * math.sin(p_w * math.pi * 0.5)

    # Layer 3: Subtle proscenium theater hall air bloom
    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.24, rt60=0.52, lpf_hz=4200.0, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_spotlight_relay_clunk(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Theatrical stage breaker switch snap + Bakelite box clunk + warm filament hum."""
    dur = 0.74
    n = int(sr * dur)
    t = np.arange(n) / sr
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    # Phase 1 (0.014s): Spring-loaded toggle pre-detent click
    idx1 = int(0.014 * sr)
    lt1 = np.arange(n - idx1) / sr
    pre = (
        0.34 * np.sin(2.0 * math.pi * 2350.0 * lt1) * np.exp(-lt1 / 0.006)
        + 0.24 * np.sin(2.0 * math.pi * 4800.0 * lt1) * np.exp(-lt1 / 0.004)
    )
    pre += biquad_filter(rng.standard_normal(n - idx1) * np.exp(-lt1 / 0.0025), sr, "bandpass", 3600.0, 1.8) * 0.35
    L[idx1:] += pre * 0.92
    R[idx1:] += pre * 0.85

    # Phase 2 (0.048s): Heavy steel relay slam + Bakelite housing resonance + micro arc-spark
    idx2 = int(0.048 * sr)
    lt2 = np.arange(n - idx2) / sr
    housing = (
        0.80 * np.sin(2.0 * math.pi * 145.0 * lt2) * np.exp(-lt2 / 0.032)
        + 0.55 * np.sin(2.0 * math.pi * 318.0 * lt2) * np.exp(-lt2 / 0.022)
        + 0.36 * np.sin(2.0 * math.pi * 690.0 * lt2) * np.exp(-lt2 / 0.016)
    )
    steel_L = (
        0.52 * np.sin(2.0 * math.pi * 1940.0 * lt2) * np.exp(-lt2 / 0.019)
        + 0.42 * np.sin(2.0 * math.pi * 3720.0 * lt2) * np.exp(-lt2 / 0.013)
        + 0.28 * np.sin(2.0 * math.pi * 5850.0 * lt2) * np.exp(-lt2 / 0.008)
    )
    steel_R = (
        0.52 * np.sin(2.0 * math.pi * 1954.0 * lt2 + 0.3) * np.exp(-lt2 / 0.019)
        + 0.42 * np.sin(2.0 * math.pi * 3702.0 * lt2 + 0.5) * np.exp(-lt2 / 0.013)
        + 0.28 * np.sin(2.0 * math.pi * 5885.0 * lt2 + 0.2) * np.exp(-lt2 / 0.008)
    )
    slam = biquad_filter(rng.standard_normal(n - idx2) * np.exp(-lt2 / 0.0042), sr, "bandpass", 2400.0, 1.3) * 0.90
    arc = biquad_filter(rng.standard_normal(n - idx2) * np.exp(-lt2 / 0.0018), sr, "highpass", 6400.0, 0.9) * 0.42

    L[idx2:] += housing + steel_L + slam + arc * 0.9
    R[idx2:] += housing * 0.95 + steel_R + np.roll(slam, 2) * 0.96 + arc * 1.05

    # Phase 3 (0.052s - 0.72s): Warm incandescent Fresnel lamp filament hum bloom (120/240/360 Hz)
    idx3 = int(0.052 * sr)
    lt3 = np.arange(n - idx3) / sr
    hum_env = (1.0 - np.exp(-lt3 / 0.025)) * np.exp(-lt3 / 0.34)
    hum = (
        0.13 * np.sin(2.0 * math.pi * 120.0 * lt3)
        + 0.075 * np.sin(2.0 * math.pi * 240.0 * lt3 + 0.3)
        + 0.035 * np.sin(2.0 * math.pi * 360.0 * lt3 + 0.7)
        + 0.018 * np.sin(2.0 * math.pi * 480.0 * lt3 + 1.1)
    ) * hum_env
    L[idx3:] += hum
    R[idx3:] += hum * 0.97

    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.18, rt60=0.35, lpf_hz=5500.0, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_fly_rig_rope_creak(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Tactile wooden stage pulley stick-slip creak + taut hemp fly-rope tension rasp."""
    dur = 0.95
    n = int(sr * dur)
    t = np.arange(n) / sr
    u = t / dur

    # Tension envelope: pulley catches weight -> steady pull -> slow creaking halt
    tension = np.where(
        (u >= 0.04) & (u <= 0.92),
        (np.sin(math.pi * np.clip((u - 0.04) / 0.88, 0.0, 1.0)) ** 0.55)
        * (0.78 + 0.22 * np.sin(2.0 * math.pi * 2.2 * u)),
        0.0,
    )

    # Physical Helmholtz stick-slip pulse train (varying slip rate 15 Hz -> 46 Hz -> 14 Hz)
    f_slip = 15.0 + 31.0 * np.exp(-((u - 0.38) / 0.24) ** 2) + 8.0 * np.sin(2.0 * math.pi * 3.1 * u)
    f_slip = np.maximum(f_slip, 9.0)
    phase_slip = np.cumsum(f_slip) / sr
    # Detect integer phase crossings -> crisp stick-slip impulses with slight natural jitter
    crossings = np.where(np.floor(phase_slip[1:]) > np.floor(phase_slip[:-1]))[0]
    exc = np.zeros(n, dtype=np.float64)
    for idx in crossings:
        if tension[idx] < 0.08:
            continue
        pulse_len = min(int(sr * 0.008), n - idx)
        lp = np.arange(pulse_len) / sr
        amp = tension[idx] * float(rng.uniform(0.65, 1.15))
        # Asymmetric sharp stick-release pulse
        exc[idx : idx + pulse_len] += amp * (1.0 - np.exp(-lp / 0.0005)) * np.exp(-lp / 0.0022)

    # Excite wooden pulley sheave & stage beam resonator bank
    wood_modes = [
        (335.0, 8.5, 0.90),
        (685.0, 10.0, 0.82),
        (1240.0, 11.5, 0.65),
        (2160.0, 9.0, 0.38),
    ]
    pulley_L = np.zeros(n, dtype=np.float64)
    pulley_R = np.zeros(n, dtype=np.float64)
    for fc, q, gain in wood_modes:
        pulley_L += biquad_filter(exc, sr, "bandpass", fc, q) * gain
        pulley_R += biquad_filter(exc, sr, "bandpass", fc * 1.012, q) * gain

    # Taut hemp rope fiber tension rasp across wooden sheave
    rope_nL = pink_noise(n, rng) * tension
    rope_nR = pink_noise(n, rng) * tension
    rope_L = biquad_filter(rope_nL, sr, "bandpass", 1550.0, 2.2) * 0.38 + biquad_filter(rope_nL, sr, "bandpass", 3750.0, 1.8) * 0.20
    rope_R = biquad_filter(rope_nR, sr, "bandpass", 1620.0, 2.2) * 0.38 + biquad_filter(rope_nR, sr, "bandpass", 3900.0, 1.8) * 0.20

    # Pan gently across stage loft (-0.28 -> +0.18)
    pan_c = -0.28 + 0.46 * u
    p = np.clip((pan_c + 1.0) * 0.5, 0.0, 1.0)
    L = (pulley_L + rope_L) * np.cos(p * math.pi * 0.5)
    R = (pulley_R + rope_R) * np.sin(p * math.pi * 0.5)

    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.20, rt60=0.40, lpf_hz=4800.0, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


# ---------------------------------------------------------------------------
# Episode #06 (Ram Dass) — Dymo Embosser, 16mm Loop, Glass Cabochon, Tanpura
# ---------------------------------------------------------------------------

def synth_dymo_label_click(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Crisp rhythmic mechanical Dymo plastic embosser dial & punch clicks (3-hit cadence)."""
    dur = 0.86
    n = int(sr * dur)
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    def add_abs_tick(t0: float, f_scale: float, amp: float, pan_val: float) -> None:
        idx = int(t0 * sr)
        if idx >= n:
            return
        lt = np.arange(n - idx) / sr
        sig = (
            0.50 * np.sin(2.0 * math.pi * (3450.0 * f_scale) * lt) * np.exp(-lt / 0.0038)
            + 0.35 * np.sin(2.0 * math.pi * (6200.0 * f_scale) * lt) * np.exp(-lt / 0.0024)
            + 0.25 * np.sin(2.0 * math.pi * (1180.0 * f_scale) * lt) * np.exp(-lt / 0.0055)
        )
        imp = biquad_filter(rng.standard_normal(n - idx) * np.exp(-lt / 0.0018), sr, "bandpass", 4400.0 * f_scale, 1.6)
        sig = (sig + imp * 0.65) * amp
        p = (pan_val + 1.0) * 0.5
        L[idx:] += sig * math.cos(p * math.pi * 0.5)
        R[idx:] += sig * math.sin(p * math.pi * 0.5)

    def add_emboss_punch(t0: float, pitch_var: float, pan_val: float) -> None:
        # 1) Two tiny plastic wheel selection clicks right before the squeeze
        add_abs_tick(max(0.004, t0 - 0.068), f_scale=1.06 * pitch_var, amp=0.28, pan_val=pan_val - 0.05)
        add_abs_tick(max(0.008, t0 - 0.034), f_scale=0.96 * pitch_var, amp=0.34, pan_val=pan_val - 0.02)

        # 2) Authoritative handle squeeze & vinyl tape emboss PUNCH
        idx = int(t0 * sr)
        if idx < n:
            lt = np.arange(n - idx) / sr
            body = (
                0.70 * np.sin(2.0 * math.pi * (790.0 * pitch_var) * lt) * np.exp(-lt / 0.011)
                + 0.55 * np.sin(2.0 * math.pi * (2180.0 * pitch_var) * lt) * np.exp(-lt / 0.0075)
                + 0.42 * np.sin(2.0 * math.pi * (4750.0 * pitch_var) * lt) * np.exp(-lt / 0.0048)
            )
            crimp = biquad_filter(rng.standard_normal(n - idx) * np.exp(-lt / 0.0030), sr, "bandpass", 3600.0, 1.3) * 0.95
            sig = body + crimp
            p = (pan_val + 1.0) * 0.5
            L[idx:] += sig * math.cos(p * math.pi * 0.5)
            R[idx:] += sig * math.sin(p * math.pi * 0.5)

        # 3) Crisp spring-handle release + tape advance click (+64 ms)
        add_abs_tick(t0 + 0.064, f_scale=1.18 * pitch_var, amp=0.56, pan_val=pan_val + 0.06)

    # 3 natural punch hits (can be played together for rapid title typing or sliced individually)
    add_emboss_punch(0.085, pitch_var=1.02, pan_val=-0.12)
    add_emboss_punch(0.345, pitch_var=0.97, pan_val=0.04)
    add_emboss_punch(0.605, pitch_var=1.05, pan_val=0.14)

    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.10, rt60=0.15, lpf_hz=6400.0, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_film_16mm_sprocket_loop(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Seamless exact 2.000 s warm 16mm film projector sprocket pulse (24 fps, circular-wrapped)."""
    dur = 2.000
    n = int(round(sr * dur))
    t = np.arange(n) / sr

    # Exact 48 frames in 2.000 s (24 fps) — circularly wrapped so loop seam is 100% invisible!
    fps = 24
    num_frames = int(round(dur * fps))
    frame_samples = n // num_frames  # exactly 2000 samples @ 48 kHz

    claw_L = np.zeros(n, dtype=np.float64)
    claw_R = np.zeros(n, dtype=np.float64)
    impulse_len = 900
    lt_imp = np.arange(impulse_len) / sr

    # Pre-shape circularly wrapped shutter/claw micro-impulses
    for k in range(num_frames):
        # Gentle organic ±12% amplitude variance + 2.0 Hz reel wobble (4 exact cycles / 2.0 s)
        reel_mod = 0.90 + 0.10 * math.sin(2.0 * math.pi * 4.0 * k / num_frames)
        jitter = float(rng.uniform(0.91, 1.09)) * reel_mod
        base_idx = k * frame_samples

        # Sub-event A: Claw pulls 16mm perforation downward
        a_sig = (
            0.55 * np.sin(2.0 * math.pi * 1240.0 * lt_imp) * np.exp(-lt_imp / 0.0042)
            + 0.42 * np.sin(2.0 * math.pi * 2880.0 * lt_imp) * np.exp(-lt_imp / 0.0028)
            + 0.34 * np.sin(2.0 * math.pi * 430.0 * lt_imp) * np.exp(-lt_imp / 0.0075)
        ) * jitter
        a_noise = rng.standard_normal(impulse_len) * np.exp(-lt_imp / 0.0025) * 0.38 * jitter

        # Sub-event B: Shutter blade pass (+14 ms later)
        b_offset = int(0.014 * sr)
        b_sig = (
            0.28 * np.sin(2.0 * math.pi * 1850.0 * lt_imp) * np.exp(-lt_imp / 0.0032)
            + 0.22 * np.sin(2.0 * math.pi * 5100.0 * lt_imp) * np.exp(-lt_imp / 0.0020)
        ) * jitter

        idxs_a = (base_idx + np.arange(impulse_len)) % n
        idxs_b = (base_idx + b_offset + np.arange(impulse_len)) % n
        claw_L[idxs_a] += a_sig + a_noise
        claw_R[idxs_a] += a_sig * 0.94 + np.roll(a_noise, 2) * 0.96
        claw_L[idxs_b] += b_sig * 0.90
        claw_R[idxs_b] += b_sig * 1.04

    # Shape through warm vintage aluminum projector chassis (circular FFT filtering!)
    mech_L = biquad_filter(claw_L, sr, "bandpass", 1550.0, 0.85, circular=True) + biquad_filter(claw_L, sr, "lowpass", 650.0, 0.707, circular=True) * 0.55
    mech_R = biquad_filter(claw_R, sr, "bandpass", 1620.0, 0.85, circular=True) + biquad_filter(claw_R, sr, "lowpass", 650.0, 0.707, circular=True) * 0.55

    # Warm AC drive motor & lamp cooling blower (exact integer cycles over 2.000 s!)
    # 120 Hz (240 cyc), 240 Hz (480 cyc), 360 Hz (720 cyc) + 2 Hz reel sway
    sway = 1.0 + 0.08 * np.sin(2.0 * math.pi * 2.0 * t)
    motor = (
        0.16 * np.sin(2.0 * math.pi * 120.0 * t)
        + 0.08 * np.sin(2.0 * math.pi * 240.0 * t + 0.4)
        + 0.035 * np.sin(2.0 * math.pi * 360.0 * t + 0.9)
    ) * sway

    # Continuous celluloid gate-friction air whisper (circularly filtered pink noise, 24 Hz pulse)
    gate_pulse = 0.65 + 0.35 * np.sin(2.0 * math.pi * 24.0 * t)
    whisp_L = biquad_filter(pink_noise(n, rng), sr, "bandpass", 2850.0, 1.3, circular=True) * gate_pulse * 0.20
    whisp_R = biquad_filter(pink_noise(n, rng), sr, "bandpass", 3020.0, 1.3, circular=True) * gate_pulse * 0.20
    fan_L = biquad_filter(brown_noise(n, rng), sr, "bandpass", 420.0, 1.1, circular=True) * 0.14
    fan_R = biquad_filter(brown_noise(n, rng), sr, "bandpass", 445.0, 1.1, circular=True) * 0.14

    stereo = np.vstack([
        mech_L * 0.92 + motor + whisp_L + fan_L,
        mech_R * 0.92 + motor * 0.98 + whisp_R + fan_R,
    ])
    stereo = add_room_reflections(stereo, sr, wet=0.14, rt60=0.22, lpf_hz=5200.0, rng=rng, circular=True)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0, fade_ms=0.0, circular=True)


def synth_glass_cabochon_clink(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Bright translucent borosilicate glass pebble clink + delicate settle micro-bounces."""
    dur = 0.64
    n = int(sr * dur)
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    def glass_hit(t0: float, f0: float, amp: float, pan_val: float, decay_mult: float) -> None:
        idx = int(t0 * sr)
        if idx >= n:
            return
        lt = np.arange(n - idx) / sr
        # Solid refractive glass pebble modal overtones (clean, crisp, jewel-like)
        modes = [
            (1.000, 0.135, 0.85),
            (1.542, 0.105, 0.65),
            (2.238, 0.075, 0.52),
            (3.084, 0.048, 0.36),
            (4.115, 0.028, 0.22),
        ]
        hit_L = np.zeros(n - idx, dtype=np.float64)
        hit_R = np.zeros(n - idx, dtype=np.float64)
        for ratio, tau, m_amp in modes:
            f = f0 * ratio
            if f >= sr * 0.45:
                continue
            ph = rng.uniform(0.0, 2.0 * math.pi)
            env = (1.0 - np.exp(-lt / 0.0008)) * np.exp(-lt / (tau * decay_mult))
            hit_L += m_amp * np.sin(2.0 * math.pi * f * lt + ph) * env
            hit_R += m_amp * np.sin(2.0 * math.pi * (f * 1.0014) * lt + ph + 0.35) * env

        # Crisp silica-on-silica contact click (1.6 ms)
        click = biquad_filter(rng.standard_normal(n - idx) * np.exp(-lt / 0.0016), sr, "highpass", 3200.0, 0.85) * 0.55
        hit_L = (hit_L + click) * amp
        hit_R = (hit_R + click * 0.94) * amp

        p = (pan_val + 1.0) * 0.5
        L[idx:] += hit_L * math.cos(p * math.pi * 0.5) + hit_R * 0.18
        R[idx:] += hit_R * math.sin(p * math.pi * 0.5) + hit_L * 0.18

    # Natural 3-contact pebble kiss & settle
    glass_hit(0.015, f0=2860.0, amp=1.00, pan_val=-0.16, decay_mult=1.05)
    glass_hit(0.098, f0=3340.0, amp=0.52, pan_val=0.22, decay_mult=0.80)
    glass_hit(0.188, f0=3720.0, amp=0.24, pan_val=0.06, decay_mult=0.55)

    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.20, rt60=0.36, lpf_hz=8500.0, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_tanpura_harmonic_swell(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Warm resonant D-drone tanpura bloom with evolving jawari-bridge harmonic formants."""
    dur = 4.50
    n = int(sr * dur)
    t = np.arange(n) / sr
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    # Classic 4-string Indian tanpura cycle tuned to D (Pa=A2, Sa=D3, Sa=D3+, Kharaj=D2)
    strings = [
        (0.04, 110.00, -0.22, 0.78, 3.2),   # Pa (A2)
        (0.76, 146.83, 0.18, 0.95, 3.0),    # Sa high 1 (D3)
        (1.46, 147.22, -0.12, 0.92, 2.9),   # Sa high 2 (D3 + 0.39 Hz organic beating!)
        (2.18, 73.42, 0.08, 1.00, 3.5),     # Kharaj Sa low (D2)
    ]

    for t0, f0, pan_val, gain, tau_base in strings:
        idx = int(t0 * sr)
        if idx >= n:
            continue
        lt = np.arange(n - idx) / sr
        str_L = np.zeros(n - idx, dtype=np.float64)
        str_R = np.zeros(n - idx, dtype=np.float64)

        # Jawari bridge spectral formant sweep (signature tanpura vowel-like bloom!)
        # Center formant glides slowly upward then softly back down over 2.6 s
        formant_hz = 480.0 + 1750.0 * (1.0 - np.exp(-lt / 0.55)) * np.exp(-lt / 2.2)

        for h in range(1, 19):
            f_h = f0 * h
            if f_h >= sr * 0.42:
                break
            # Slightly inharmonic warm steel/brass string stretch
            f_stretched = f_h * (1.0 + 0.00018 * (h * h))
            # Jawari harmonic envelope: upper partials bloom AFTER the pluck, not instantaneously!
            attack_h = 0.015 + 0.045 * (h ** 0.72)
            decay_h = tau_base / (1.0 + 0.14 * h)
            base_amp = (1.0 / (h ** 0.78))

            # Gaussian jawari formant boost around formant_hz
            formant_boost = 0.32 + 1.45 * np.exp(-((f_stretched - formant_hz) / (260.0 + 0.28 * formant_hz)) ** 2)
            env_h = (1.0 - np.exp(-lt / attack_h)) * np.exp(-lt / decay_h) * formant_boost

            ph = rng.uniform(0.0, 2.0 * math.pi)
            detune = 0.18 * (1.0 + 0.12 * h)
            str_L += base_amp * env_h * np.sin(2.0 * math.pi * (f_stretched - detune * 0.5) * lt + ph)
            str_R += base_amp * env_h * np.sin(2.0 * math.pi * (f_stretched + detune * 0.5) * lt + ph + 0.25)

        # Soft fingertip pluck transient on bronze/steel wire
        pluck = biquad_filter(rng.standard_normal(n - idx) * np.exp(-lt / 0.009), sr, "bandpass", f0 * 6.5, 2.2) * 0.12
        str_L += pluck
        str_R += pluck * 0.94

        p = (pan_val + 1.0) * 0.5
        L[idx:] += (str_L * math.cos(p * math.pi * 0.5) + str_R * 0.24) * gain
        R[idx:] += (str_R * math.sin(p * math.pi * 0.5) + str_L * 0.24) * gain

    # Hollow pumpkin-gourd (tumba) body warmth + smooth overall bloom/fade envelope
    L = biquad_filter(L, sr, "peaking", 147.0, 1.4, gain_db=3.5)
    R = biquad_filter(R, sr, "peaking", 147.0, 1.4, gain_db=3.5)
    L = biquad_filter(L, sr, "lowpass", 4600.0, 0.707)
    R = biquad_filter(R, sr, "lowpass", 4600.0, 0.707)

    # Graceful bloom in (0.35s) & natural tail fade out (last 0.75s) for musical drop-in
    macro = np.ones(n, dtype=np.float64)
    in_n = int(0.35 * sr)
    out_n = int(0.75 * sr)
    macro[:in_n] = np.sin(np.linspace(0.0, math.pi * 0.5, in_n)) ** 1.2
    macro[-out_n:] = np.cos(np.linspace(0.0, math.pi * 0.5, out_n)) ** 1.4
    L *= macro
    R *= macro

    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.30, rt60=0.95, lpf_hz=4400.0, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0, fade_ms=8.0)


GENERATORS: Dict[str, Callable[[int, np.random.Generator], np.ndarray]] = {
    # Ep #04 — Alan Watts
    "shoji_door_slide": synth_shoji_door_slide,
    "water_caustic_drip": synth_water_caustic_drip,
    "sumi_brush_stroke": synth_sumi_brush_stroke,
    "hanko_seal_thump": synth_hanko_seal_thump,
    # Ep #05 — Joseph Campbell
    "theater_curtain_whoosh": synth_theater_curtain_whoosh,
    "spotlight_relay_clunk": synth_spotlight_relay_clunk,
    "fly_rig_rope_creak": synth_fly_rig_rope_creak,
    # Ep #06 — Ram Dass
    "dymo_label_click": synth_dymo_label_click,
    "film_16mm_sprocket_loop": synth_film_16mm_sprocket_loop,
    "glass_cabochon_clink": synth_glass_cabochon_clink,
    "tanpura_harmonic_swell": synth_tanpura_harmonic_swell,
}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Synthesize 11 physical-DSP procedural SFX WAVs for clip-forge Episodes #04-#06."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        required=True,
        help="Destination directory for generated 48 kHz stereo WAV files (keep outside git repo!).",
    )
    parser.add_argument(
        "--sample-rate",
        type=int,
        default=SR_DEFAULT,
        help=f"Output sample rate in Hz (default: {SR_DEFAULT}).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=108,
        help="Deterministic base RNG seed (default: 108).",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        choices=sorted(GENERATORS.keys()),
        help="Optional subset of SFX names to generate.",
    )
    args = parser.parse_args()

    selected = args.only if args.only else list(GENERATORS.keys())
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for idx, name in enumerate(selected):
        rng = np.random.default_rng(args.seed + idx * 1009)
        stereo = GENERATORS[name](args.sample_rate, rng)
        out_path = args.out_dir / f"{name}.wav"
        write_wav_stereo_16(out_path, stereo, args.sample_rate)
        dur = stereo.shape[1] / args.sample_rate
        peak_db = 20.0 * math.log10(float(np.max(np.abs(stereo))) + 1e-12)
        rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(stereo ** 2))) + 1e-12)
        print(f"  [OK] {out_path.name:30s} | {dur:5.2f}s | peak {peak_db:5.1f} dBFS | rms {rms_db:6.1f} dBFS")


if __name__ == "__main__":
    main()
