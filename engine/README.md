# clip-forge Video Compositing & Diegetic Motion-Graphics Engine

Fast, CPU-optimized, data-driven **9:16 (`1080×1920`, 30/60 fps) 4-layer video production engine** built with Python (`Pillow` + `NumPy` + `PyAV`) and `FFmpeg`.

Designed so Episodes `#01 (Alan Moore)`, `#02 (Carl Jung)`, and `#03 (Manly P. Hall)` can render animated multi-layer rough-cuts immediately from hero stills + archival `.mp4` clips + Whisper `words.json`, and later **hot-swap Nano Banana 3 (NB3) transparent cutout / puppet PNG sequences with zero code rewrites** (pure JSON config swaps).

---

## Architecture

| Module | Role |
|---|---|
| `engine/compose.py` | 4-layer data-driven compositor, 2.5D parallax camera rig (zoom, pan, rotate, perspective tilt, handheld breath, impact micro-shake), stop-motion puppet cadence (`6–12 fps` inside `30/60 fps` camera moves), multi-worker chunked rendering, and direct raw-frame FFmpeg `libx264` pipe. |
| `engine/apertures.py` | **Layer 1:** Fast sequential PyAV (`av`) archival `.mp4` decoder with speed-ramps, zero-distortion cover-crop + punch-in zoom, LUT color grading (`bw_archival`, `kodachrome`, `sepia_cabinet`, `comic_print`), cached film grain, and pre-baked physical aperture masks (`torn_polygon`, `brass_loupe` with radial convex lens distortion + machined brass rim, `beveled_glass`, `rect`, `custom_mask_png`). |
| `engine/diegetic_fx.py` | **Layer 4:** Whisper / Gemini `words.json`-synced procedural diegetic writing & motion graphics: `comic_ink_cmyk` (`#01 Alan Moore`), `grease_pencil_slide` (`#02 Carl Jung`), and `calligraphy_sephirot` (`#03 Manly P. Hall`). |
| `engine/easing.py` | Easing curves (`ease_in_out_cubic`, `ease_out_expo`, `ease_out_back`, `spring_overshoot`, `snap_punch`, etc.), keyframe track evaluation, speed-ramp integration, handheld drift, and damped impact shakes. |
| `engine/mix_audio.py` | Broadcast audio mixer: vocal EQ/compression (`highpass`, presence EQ, `acompressor`), automatic music bed **sidechain ducking** (`sidechaincompress`), millisecond-accurate timed SFX mixing (`adelay` + `amix=normalize=0`), and 2-pass EBU R128 **`-14 LUFS`** loudness normalization (`loudnorm`). |

---

## Quick Start

### 1. Mix Broadcast Audio (`-14 LUFS` + Sidechain Ducking)
```bash
python3 -m engine.mix_audio \
  --voice /path/to/speaker.wav \
  --music /path/to/archive_bed.mp3 \
  --sfx /path/to/sfx_cues.json \
  --out /tmp/episode_mix.wav \
  --music-gain -14 \
  --target-lufs -14
```
`sfx_cues.json` format:
```json
[
  {"path": "/path/to/paper_rip.wav", "time_sec": 0.35, "gain_db": -6.0},
  {"path": "/path/to/slide_slam.wav", "time_sec": 4.20, "gain_db": -4.0}
]
```

### 2. Render Video (`1080×1920` Master or Fast `--draft` Preview)
> **Git hygiene:** Always write `.mp4` and `.wav` outputs outside the git repo (e.g., to `/tmp/` or your scratch/Drive folder).

```bash
# Full 1080x1920 30fps master (auto 2 workers on 2-vCPU VM)
python3 -m engine.compose episode.json --out /tmp/ep01_master.mp4 --audio /tmp/episode_mix.wav

# Fast 540x960 24fps draft preview for timing & look-dev checks
python3 -m engine.compose episode.json --out /tmp/ep01_draft.mp4 --draft

# Extract verification PNG frames during render
python3 -m engine.compose episode.json --out /tmp/ep01.mp4 --extract-frames 0.8,1.9,5.0
```

---

## Episode JSON Schema & Hot-Swap Workflow

