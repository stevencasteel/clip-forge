"""Easing curves, keyframe track evaluation, speed-ramps, and micro-shake math."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple, Union

Number = Union[int, float]


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def ease(name: str, t: float) -> float:
    """Evaluate a normalized easing curve for t in [0, 1]."""
    t = clamp(float(t), 0.0, 1.0)
    if name == "linear":
        return t
    if name == "step":
        return 0.0 if t < 1.0 else 1.0
    if name == "ease_in_quad":
        return t * t
    if name == "ease_out_quad":
        return 1.0 - (1.0 - t) ** 2
    if name == "ease_in_out_quad":
        return 2.0 * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 2) / 2.0
    if name == "ease_in_cubic":
        return t * t * t
    if name == "ease_out_cubic":
        return 1.0 - (1.0 - t) ** 3
    if name == "ease_in_out_cubic":
        return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0
    if name == "ease_out_expo":
        return 1.0 if t >= 1.0 else 1.0 - math.pow(2.0, -10.0 * t)
    if name == "ease_in_expo":
        return 0.0 if t <= 0.0 else math.pow(2.0, 10.0 * t - 10.0)
    if name == "ease_in_out_expo":
        if t <= 0.0:
            return 0.0
        if t >= 1.0:
            return 1.0
        if t < 0.5:
            return math.pow(2.0, 20.0 * t - 10.0) / 2.0
        return (2.0 - math.pow(2.0, -20.0 * t + 10.0)) / 2.0
    if name == "ease_out_back":
        c1 = 1.70158
        c3 = c1 + 1.0
        return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)
    if name == "spring_overshoot":
        # Snappy mechanical slide/slam with damped overshoot
        if t <= 0.0:
            return 0.0
        if t >= 1.0:
            return 1.0
        return 1.0 - math.exp(-7.5 * t) * math.cos(14.5 * t)
    if name == "snap_punch":
        # Aggressive speed-ramp S-curve (bolt cinebot snap)
        return 0.5 * (1.0 + math.tanh(5.0 * (t - 0.5)) / math.tanh(2.5))
    return t


def eval_track(track: Any, t: float, default: float = 0.0) -> float:
    """Evaluate a scalar constant or keyframe list at time `t` (seconds).

    Keyframe format:
        [{"t": 0.0, "v": 1.0}, {"t": 1.2, "v": 1.12, "ease": "ease_out_expo"}]
    Or shorthand 2-tuples / lists:
        [[0.0, 1.0], [1.2, 1.12]]
    """
    if track is None:
        return default
    if isinstance(track, (int, float)):
        return float(track)
    if not isinstance(track, list) or len(track) == 0:
        return default

    # Normalize entries to (time, value, easing)
    kfs: List[Tuple[float, float, str]] = []
    for item in track:
        if isinstance(item, dict):
            kfs.append((float(item["t"]), float(item["v"]), str(item.get("ease", "ease_in_out_cubic"))))
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            e = str(item[2]) if len(item) >= 3 else "ease_in_out_cubic"
            kfs.append((float(item[0]), float(item[1]), e))

    if not kfs:
        return default
    kfs.sort(key=lambda x: x[0])

    if t <= kfs[0][0]:
        return kfs[0][1]
    if t >= kfs[-1][0]:
        return kfs[-1][1]

    for i in range(len(kfs) - 1):
        t0, v0, _ = kfs[i]
        t1, v1, e1 = kfs[i + 1]
        if t0 <= t <= t1:
            span = t1 - t0
            if span <= 1e-9:
                return v1
            u = ease(e1, (t - t0) / span)
            return v0 + (v1 - v0) * u
    return kfs[-1][1]


def integrate_speed_ramp(
    speed_track: Any,
    t: float,
    start_offset: float = 0.0,
    steps: int = 32,
) -> float:
    """Integrate a speed multiplier track over [0, t] to compute source media time."""
    if speed_track is None or isinstance(speed_track, (int, float)):
        rate = 1.0 if speed_track is None else float(speed_track)
        return max(0.0, start_offset + t * rate)
    if t <= 0.0:
        return max(0.0, start_offset)
    n = max(8, min(steps, int(t * 20) + 8))
    dt = t / n
    acc = 0.0
    for i in range(n):
        tm = (i + 0.5) * dt
        acc += max(0.0, eval_track(speed_track, tm, 1.0)) * dt
    return max(0.0, start_offset + acc)


def handheld_drift(
    t: float,
    amp_px: float = 0.0,
    seed: float = 1.0,
    rot_deg: float = 0.0,
) -> Tuple[float, float, float]:
    """Smooth organic low-frequency camera breath + handheld micro-drift (dx, dy, deg)."""
    if amp_px <= 1e-6 and rot_deg <= 1e-6:
        return 0.0, 0.0, 0.0
    dx = amp_px * (
        0.55 * math.sin(1.37 * t + seed * 1.1)
        + 0.30 * math.sin(3.11 * t + seed * 2.7)
        + 0.15 * math.cos(5.83 * t + seed * 4.3)
    )
    dy = amp_px * (
        0.55 * math.cos(1.13 * t + seed * 1.9)
        + 0.30 * math.sin(2.77 * t + seed * 3.1)
        + 0.15 * math.sin(6.41 * t + seed * 0.7)
    )
    drot = rot_deg * (
        0.65 * math.sin(0.91 * t + seed * 2.1)
        + 0.35 * math.cos(2.33 * t + seed * 5.2)
    ) if rot_deg > 1e-6 else 0.0
    return dx, dy, drot


def impact_shake(
    t: float,
    impacts: List[Dict[str, Any]],
) -> Tuple[float, float, float]:
    """Compute high-frequency damped trauma micro-shake from a list of impact events.

    Each impact: {"t": 1.2, "intensity": 14.0, "decay": 9.0, "rot_deg": 0.9}
    """
    if not impacts:
        return 0.0, 0.0, 0.0
    dx = dy = drot = 0.0
    for idx, imp in enumerate(impacts):
        t0 = float(imp.get("t", imp.get("time", 0.0)))
        dt = t - t0
        if dt < 0.0 or dt > 1.2:
            continue
        intensity = float(imp.get("intensity", 12.0))
        decay = float(imp.get("decay", 10.0))
        rot_amp = float(imp.get("rot_deg", intensity * 0.06))
        env = math.exp(-decay * dt)
        phase = idx * 2.17 + 0.5
        dx += env * intensity * math.sin(54.0 * dt + phase)
        dy += env * intensity * math.cos(63.0 * dt + phase * 1.7)
        drot += env * rot_amp * math.sin(47.0 * dt + phase * 2.3)
    return dx, dy, drot
