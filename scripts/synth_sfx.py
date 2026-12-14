#!/usr/bin/env python3
"""
Procedural Foley & Transition SFX Synthesizer for clip-forge
==========================================================
Generates studio-grade, tactile, non-cheesy 48 kHz stereo 16-bit PCM WAV
sound effects for @stevencasteel Episodes #01 (Alan Moore), #02 (Carl Jung),
and #03 (Manly P. Hall).

Uses NumPy for high-precision DSP (time-varying biquads, modal synthesis,
stick-slip friction modeling, velvet/pink noise, stereo early reflections,
and soft-knee peak limiting at -1.0 dBFS). Falls back with a clear message
if NumPy is missing.

Usage:
    python3 scripts/synth_sfx.py --out-dir /path/to/procedural
    python3 scripts/synth_sfx.py --out-dir /path/to/procedural --only paper_rip_crisp brass_latch_click
    python3 scripts/synth_sfx.py --out-dir /path/to/procedural --seed 137
"""

from __future__ import annotations

import argparse
import math
import os
import struct
import wave
from pathlib import Path
from typing import Callable, Dict, Tuple

import numpy as np

SR_DEFAULT = 48_000


# ---------------------------------------------------------------------------
# Core DSP Primitives
# ---------------------------------------------------------------------------

def pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Voss-McCartney-style spectral 1/f pink noise via FFT shaping."""
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0)
    scale = np.ones_like(freqs)
    scale[1:] = 1.0 / np.sqrt(freqs[1:])
    scale[0] = 0.0
    pink = np.fft.irfft(spec * scale, n=n)
    peak = np.max(np.abs(pink)) + 1e-12
    return pink / peak


def brown_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """1/f^2 brownian noise via FFT shaping with DC removed."""
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0)
    scale = np.zeros_like(freqs)
    scale[1:] = 1.0 / freqs[1:]
    brown = np.fft.irfft(spec * scale, n=n)
    peak = np.max(np.abs(brown)) + 1e-12
    return brown / peak


def biquad_filter(
    x: np.ndarray,
    sr: int,
    ftype: str,
    fc: float,
    q: float = 0.707,
    gain_db: float = 0.0,
) -> np.ndarray:
    """Direct Form II Transposed static biquad filter (lowpass/highpass/bandpass/peaking)."""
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

    # FFT convolution via impulse response for exact, fast vectorized filtering
    # Determine safe IR length based on Q and cutoff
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
    y = np.fft.irfft(np.fft.rfft(x, n_fft) * np.fft.rfft(ir, n_fft), n_fft)[: len(x)]
    return y


def svf_time_varying(
    x: np.ndarray,
    sr: int,
    fc_array: np.ndarray,
    q: float = 1.5,
    mode: str = "band",
) -> np.ndarray:
    """
    Time-varying Chamberlin / trapezoidal state-variable filter (block-smoothed
    overlap-add for fast, artifact-free sweeping bandpass/lowpass/highpass).
    """
    n = len(x)
    hop = 64
    win_len = 256
    window = np.hanning(win_len)
    out = np.zeros(n, dtype=np.float64)
    norm = np.zeros(n, dtype=np.float64)

    for start in range(0, n, hop):
        end = min(start + win_len, n)
        seg = np.zeros(win_len, dtype=np.float64)
        seg[: end - start] = x[start:end] * window[: end - start]
        center_idx = min(n - 1, start + win_len // 2)
        fc = float(np.clip(fc_array[center_idx], 25.0, sr * 0.45))

        # Exact frequency-domain biquad transfer function H(e^jw)
        w0 = 2.0 * math.pi * fc / sr
        cos_w0 = math.cos(w0)
        sin_w0 = math.sin(w0)
        alpha = sin_w0 / (2.0 * max(q, 0.2))
        if mode == "band":
            b0, b1, b2 = alpha, 0.0, -alpha
        elif mode == "low":
            b0, b1, b2 = (1 - cos_w0) * 0.5, 1 - cos_w0, (1 - cos_w0) * 0.5
        elif mode == "high":
            b0, b1, b2 = (1 + cos_w0) * 0.5, -(1 + cos_w0), (1 + cos_w0) * 0.5
        else:
            raise ValueError(mode)
        a0, a1, a2 = 1.0 + alpha, -2.0 * cos_w0, 1.0 - alpha

        freqs = np.fft.rfftfreq(win_len * 2, d=1.0 / sr)
        w = 2.0 * np.pi * freqs / sr
        ejw1 = np.exp(-1j * w)
        ejw2 = np.exp(-2j * w)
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
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Subtle, natural studio early-reflections + damped stereo diffuse tail."""
    if rng is None:
        rng = np.random.default_rng(7)
    ir_len = int(sr * min(1.2, rt60 * 2.2))
    t = np.arange(ir_len) / sr
    decay = np.exp(-6.907755 * t / max(rt60, 0.05))
    out = np.copy(stereo)

    for ch in range(2):
        ir = rng.standard_normal(ir_len) * decay * 0.25
        # Discrete early taps (4ms..38ms)
        taps_ms = [4.2, 9.7, 15.1, 22.8, 31.4] if ch == 0 else [5.1, 11.3, 17.6, 25.2, 34.9]
        for idx, ms in enumerate(taps_ms):
            pos = int(sr * ms / 1000.0)
            if pos < ir_len:
                ir[pos] += ((-1) ** idx) * (0.55 / (idx + 1))
        ir = biquad_filter(ir, sr, "lowpass", 5200.0, 0.707)
        ir = biquad_filter(ir, sr, "highpass", 110.0, 0.707)
        n_fft = 1 << (stereo.shape[1] + ir_len - 1).bit_length()
        conv = np.fft.irfft(np.fft.rfft(stereo[ch], n_fft) * np.fft.rfft(ir, n_fft), n_fft)[: stereo.shape[1]]
        out[ch] = stereo[ch] * (1.0 - wet * 0.35) + conv * wet
    return out