```json
{
  "output": {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration": 60.0,
    "crf": 18,
    "preset": "veryfast",
    "audio_path": "/tmp/episode_mix.wav"
  },
  "camera": {
    "zoom": [{"t": 0.0, "v": 1.0}, {"t": 1.5, "v": 1.14, "ease": "snap_punch"}],
    "pan_x": 0.0,
    "pan_y": 0.0,
    "rotate_deg": 0.0,
    "tilt_x": 0.0,
    "tilt_y": 0.0,
    "handheld_amp_px": 4.0,
    "impact_shakes": [{"t": 1.45, "intensity": 16.0, "decay": 9.5}]
  },
  "layers": [
    {"type": "plate", "path": "/path/to/hero_plate.jpg", "fit": "cover", "depth": 1.0},
    {
      "type": "aperture_video",
      "source": "/path/to/clip_raw.mp4",
      "shape": "torn_polygon",
      "points": [[0.35, 0.16], [0.59, 0.14], [0.61, 0.32], [0.38, 0.34]],
      "grade": "kodachrome",
      "grain": 0.30,
      "punch_in": [{"t": 0.0, "v": 1.05}, {"t": 1.6, "v": 1.30, "ease": "snap_punch"}],
      "speed_ramp": [{"t": 0.0, "v": 1.0}, {"t": 1.45, "v": 2.0}],
      "depth": 1.0
    },
    {
      "type": "puppet_sequence",
      "glob": "/path/to/nb3_puppet_*.png",
      "cadence_fps": 8.0,
      "mode": "pingpong",
      "x": 0.84, "y": 0.14, "scale": 0.85, "depth": 1.35
    },
    {
      "type": "diegetic_fx",
      "module": "comic_ink_cmyk",
      "words_json": "/path/to/words.json",
      "registration_marks": true,
      "cmyk_pulses": [{"t": 1.45, "shift_px": 16.0, "decay": 7.0}]
    }
  ],
  "post_fx": {
    "film_grain": 0.14,
    "vignette": 0.22,
    "flash_frames": [{"t": 1.45, "dur": 0.10, "color": [255, 250, 236], "alpha": 0.55}]
  }
}
```

### Hot-Swapping NB3 Cutouts & Puppets (Zero Code Rewrites)
1. **Rough-cut stage:** Put the single hero frame (`leg2_01_alan_moore.jpg`) as `layers[0]` (`type: "plate"`) and overlay `aperture_video` + `diegetic_fx`.
2. **Final NB3 master stage:** Split into discrete `depth` layers in the same JSON:
   - Background plate (`depth: 0.75`)
   - Live `aperture_video` (`depth: 1.0`)
   - Midground NB3 transparent cutout frame (`type: "cutout"`, `depth: 1.0`)
   - Foreground NB3 puppet sequences (`type: "puppet_sequence"`, `cadence_fps: 8.0`, `depth: 1.25–1.45`)
   - Diegetic FX (`type: "diegetic_fx"`)

### Supported Diegetic Modules (`type: "diegetic_fx"`)
- **`comic_ink_cmyk` (`#01 Alan Moore`)**: Hand-inked brush stroke progressive reveal, Ben-Day halftone starburst pops, non-photo blue editorial pencil underlines, corner print registration crosshairs + CMYK swatch bar, and beat-synced CMYK registration micro-slip.
- **`grease_pencil_slide` (`#02 Carl Jung`)**: Fibrous red Chinagraph wax grease-pencil writing & crop brackets on backlit glass, spring-damped Kodak 35mm slide-mount mechanical slams, and sliding ruby/cobalt optical glass filters with multiplicative glass tint & optical flare.
- **`calligraphy_sephirot` (`#03 Manly P. Hall`)**: Dip-pen italic calligraphy ink-mask reveal, engraved riveted satin-brass nameplate stamps, 10-node backlit stained-glass Sephirot jewel glow (calibrated to `leg2_03_manly_hall.jpg`), and diagonal brass cabinet specular glint sweep.

### Supported Physical Apertures (`type: "aperture_video"`)
- `torn_polygon` — ragged organic Bristol-board paper tear edge + drop shadow.
- `brass_loupe` — circular aperture with precomputed radial convex lens magnification LUT, glass specular crescent, and machined knurled brass bezel.
- `beveled_glass` — chamfered glass portrait window with crisp bevel reflections and studio glass sheen.
- `rect` / `polygon` / `custom_mask_png` — arbitrary normalized polygon or external PNG alpha mask.

---

## Verified VM Performance Benchmarks (2 vCPU Xeon @ 2.30 GHz, CPU-Only)

Measured on a full 4-layer `1080×1920` 30fps composite (`leg2_01_alan_moore.jpg` + torn-polygon archival `.mp4` with Kodachrome grade & speed-ramp + 8fps puppet sequence + comic brush-ink + starburst + non-photo blue underline + CMYK slip + 2.5D camera tilt/shake + vignette + FFmpeg grain + `-14 LUFS` AAC mux):

| Mode | Resolution / FPS | 3s Render Wall Time | Effective Throughput | Projected 60s Clip |
|---|---|---|---|---|
| **Master (default `--workers 1`)** | `1080×1920` @ 30fps | `13.6s` | `6.61 fps` (core 0 Python + core 1 FFmpeg x264) | **~4.5 min** (or **~3.6 min** @ 24fps) |
| **Master (`--workers 2`)** | `1080×1920` @ 30fps | `15.6s` (incl. ~3.5s spawn) | `5.76 fps` total (`~7.4 fps` steady-state) | **~4.1 min** steady-state |
| **Draft (`--draft`)** | `540×960` @ 24fps | `3.7s` | `19.36 fps` | **~1.2 min** |
