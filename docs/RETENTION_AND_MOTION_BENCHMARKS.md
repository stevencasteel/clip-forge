# Retention, Camera & 2-Second Scene-Change Benchmarks

> **Primary Reference Study:** [`@caesarscales` — *How To Make Viral 2.5D Stickman Animations With Claude*](https://x.com/caesarscales/status/2125199782557991411) (Nov 24, 2026; 33,000-frame empirical breakdown of 20 viral shorts averaging 8M views each / 100M views in 30 days; free reference kit at `https://stickstyle.pages.dev/`).

This document digests the hard numbers and pipeline lessons from the 33,000-frame study and translates them into **mandatory `clip-forge` production rules** fused with **@stevencasteel's** tactile mixed-media aesthetic (NB3 photoreal cutouts/puppets, archival footage, graphic-design-school palettes, diegetic typography, and real 3D Blender/Three.js environments).

---

## 1. The Empirical Benchmarks (33,000-Frame Study)

| Metric | Empirical Benchmark (`@caesarscales` 33k Frames) | `clip-forge` Mandatory Target |
| :--- | :--- | :--- |
| **Frames with active motion** | **96.6%** (only **3.4%** dead frames) | **≥ 96%** active motion; **≤ 4%** stillness (used ONLY for intentional 0.3s dramatic punctuation) |
| **Camera movement coverage** | **83.5%** of all frames | **≥ 83%** of all frames — the camera never sits frozen on a flat stage |
| **Full picture / scene change rate** | Every **~2.1 seconds** | **Radically different scene/environment every 1.8–2.5 seconds** (**24–30 distinct scenes per 60s episode**) |
| **New visual event / beat start** | Every **~1.0 second** | New object, action, noun-visual, cutaway, or graphic reveal every **≤ 1.0 second** |
| **Micro-expression / puppet cadence** | Every **0.3–0.8 seconds** (eyes dart, mouths/hands react) | NB3 puppet states, eye shifts, prop gestures, or kinetic accents every **0.3–0.8 seconds** |
| **Hard cuts (median video)** | **0 hard cuts** (continuous motivated transitions) | Prefer **motivated kinetic transitions** (Z-axis dive, whip pan, match cut, physical peel/wipe, aperture slam) over sterile jump cuts |
| **Narration pace** | **~3.67 words/sec**, virtually zero dead pauses | **Narrated episodes:** 3.4–3.8 wps with dead air trimmed via FFmpeg (`silenceremove`). **Archival talks:** trim dead >0.45s silences cleanly without clipping natural charm, or turn intentional speaker pauses into full-screen visual reveals + sonic risers |
| **SFX density** | **~8 SFX every 10 seconds** (under voice) | **40–50+ frame-locked SFX cues per 60s episode** (~0.7–0.85 SFX/sec): whooshes on every camera move, clicks/thuds/chimes/tears on every reveal, tucked under voice at `-14 LUFS` |

---

## 2. Diagnosis of Episodes `#01–#06` (Why We Are Changing Architecture)

Episodes `#01–#06` nailed tactile materiality, diegetic typography, and audio mastering — **but failed the 2.1-second scene-change law**:
- Each episode built **one master hero stage** (e.g., Watts's shoji room, Campbell's crimson theater proscenium, Ram Dass's sunlit desk) and kept the camera inside that **same static container** for all 60 seconds, swapping props and overlays inside the same room.
- Even with 6–8 narrative beats, the viewer's peripheral vision registered **the same background layout for 60 straight seconds**, killing scroll-stop retention.

**The Permanent Fix (V2 Multi-World Architecture):**
- **The Hero Frame is ONLY Scene 1 (0.0s–2.2s) or a recurring 2-second anchor** — NEVER the sole room of the video!
- Every **1.8–2.5 seconds**, the video **leaves the previous world completely** and lands inside a **radically different environment, camera angle, color polarity, and visual medium** (24–30 scenes per 60s episode).

---

## 3. How to Build 24–30 Radically Different Scenes Per 60s Episode (Without Blowing NB3 Quota)

To hit **~25 distinct scenes in 60 seconds** cleanly and sustainably, rotate deliberately across **6 distinct visual world types** (never repeating the same world type twice in a row!):

1. **Bespoke NB3 Tactile Worlds (6–8 scenes/ep):** Full-bleed NB3 plates/cutouts representing key metaphors or physical rooms (lit in distinct graphic-design palettes — never all the same room!).
2. **Real 3D Blender / Three.js Sets (5–7 scenes/ep):** Procedural 3D architecture/props with CC0 photo-scanned PBR textures + baked lighting (or thick-ink stylized 3D worlds when appropriate) where 2D NB3 cutouts or speaker windows move through real 3D space.
3. **Archival B-Roll & Found Cinema Collisions (4–6 scenes/ep):** Public-domain `archive.org` / Prelinger / NASA / microscopy / nature / 16mm clips framed full-bleed or ripped into kinetic split-screens, color-polarized or overlaid with stage cellophane.
4. **Macro Physical Insert Worlds (4–5 scenes/ep):** Tight extreme-close-up worlds built from high-res textures + NB3 props + live SVG/Canvas animation (e.g., ink spreading in water, clockwork gears meshing, brass compass needles snapping, a match striking, celluloid film rushing past a gate).
5. **Graphic-Design Poster / Swiss Typographic Slams (3–4 scenes/ep):** Full-screen Josef Albers / Saul Bass / Ikko Tanaka / Risograph poster transitions where the background *flips color completely* (e.g., chalk white → vermilion → Klein blue → lacquer black) for 1.5–2.0s as a kinetic diegetic visual punch.
6. **Live Archival Speaker Hero Cuts (3–4 scenes/ep):** Instead of trapping the speaker in a tiny static box for 60 seconds, **cut or zoom into the speaker full-frame / dramatic close-up / split-screen** for key emotional punchlines, then dive straight out of their eyes, hand gesture, or CRT glass into the next 3D world!

---

## 4. The Mandatory `clip-forge` Pre-Render Rulebook (Check Before Every Render)

Every agent MUST verify these rules against `beat-sheet.md` and the pre-render contact sheet BEFORE rendering final video:

1. **No Same-Room Holds > 2.5 Seconds:** Scan the timeline in 2.0s buckets (`0s, 2s, 4s, ... 60s`). Every consecutive bucket MUST show a **radically different scene, composition, background, or color polarity**. If two consecutive 2s shots share the same room/stage, redesign one of them.
2. **Every Clause = Story Action + Camera Move:** Audit `words.json` clause-by-clause. Every spoken clause must trigger BOTH a **specific visual action** AND a **motivated camera move** (push-in, whip-pan, crane-up, orbit, dive-through).
3. **Every Concrete Noun Gets a Visual:** Whenever the speaker names a concrete thing (*wave, galaxy, dragon, brain, prison, mask, clock, mirror, mountain, river, coin, door*), that object MUST visibly appear/transform on the exact timestamp of that word.
4. **Always-Alive Backgrounds:** Zero frozen static images. Every 2-second scene requires live ambient motion (drifting dust, rippling caustics, parallax clouds, scrolling grids, animated smoke/embers, moving crowds, subtle 3D camera parallax).
5. **High Figure-Ground Separation (Caesar's "Pure White Face" Principle):** Keep the focal subject (archival speaker face, NB3 cutout character, hero prop, or diegetic caption) **luminously separated** from colored 3D/mixed-media backgrounds via tonal contrast, crisp rim-separation, or subtle soft subject glow — never let moody colored lighting turn faces muddy or illegible on a phone screen.
6. **Continuous Kinetic Transitions:** Bridge scene changes with **motivated camera/physical transitions** (0.15–0.30s whip-pan + directional blur, Z-axis portal dive, paper/cellophane tear-wipe, match-cut on shape/color, iris slam) rather than dead static cuts.
7. **Micro-Motion Every 0.3–0.8s:** Puppets blink/shift expression/point, props bounce/snap, SVG ink draws, needles tick, or graphic accents react at **0.3–0.8s intervals** inside every 2-second scene.
8. **0.8 SFX/sec Audio Architecture:** Place a frame-locked sound effect on **every camera move** (whoosh/swish) and **every visual reveal** (click, snap, chime, paper rip, mechanical clack, thud), ducked cleanly beneath the dialogue and mastered to `-14 LUFS`.
9. **24–30 Shot Pre-Render Contact Sheet QA Gate:** Before committing to a heavy final render, render a **contact sheet of 1 still per scene (24–30 panels)** and inspect it visually with `view_file`. Verify:
   - Zero consecutive panels look like the same static room/template.
   - Zero empty/blank frames or clipped faces/text.
   - Strong color-palette jumps across the grid.

---

## 4b. How the Law Is Measured (So It Can't Be Gamed)

Pixel-motion % is a weak signal: a slow camera drift inside one static room still counts as "motion", which is how Episodes `#01–#06` passed motion checks while never leaving their hero room. `scripts/qa_video.py` measures what the viewer actually experiences:

| Telemetry field | Gate | v1 `#01 / #02 / #03` | v1 `#04 / #05 / #06` |
| :--- | :--- | :--- | :--- |
| `dominant_world_pct` — share of runtime inside the single largest palette-world | **≤ 25%** | 48% / 63% / 84% | 81% / 87% / 86% |
| `longest_same_world_run_sec` | **≤ 6 s** | 18 / 30 / 42 s | 42 / 64 / 20 s |
| `distinct_worlds` (palette clusters of 2 s buckets) | **≥ 10** | 7 / 4 / 3 | 3 / 2 / 3 |
| `speech.longest_gap_sec` (dead air) | **≤ 0.8 s** | 1.08 / 2.22 / 1.20 s | 2.38 / 1.20 / 1.00 s |

- **Design target vs. measured floor:** design **24–30 shots** per 60s (this document's law), with no same-room hold > 2.5 s audited on the shot table. The telemetry enforces the floor — palette-similar scenes (e.g. two warm paper worlds) merge into one measured "world", so ≥ 10 measured worlds is what 24–30 well-designed shots typically produce, and the measured same-world gate is 6 s rather than the 2.5 s design rule.
- **Hero-world budget:** the hero frame's world appears in **≤ 3 shots** (thumb-stop, punchline, or loop seam) — use it as a **portal** (dive through its panels, slides, or compartments), never as the container.
- **Calibration:** a synthetic 2 s world-switching montage built from v1 footage reads 17% dominant world, 2 s longest run, 13 worlds — the gates are achievable. Metrics are proxies; the Blind Critic's eyes (see `docs/gauntlet/JUDGE_RUBRIC.md`) make the final call.

---

## 5. What We Explicitly Adapt (NOT Copy Blindly) From the Stickman Kit

- **Keep our visual identity:** We do **NOT** copy generic white bean-head stickmen or thick-ink cartoon clones. YouTube actively suppresses mass-produced lookalike channels (as Caesar himself warns in Section V). Instead, we pair his **empirical retention physics** (2.1s world switches, 83.5% camera motion, 96.6% active motion, 0.8 SFX/sec, every-noun-visualized, 2D subjects in 3D worlds) with **@stevencasteel's unmistakable graphic-design-school tactile mixed media** (archival footage, NB3 photoreal cutouts/puppets, sunlit skeuomorphic materials, real PBR 3D worlds, zero neon clichés).
- **Local GPU One-Click Offload (Caesar Step 11):** For heavy 3D Blender EEVEE/Cycles episodes (20–30 real 3D sets per video), the cloud agent prepares the entire deterministic bundle — **script, Whisper `words.json`, Three.js/JSON camera plan, Python `blender/` 3D set builders, NB3 cutouts/textures, SFX stems, captions, and a one-click `render_local.bat` (Windows) + `render_local.sh` (macOS/Linux)** — so heavy GPU rendering runs fast on Steven's local PC without burning cloud limits, while lightweight contact sheets and HyperFrames previews still verify in the cloud.