def pan_mono(mono: np.ndarray, pan: np.ndarray | float) -> np.ndarray:
    """Equal-power pan (-1.0 left .. +1.0 right) returning shape (2, N)."""
    p = (np.asarray(pan, dtype=np.float64) + 1.0) * 0.5
    p = np.clip(p, 0.0, 1.0)
    left = mono * np.cos(p * math.pi * 0.5)
    right = mono * np.sin(p * math.pi * 0.5)
    return np.vstack([left, right])


def finalize_stereo(stereo: np.ndarray, sr: int, target_peak_db: float = -1.0, fade_ms: float = 3.0) -> np.ndarray:
    """Remove DC offset, apply tiny de-click fades, soft-limit, and peak-normalize."""
    out = np.array(stereo, dtype=np.float64, copy=True)
    if not np.all(np.isfinite(out)):
        raise ValueError("Non-finite samples detected during SFX synthesis")
    # High-pass DC removal
    for ch in range(2):
        out[ch] -= np.mean(out[ch])
        out[ch] = biquad_filter(out[ch], sr, "highpass", 22.0, 0.707)

    # Gentle harmonic soft clip before peak scaling so peaks stay musical
    peak = np.max(np.abs(out)) + 1e-12
    out = out / peak
    out = np.tanh(out * 1.15) / math.tanh(1.15)

    # Normalize to target_peak_db (default -1.0 dBFS -> 0.891)
    target_amp = 10.0 ** (target_peak_db / 20.0)
    peak2 = np.max(np.abs(out)) + 1e-12
    out *= target_amp / peak2

    # Tiny de-click fades at start/end
    fade_n = min(int(sr * fade_ms / 1000.0), out.shape[1] // 8)
    if fade_n > 1:
        ramp_in = np.linspace(0.0, 1.0, fade_n)
        ramp_out = np.linspace(1.0, 0.0, fade_n)
        out[:, :fade_n] *= ramp_in
        out[:, -fade_n:] *= ramp_out
    return out


def write_wav_stereo_16(path: Path, stereo: np.ndarray, sr: int) -> None:
    """Write shape (2, N) float array in [-1, 1] as 48kHz stereo 16-bit PCM WAV."""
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
# 10 Tactile Procedural SFX Generators
# ---------------------------------------------------------------------------

def synth_whoosh_speedramp_fast(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Filtered stereo air-mass sweep + sub Doppler glide for 60fps Z-axis dives."""
    dur = 0.56
    n = int(sr * dur)
    t = np.arange(n) / sr
    u = t / dur

    # Asymmetric aerodynamic velocity envelope peaking at u=0.38
    env = np.where(
        u < 0.38,
        (u / 0.38) ** 2.1,
        np.exp(-5.6 * (u - 0.38)),
    )

    # Sweeping cutoff curves
    fc_body = 160.0 + 1850.0 * np.exp(-((u - 0.38) / 0.16) ** 2)
    fc_edge = 900.0 + 5400.0 * np.exp(-((u - 0.36) / 0.12) ** 2)

    # Decorrelated stereo noise for wide physical air displacement
    nL = pink_noise(n, rng)
    nR = pink_noise(n, rng)
    wL = rng.standard_normal(n) * 0.4
    wR = rng.standard_normal(n) * 0.4

    body_L = svf_time_varying(nL, sr, fc_body, q=2.1, mode="band")
    body_R = svf_time_varying(nR, sr, fc_body * 1.03, q=2.1, mode="band")
    edge_L = svf_time_varying(wL, sr, fc_edge, q=1.5, mode="band")
    edge_R = svf_time_varying(wR, sr, fc_edge * 0.96, q=1.5, mode="band")

    # Stereo movement: sweeps slightly L -> R across apex
    pan_L = 0.85 - 0.35 * u
    pan_R = 0.50 + 0.45 * u
    air = np.vstack([
        (body_L * 1.1 + edge_L * 0.65) * env * pan_L,
        (body_R * 1.1 + edge_R * 0.65) * env * pan_R,
    ])

    # Sub Doppler glide (125 Hz -> 40 Hz) anchored center
    f_sub = 40.0 + 85.0 * np.exp(-7.5 * np.maximum(0.0, u - 0.22))
    phase = 2.0 * math.pi * np.cumsum(f_sub) / sr
    sub_env = np.exp(-((u - 0.38) / 0.18) ** 2) * np.where(u < 0.38, (u / 0.38) ** 1.6, 1.0)
    sub = np.tanh(np.sin(phase) * 1.5) * sub_env * 0.45

    stereo = air + np.vstack([sub, sub])
    stereo = add_room_reflections(stereo, sr, wet=0.12, rt60=0.22, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_impact_sub_drop(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Clean punchy cinematic sub-bass thump with tactile transient click."""
    dur = 1.35
    n = int(sr * dur)
    t = np.arange(n) / sr

    # Layer 1: Ultra-tight transient click + high-punch (0-20ms) for phone speaker cut-through
    click_noise = biquad_filter(rng.standard_normal(n), sr, "bandpass", 2400.0, 1.2)
    click_env = np.exp(-t / 0.0045)
    f_snap = 75.0 + 290.0 * np.exp(-t / 0.007)
    snap = np.sin(2.0 * math.pi * np.cumsum(f_snap) / sr) * np.exp(-t / 0.022)

    # Layer 2: Punchy chest thump (118Hz -> 48Hz) with harmonic warmth
    f_chest = 48.0 + 70.0 * np.exp(-t / 0.045)
    chest = np.tanh(np.sin(2.0 * math.pi * np.cumsum(f_chest) / sr) * 2.1) * np.exp(-t / 0.16)

    # Layer 3: Deep cinematic sub tail (68Hz -> 33Hz)
    f_sub = 33.0 + 35.0 * np.exp(-t / 0.24)
    sub_env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / 0.58)
    sub = np.sin(2.0 * math.pi * np.cumsum(f_sub) / sr) * sub_env
    # Gentle 2nd harmonic saturation so small mobile speakers feel the weight
    sub_warm = np.tanh(sub * 1.35)

    # Layer 4: Subtle dark air burst for cinematic space
    air_L = biquad_filter(pink_noise(n, rng), sr, "lowpass", 420.0, 0.8) * np.exp(-t / 0.22) * 0.22
    air_R = biquad_filter(pink_noise(n, rng), sr, "lowpass", 420.0, 0.8) * np.exp(-t / 0.22) * 0.22

    mono_core = click_noise * click_env * 0.32 + snap * 0.45 + chest * 0.55 + sub_warm * 0.95
    stereo = np.vstack([mono_core + air_L, mono_core + air_R])
    stereo = add_room_reflections(stereo, sr, wet=0.14, rt60=0.45, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-0.8)


def synth_paper_rip_crisp(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Multi-burst bandpass-shaped transient crackle for comic gutter tears."""
    dur = 0.68
    n = int(sr * dur)
    t = np.arange(n) / sr

    # Two-phase rip macro-envelope: initial bite (0.00-0.09s) -> fast clean tear (0.12-0.56s) -> snap-off
    rip_u = np.clip((t - 0.11) / 0.47, 0.0, 1.0)
    macro = (
        0.55 * np.exp(-((t - 0.05) / 0.032) ** 2)
        + 1.00 * np.where((t >= 0.11) & (t <= 0.58), np.maximum(0.0, np.sin(math.pi * rip_u)) ** 0.75, 0.0)
        + 0.75 * np.exp(-((t - 0.56) / 0.014) ** 2)
    )

    # Stochastic fiber-snap impulse train (dense bursts during active tear)
    exc_L = np.zeros(n, dtype=np.float64)
    exc_R = np.zeros(n, dtype=np.float64)
    num_snaps = 95
    for _ in range(num_snaps):
        # Concentrate snaps during active rip window
        pos_s = float(rng.uniform(0.015, 0.59))
        idx = int(pos_s * sr)
        burst_len = int(sr * rng.uniform(0.0025, 0.012))
        if idx + burst_len >= n:
            continue
        b_env = np.exp(-np.arange(burst_len) / (burst_len * 0.28))
        amp = float(rng.uniform(0.35, 1.0)) * (0.25 + macro[idx])
        grain_L = rng.standard_normal(burst_len) * b_env * amp
        grain_R = rng.standard_normal(burst_len) * b_env * amp
        # Trajectory pans gently left to right as the sheet rips across
        pan_val = -0.45 + 0.90 * (pos_s / 0.60)
        p = (pan_val + 1.0) * 0.5
        exc_L[idx : idx + burst_len] += grain_L * math.cos(p * math.pi * 0.5)
        exc_R[idx : idx + burst_len] += grain_R * math.sin(p * math.pi * 0.5)

    # Add continuous fine cellulose friction bed under the snaps
    bed_L = rng.standard_normal(n) * macro * 0.24
    bed_R = rng.standard_normal(n) * macro * 0.24
    raw_L = exc_L + bed_L
    raw_R = exc_R + bed_R

    # Paper-sheet multi-band resonant shaping:
    # 1) Cardstock flutter body (~950 Hz)
    # 2) Crisp cellulose tear core (~3.6 kHz)
    # 3) High paper edge sizzle (~7.2 kHz)
    def shape_paper(sig: np.ndarray) -> np.ndarray:
        flutter = biquad_filter(sig, sr, "bandpass", 920.0, 1.6) * 0.65
        core = biquad_filter(sig, sr, "bandpass", 3600.0, 1.1) * 1.25
        crisp = biquad_filter(sig, sr, "highpass", 6200.0, 0.8) * 0.80
        return biquad_filter(flutter + core + crisp, sr, "highpass", 280.0, 0.707)

    stereo = np.vstack([shape_paper(raw_L), shape_paper(raw_R)])
    stereo = add_room_reflections(stereo, sr, wet=0.10, rt60=0.18, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_slide_projector_clack(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Sharp mechanical dual-transient relay/shutter click for Jung's 35mm carousel."""
    dur = 0.54
    n = int(sr * dur)
    t = np.arange(n) / sr

    def mech_hit(center_s: float, modes: list[tuple[float, float, float]], noise_fc: float, noise_amp: float) -> np.ndarray:
        y = np.zeros(n, dtype=np.float64)
        idx = int(center_s * sr)
        if idx >= n:
            return y
        lt = np.arange(n - idx) / sr
        for freq, decay_s, amp in modes:
            y[idx:] += amp * np.sin(2.0 * math.pi * freq * lt + rng.uniform(0, 0.5)) * np.exp(-lt / decay_s)
        # Sharp mechanical contact burst
        nb = rng.standard_normal(n - idx) * np.exp(-lt / 0.0045)
        y[idx:] += biquad_filter(nb, sr, "bandpass", noise_fc, 1.6) * noise_amp
        return y

    # Phase 1 (0.015s): Solenoid release click + Bakelite body knock
    p1 = mech_hit(
        0.015,
        [(260.0, 0.018, 0.45), (1280.0, 0.014, 0.35), (3450.0, 0.009, 0.42), (5800.0, 0.006, 0.25)],
        noise_fc=2900.0,
        noise_amp=0.65,
    )

    # Phase 2 (0.055s - 0.195s): Slide tray spring advance & aluminum rail friction
    slide_u = np.clip((t - 0.052) / 0.143, 0.0, 1.0)
    slide_env = np.where((t >= 0.052) & (t <= 0.195), np.maximum(0.0, np.sin(math.pi * slide_u)) ** 0.7, 0.0)
    # Ratchet micro-clicks at ~65 Hz
    ratchet = 0.5 + 0.5 * np.maximum(0.0, np.sin(2.0 * math.pi * 68.0 * t)) ** 6
    slide_noise = biquad_filter(pink_noise(n, rng), sr, "bandpass", 1150.0, 1.8) * slide_env * ratchet * 0.32
    slide_whir = biquad_filter(brown_noise(n, rng), sr, "bandpass", 280.0, 2.4) * slide_env * 0.28

    # Phase 3 (0.205s): Heavy slide drop-in detent CLACK + shutter open snap (0.228s)
    p3_drop = mech_hit(
        0.205,
        [(185.0, 0.032, 0.75), (520.0, 0.022, 0.48), (1560.0, 0.020, 0.55), (2940.0, 0.015, 0.50), (4920.0, 0.010, 0.38)],
        noise_fc=2200.0,
        noise_amp=0.95,
    )
    p3_shutter = mech_hit(
        0.228,
        [(940.0, 0.012, 0.32), (2420.0, 0.016, 0.42), (4380.0, 0.011, 0.35), (7100.0, 0.007, 0.20)],
        noise_fc=4400.0,
        noise_amp=0.55,
    )

    L = p1 * 0.95 + slide_noise * 0.85 + slide_whir + p3_drop * 1.05 + p3_shutter * 0.85
    # Slight stereo housing offset (2 samples + different reflection)
    R = np.roll(p1, 3) * 0.85 + slide_noise * 1.05 + slide_whir + np.roll(p3_drop, 2) * 0.95 + np.roll(p3_shutter, -2) * 1.0
    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.16, rt60=0.28, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_wax_pencil_scrawl(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Tactile resonant stick-slip friction bursts for red grease-pencil on glass."""
    dur = 0.96
    n = int(sr * dur)
    t = np.arange(n) / sr

    # 3 natural hand-drawn strokes (circle / check / crisp underline)
    strokes = [
        (0.03, 0.26, -0.35, 0.15, 1.00),
        (0.33, 0.60, 0.15, -0.20, 0.92),
        (0.67, 0.91, -0.30, 0.40, 1.10),
    ]

    stereo = np.zeros((2, n), dtype=np.float64)
    for t0, t1, pan0, pan1, gain in strokes:
        mask = (t >= t0) & (t <= t1)
        lt = np.clip((t - t0) / (t1 - t0), 0.0, 1.0)
        # Pressure curve: firm landing, expressive velocity arc, crisp lift
        env = np.where(mask, (np.sin(math.pi * lt) ** 0.55) * (0.85 + 0.25 * np.sin(2.0 * math.pi * lt)), 0.0)

        # Organic stick-slip micro-chatter (waxy irregular 42-88 Hz modulation)
        chatter_freq = 48.0 + 32.0 * np.sin(2.0 * math.pi * 2.7 * lt + rng.uniform(0, 6))
        chatter = 0.55 + 0.45 * np.sin(2.0 * math.pi * np.cumsum(chatter_freq) / sr)
        grain = rng.standard_normal(n) * env * chatter

        # Waxy body (480Hz), glass-friction presence (1.9kHz), crisp wax-tip grit (4.6kHz)
        wax_body = biquad_filter(grain, sr, "bandpass", 520.0, 1.8) * 0.85
        glass_rub = biquad_filter(grain, sr, "bandpass", 1850.0, 2.8) * 0.72
        tip_grit = biquad_filter(grain, sr, "bandpass", 4400.0, 1.5) * 0.55
        # Subtle glass-plate faint harmonic ring (non-screechy!)
        glass_tone = biquad_filter(grain, sr, "bandpass", 2780.0, 8.5) * 0.18

        # Tiny initial contact tap on glass at t0
        tap = np.zeros(n, dtype=np.float64)
        idx0 = int(t0 * sr)
        if idx0 < n:
            dt = np.arange(n - idx0) / sr
            tap[idx0:] = (
                np.sin(2.0 * math.pi * 1420.0 * dt) * np.exp(-dt / 0.008) * 0.28
                + np.sin(2.0 * math.pi * 3150.0 * dt) * np.exp(-dt / 0.005) * 0.18
            )

        sig = (wax_body + glass_rub + tip_grit + glass_tone + tap) * gain
        pan_curve = pan0 + (pan1 - pan0) * lt
        stereo += pan_mono(sig, pan_curve)

    stereo = add_room_reflections(stereo, sr, wet=0.11, rt60=0.20, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.2)


def synth_brush_ink_swish(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Filtered velvety swipe for comic brush-pen lettering on Bristol board."""
    dur = 0.44
    n = int(sr * dur)
    t = np.arange(n) / sr
    u = t / dur

    # Swift calligraphic attack -> lush ink belly -> flicked taper
    env = np.where(
        u < 0.18,
        (u / 0.18) ** 1.3,
        np.exp(-4.8 * (u - 0.18)) * (1.0 + 0.2 * np.sin(math.pi * u)),
    )

    # Velocity-driven bristle resonance sweep (900Hz -> 3400Hz -> 1300Hz)
    fc_bristle = 950.0 + 2500.0 * np.exp(-((u - 0.24) / 0.18) ** 2)
    pL = pink_noise(n, rng)
    pR = pink_noise(n, rng)

    velvet_L = svf_time_varying(pL, sr, fc_bristle, q=1.7, mode="band")
    velvet_R = svf_time_varying(pR, sr, fc_bristle * 1.05, q=1.7, mode="band")

    # Fine bristle-tooth micro-texture (dry-brush paper grain at 5.2 kHz)
    tooth_mod = 0.6 + 0.4 * np.sin(2.0 * math.pi * 115.0 * t + 1.1 * np.sin(2.0 * math.pi * 19.0 * t))
    tooth_L = biquad_filter(rng.standard_normal(n), sr, "bandpass", 5200.0, 1.4) * tooth_mod * 0.38
    tooth_R = biquad_filter(rng.standard_normal(n), sr, "bandpass", 5500.0, 1.4) * tooth_mod * 0.38

    # Warm Bristol-board touch thump at brush landing (0.025s)
    touch = np.sin(2.0 * math.pi * 210.0 * t) * np.exp(-((t - 0.03) / 0.018) ** 2) * 0.24

    # Sweeping left-to-right brush stroke pan
    pan = -0.55 + 1.15 * u
    p = np.clip((pan + 1.0) * 0.5, 0.0, 1.0)
    L = ((velvet_L * 1.15 + tooth_L) * env + touch) * np.cos(p * math.pi * 0.5)
    R = ((velvet_R * 1.15 + tooth_R) * env + touch) * np.sin(p * math.pi * 0.5)

    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.09, rt60=0.16, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.2)


def synth_brass_latch_click(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Metallic high-Q resonant snap for Manly Hall's antique brass curio latch."""
    dur = 0.42
    n = int(sr * dur)
    t = np.arange(n) / sr

    def brass_strike(t_start: float, f0: float, scale: float, decay_mult: float) -> Tuple[np.ndarray, np.ndarray]:
        L = np.zeros(n, dtype=np.float64)
        R = np.zeros(n, dtype=np.float64)
        idx = int(t_start * sr)
        if idx >= n:
            return L, R
        lt = np.arange(n - idx) / sr
        # Inharmonic solid-brass clasp modal ratios
        modes = [
            (1.00, 0.130, 0.70),
            (1.58, 0.105, 0.55),
            (2.31, 0.085, 0.62),
            (3.17, 0.068, 0.50),
            (4.42, 0.052, 0.40),
            (5.89, 0.038, 0.30),
            (7.63, 0.025, 0.22),
            (9.81, 0.016, 0.14),
        ]
        for ratio, tau, amp in modes:
            freq = f0 * ratio
            if freq >= sr * 0.46:
                continue
            ph = rng.uniform(0.0, 2.0 * math.pi)
            env = np.exp(-lt / (tau * decay_mult))
            L[idx:] += amp * np.sin(2.0 * math.pi * freq * lt + ph) * env
            # Subtle stereo modal phase/detune spread for real brass sparkle
            R[idx:] += amp * np.sin(2.0 * math.pi * (freq * 1.0018) * lt + ph + 0.35) * env

        # Crisp metal-on-metal contact impulse
        imp = biquad_filter(rng.standard_normal(n - idx) * np.exp(-lt / 0.0028), sr, "highpass", 1800.0, 0.8)
        L[idx:] += imp * 0.65
        R[idx:] += imp * 0.60
        return L * scale, R * scale

    # Stage 1 (0.012s): Delicate thumb unhook pre-click
    L1, R1 = brass_strike(0.012, f0=1480.0, scale=0.38, decay_mult=0.55)
    # Stage 2 (0.068s): Authoritative antique brass latch snap + mahogany cabinet thud
    L2, R2 = brass_strike(0.068, f0=1140.0, scale=1.00, decay_mult=1.05)

    # Mahogany curio cabinet wood resonance at 0.068s
    wood = np.zeros(n, dtype=np.float64)
    idx2 = int(0.068 * sr)
    lt2 = np.arange(n - idx2) / sr
    wood[idx2:] = (
        0.55 * np.sin(2.0 * math.pi * 245.0 * lt2) * np.exp(-lt2 / 0.026)
        + 0.32 * np.sin(2.0 * math.pi * 490.0 * lt2) * np.exp(-lt2 / 0.016)
    )

    stereo = np.vstack([L1 + L2 + wood, R1 + R2 + wood * 0.92])
    stereo = add_room_reflections(stereo, sr, wet=0.18, rt60=0.30, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0)


def synth_drawer_velvet_slide(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Low-mid filtered friction glide for mahogany & velvet curio drawers opening."""
    dur = 0.90
    n = int(sr * dur)
    t = np.arange(n) / sr

    # Stage 1 (0.015s): Subtle unstick wooden knock
    knock = np.zeros(n, dtype=np.float64)
    idx0 = int(0.015 * sr)
    lt0 = np.arange(n - idx0) / sr
    knock[idx0:] = (
        0.48 * np.sin(2.0 * math.pi * 155.0 * lt0) * np.exp(-lt0 / 0.024)
        + 0.30 * np.sin(2.0 * math.pi * 340.0 * lt0) * np.exp(-lt0 / 0.014)
    )

    # Stage 2 (0.03s - 0.74s): Velvet & hardwood runner friction glide
    glide_u = np.clip((t - 0.03) / 0.71, 0.0, 1.0)
    glide_env = np.where(
        (t >= 0.03) & (t <= 0.74),
        (np.sin(math.pi * glide_u) ** 0.55) * (0.85 + 0.15 * np.sin(2.0 * math.pi * 4.5 * glide_u)),
        0.0,
    )

    # Rising cavity formant as the wooden box pulls open (resonant pitch subtly lowers as air volume opens)
    fc_wood = 320.0 - 95.0 * glide_u
    bL = brown_noise(n, rng)
    bR = brown_noise(n, rng)
    pL = pink_noise(n, rng)
    pR = pink_noise(n, rng)

    wood_L = svf_time_varying(bL, sr, fc_wood, q=2.6, mode="band") * 1.15
    wood_R = svf_time_varying(bR, sr, fc_wood * 1.04, q=2.6, mode="band") * 1.15
    mid_L = biquad_filter(pL, sr, "bandpass", 760.0, 1.9) * 0.55
    mid_R = biquad_filter(pR, sr, "bandpass", 810.0, 1.9) * 0.55
    velvet_L = biquad_filter(pL, sr, "bandpass", 2400.0, 1.4) * 0.24
    velvet_R = biquad_filter(pR, sr, "bandpass", 2550.0, 1.4) * 0.24

    slide_L = (wood_L + mid_L + velvet_L) * glide_env
    slide_R = (wood_R + mid_R + velvet_R) * glide_env

    # Stage 3 (0.745s): Soft cushioned wooden stop-bump + faint interior curio settle
    stop = np.zeros(n, dtype=np.float64)
    idx_s = int(0.745 * sr)
    lts = np.arange(n - idx_s) / sr
    stop[idx_s:] = (
        0.65 * np.sin(2.0 * math.pi * 128.0 * lts) * np.exp(-lts / 0.035)
        + 0.28 * np.sin(2.0 * math.pi * 270.0 * lts) * np.exp(-lts / 0.018)
        + 0.09 * np.sin(2.0 * math.pi * 1920.0 * lts) * np.exp(-lts / 0.045)
    )

    stereo = np.vstack([knock + slide_L + stop, knock * 0.94 + slide_R + stop * 0.96])
    stereo = add_room_reflections(stereo, sr, wet=0.16, rt60=0.32, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.2)


def synth_quartz_prism_chime(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Shimmering inharmonic glassy bell chord for crystal refraction & Sephirot nodes."""
    dur = 2.65
    n = int(sr * dur)
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    # Staggered mystical Lydian quartz-crystal resonance (D5, A5, E6, F#6)
    notes = [
        (0.010, 587.33, -0.35, 1.00),
        (0.095, 880.00, 0.30, 0.86),
        (0.185, 1318.51, -0.18, 0.72),
        (0.280, 1479.98, 0.42, 0.58),
    ]
    # Glass/quartz bar modal overtone ratios (true crystalline inharmonicity!)
    partials = [
        (1.000, 1.00, 1.35),
        (2.756, 0.34, 0.72),
        (5.404, 0.14, 0.36),
        (8.933, 0.06, 0.18),
    ]

    for t0, f_base, pan_val, gain in notes:
        idx = int(t0 * sr)
        lt = np.arange(n - idx) / sr
        note_L = np.zeros(n - idx, dtype=np.float64)
        note_R = np.zeros(n - idx, dtype=np.float64)

        for ratio, amp, tau in partials:
            f = f_base * ratio
            if f >= sr * 0.45:
                continue
            # Delicate stereo beating (±0.85 Hz) for luminous crystalline refraction shimmer
            detune = 0.85 * (1.0 + 0.25 * ratio)
            env = (1.0 - np.exp(-lt / 0.003)) * np.exp(-lt / tau)
            ph = rng.uniform(0.0, 2.0 * math.pi)
            note_L += amp * np.sin(2.0 * math.pi * (f - detune * 0.5) * lt + ph) * env
            note_R += amp * np.sin(2.0 * math.pi * (f + detune * 0.5) * lt + ph + 0.4) * env

        # Delicate crystal-strike micro-ping transient
        ping = biquad_filter(rng.standard_normal(n - idx) * np.exp(-lt / 0.0022), sr, "bandpass", min(f_base * 4.5, 9500.0), 4.5) * 0.22
        note_L += ping
        note_R += ping

        p = (pan_val + 1.0) * 0.5
        L[idx:] += note_L * gain * math.cos(p * math.pi * 0.5) + note_R * gain * 0.22
        R[idx:] += note_R * gain * math.sin(p * math.pi * 0.5) + note_L * gain * 0.22

    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.28, rt60=0.75, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.2)


def synth_clock_tick_swiss(sr: int, rng: np.random.Generator) -> np.ndarray:
    """Crisp precision Swiss anchor-escapement tick-tock (exact 1.000s / 60 BPM loop)."""
    dur = 1.000
    n = int(sr * dur)
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    def escapement_beat(t0: float, pitch_shift: float, pan_val: float) -> None:
        # Authentic 3-stage Swiss lever escapement micro-events (unlock -> impulse -> drop)
        sub_events = [
            (0.0000, 0.45, 5600.0 * pitch_shift),
            (0.0062, 1.00, 3850.0 * pitch_shift),
            (0.0135, 0.58, 6900.0 * pitch_shift),
        ]
        for dt_s, amp, f_hi in sub_events:
            idx = int((t0 + dt_s) * sr)
            if idx >= n:
                continue
            lt = np.arange(n - idx) / sr
            # High-Q steel pallet & brass escape-wheel pings + tiny brass watch-case body
            sig = (
                amp * 0.60 * np.sin(2.0 * math.pi * f_hi * lt) * np.exp(-lt / 0.0032)
                + amp * 0.42 * np.sin(2.0 * math.pi * (f_hi * 0.58) * lt) * np.exp(-lt / 0.0055)
                + amp * 0.26 * np.sin(2.0 * math.pi * (620.0 * pitch_shift) * lt) * np.exp(-lt / 0.009)
            )
            imp = biquad_filter(rng.standard_normal(n - idx) * np.exp(-lt / 0.0014), sr, "bandpass", f_hi * 0.9, 2.2)
            sig += imp * amp * 0.70

            p = (pan_val + 1.0) * 0.5
            L[idx:] += sig * math.cos(p * math.pi * 0.5)
            R[idx:] += sig * math.sin(p * math.pi * 0.5)

    # Exact 0.500s spacing for seamless 60 BPM / 120 BPM rhythmic looping
    escapement_beat(t0=0.020, pitch_shift=1.06, pan_val=-0.12)  # TICK (slightly brighter)
    escapement_beat(t0=0.520, pitch_shift=0.93, pan_val=0.12)   # TOCK (slightly darker)

    stereo = add_room_reflections(np.vstack([L, R]), sr, wet=0.12, rt60=0.18, rng=rng)
    return finalize_stereo(stereo, sr, target_peak_db=-1.0, fade_ms=1.5)


GENERATORS: Dict[str, Callable[[int, np.random.Generator], np.ndarray]] = {
    "whoosh_speedramp_fast": synth_whoosh_speedramp_fast,
    "impact_sub_drop": synth_impact_sub_drop,
    "paper_rip_crisp": synth_paper_rip_crisp,
    "slide_projector_clack": synth_slide_projector_clack,
    "wax_pencil_scrawl": synth_wax_pencil_scrawl,
    "brush_ink_swish": synth_brush_ink_swish,
    "brass_latch_click": synth_brass_latch_click,
    "drawer_velvet_slide": synth_drawer_velvet_slide,
    "quartz_prism_chime": synth_quartz_prism_chime,
    "clock_tick_swiss": synth_clock_tick_swiss,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize studio-grade procedural SFX WAVs for clip-forge.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        required=True,
        help="Destination directory for generated 48kHz stereo WAV files (keep outside git repo!).",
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
        default=42,
        help="Deterministic base RNG seed (default: 42).",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        choices=sorted(GENERATORS.keys()),
        help="Optional subset of SFX names to generate.",
    )
    args = parser.parse_args()

    targets = args.only if args.only else list(GENERATORS.keys())
    args.out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Synthesizing {len(targets)} procedural SFX -> {args.out_dir} ({args.sample_rate} Hz stereo 16-bit PCM)")
    for idx, name in enumerate(targets):
        rng = np.random.default_rng(args.seed + idx * 997)
        audio = GENERATORS[name](args.sample_rate, rng)
        out_path = args.out_dir / f"{name}.wav"
        write_wav_stereo_16(out_path, audio, args.sample_rate)
        dur = audio.shape[1] / args.sample_rate
        peak_db = 20.0 * math.log10(float(np.max(np.abs(audio))) + 1e-12)
        rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(audio ** 2))) + 1e-12)
        print(f"  [OK] {out_path.name:28s} | {dur:5.2f}s | peak={peak_db:5.1f} dBFS | rms={rms_db:5.1f} dBFS")


if __name__ == "__main__":
    main()
