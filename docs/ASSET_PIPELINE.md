# Asset & Transcription Pipeline

## 1. Audio/Video Transcription (Gemini Transcribe 1 via AI Studio)

We use **Google AI Studio (`gemini-transcribe-1`)** to produce accurate transcripts with **word-level timestamps** (up to 8 hours per file).

### Steps to Transcribe a New Source
1. Open **Google AI Studio** and select **`gemini-transcribe-1`**.
2. Set mode to **Verbatim** (required for word-level timestamps; Smart mode disables timestamps).
3. Turn **Word-level timestamps** ON.
   - *Note:* Speaker diarization only works on audio ≤15 minutes; leave it OFF for longer talks and add speaker labels in post if needed.
4. Set language explicitly to **English (`en-US`)**.
5. Paste the relevant custom vocabulary file from `vocab/` (e.g., `vocab/terence-mckenna.txt` — one term per line, no commas, max 1,000 terms).
6. Upload the audio/video file and run transcription.
7. **Important — Exporting Word-Level Timestamps:**
   AI Studio's "Copy as text" and "Copy as markdown" buttons strip word timestamps. Instead:
   - Click **Save** in AI Studio.
   - Open your **Google Drive → `Google AI Studio/`** folder and download the saved session file (it is raw JSON containing `.chunkedPrompt.chunks[1].parts[0].audioTranscription.words`).
   - Place it in `sources/<slug>/raw/<part>-aistudio.json`.
8. Parse it into usable artifacts:
   ```bash
   python3 scripts/parse_aistudio.py \
     sources/<slug>/raw/<part>-aistudio.json \
     --out-dir sources/<slug> \
     --prefix <part>
   ```
   This generates:
   - `<prefix>-words.json` — clean list of `{word, start, end}` in seconds
   - `<prefix>-subtitles.srt` — standard readable captions
   - `<prefix>-subtitles-kinetic.srt` — 1–3 word short-form captions
   - `<prefix>-transcript.txt` — timestamped paragraph transcript

---

## 2. High-Res Visual Assets & Mixed-Media Production Stack

### A. Nano Banana 3 (Subscription Ideation → AI Studio / API Upscaling)
- **In-Agent Ideation & Rapid Concepting (Antigravity `generate_image`):** Powered natively by **Nano Banana 3** on subscription (`756×1344` for `9:16` frames; `1024×1024` native RGBA transparent PNG cutouts when prompted for alpha transparency). Use this for fast 6-moment storyboards, look-dev waves, and puppet keyframe sequences.
- **Final Master Upscaling & Multi-Layer Exports (Google AI Studio / Gemini API `gemini-nano-banana-3`):** Feed approved still frames or prompts into **Google AI Studio / Flow** or the **Gemini API** (`image_size: "2K" | "4K" | "8K"`) when native 2K–8K masters, layer decomposition bundles, or live-text SVGs are needed.
- **Custom Physical Typography Rule:** Never leave sterile computer fonts in final stills. Use typed HTML/CSS layouts strictly as rough compositional & wording guides, and instruct Nano Banana 3 to re-render all text in bespoke tactile mediums (liquid-gel glass, chrome-beveled 3D bubble type, scratched chalk, dry-brush sumi-e ink, stitched wool felt, fractured crystal, etc.).

### B. Nano Banana 3 Mixed-Media Puppetry (Keyframes & In-Betweens)
- Leverage NB3's multi-turn character/scene consistency to **puppet** still frames across **4–8 consistent states** (blinking, sudden expression shifts, head turns, hands opening/grabbing/releasing props, objects morphing).
- Export as discrete puppet frames (or isolated transparent-PNG limbs/props) played on a tactile **6–12 fps stop-motion cadence** inside smooth **60 fps camera speed-ramps and 3D parallax**.

### C. Hybrid Video & 3D Production Stack (HyperFrames + Three.js + Blender + FFmpeg)
- **HyperFrames (`HTML + CSS 3D + SVG + GSAP + Three.js` → FFmpeg):** Our primary agent-editable timeline engine (`hyperframes v0.10.43`). Ideal for graphic-design-school typography, live SVG diegetic handwriting synced to millisecond `words.json`, CSS `multiply`/`screen` cellophane & CMYK overprints, 6–12 fps NB3 stop-motion puppet frame-swappers, and seekable Three.js scenes.
- **Custom Python / FFmpeg Engine (`engine/` + `scripts/prep_nb3_alpha.py` + `scripts/synth_sfx.py`):** Handles spill-suppressed chromakey RGBA extraction, frame-accurate `archive.org` video prep, procedural physical-DSP foley synthesis, and 2-pass `-14 LUFS` broadcast 3-stem audio mastering with sidechain voice-ducking (`engine/mix_audio.py`).
- **Blender (`bpy` headless / Cycles CPU Embree / Colab GPU):** Used for photorealistic 3D props, raytraced refractive glass, and offline lighting bakes exported as transparent alpha passes or lightmaps for HyperFrames/Three.js.
- **Prompt & Storyboard Documentation:** Save per-episode beat sheets (`beat-sheet.md`), metadata (`clip.json`), word timestamps (`words.json`), HyperFrames source (`hyperframes_index.html`), and NB3 asset plans (`nb3-asset-plan.md`) under `clips/<nn>-<slug>/`.

### D. The 5 Pro 3D, Optics & Spatial-Audio Rules (Mandatory for All Episodes)
1. **Never Code 3D or Motion Blind (24–30 Shot Contact Sheet QA Gate):** Before rendering final video, always generate a **24–30 panel multi-shot contact sheet** (one frame per ~2s scene) — and for true 3D sets, **4 camera angles + 2 close-up corner crops** — and inspect every panel via `view_file`. Verify **zero consecutive panels share the same static room**, zero empty frames, and clean subject/caption framing while fixing is still instant and free.
2. **Bake 3D Lighting Offline Instead of Fighting WebGL (Or Render EEVEE on Local GPU):** On CPU-only VMs, never fight slow/flat real-time WebGL bounce lighting. Bake **directional lightmaps + contact AO** offline in Blender Cycles CPU (Intel Embree) (~3–4 min bake) for Three.js/HyperFrames, OR use the **Local GPU One-Click Render Bundle** (Section 2F below) to render full Blender EEVEE/Cycles 3D scenes fast on Steven's local GPU.
3. **Procedural Geometry Works; Procedural Textures Don't:** Never leave bare mathematical shaders on physical surfaces. Pair clean procedural 3D meshes with **CC0 photo-scanned PBR maps (Poly Haven / AmbientCG)** (brushed brass, enamel steel, birch wood, lime plaster, slate, velvet) plus **NB3 custom prop label atlases** (apothecary bottles, Oblique Strategies cards, console tape, Dymaxion maps).
4. **Wide Shots Lie — Walk Corners Like a QA Tester:** Zoom into tight seams and corners on every QA pass. Use real **catenary gravity sag** for hanging cables/wires, **cloth/physics curves** for draped fabrics, and **thick bases + specular/refraction layers** for glass objects so nothing reads as stiff CG or plastic.
5. **The Last 15% of Realism Is Optics + Spatial Sound (~0.8 SFX/sec):** Unify mixed-media layers under one camera lens with subtle **35mm film grain (`noise`)**, **soft optical highlight bloom/vignette**, **subtle face/subject glow for figure-ground pop**, and **4× MSAA** (for WebGL). In audio (`mix_audio.py` / `motion-library/ffmpeg_post.py`), layer a **continuous quiet physical room-tone bed**, **~8 frame-locked SFX per 10 seconds** (whooshes on every camera transition, tactile hits/clicks/chimes on every reveal), **L/R stereo panning**, and **short room early-reflection reverb**, mastered 2-pass to **`-14 LUFS`**.

### E. V2 Multi-World Scene-Switching Pipeline (24–30 Radically Different Scenes / 60s)
Per [`docs/RETENTION_AND_MOTION_BENCHMARKS.md`](RETENTION_AND_MOTION_BENCHMARKS.md), never trap an entire episode inside a single room or container. Assemble **24–30 distinct ~2-second scenes** per 60s video by rotating across 6 world types (never repeating the same world type back-to-back):
1. **Bespoke NB3 Tactile Worlds (6–8 scenes):** Distinct NB3 environments/plates/puppets with bold color-palette jumps.
2. **Real 3D Blender / Three.js Sets (5–7 scenes):** 3D sets with PBR textures or stylized depth where 2D NB3 cutouts and speaker windows live inside real moving 3D cameras.
3. **Archival B-Roll & Found Cinema Collisions (4–6 scenes):** Verified `archive.org` / Prelinger / NASA / microscopy / nature 16mm footage, full-bleed or split-screen with cellophane/color polarization.
4. **Macro Physical Insert Worlds (4–5 scenes):** Tight tactile macro worlds (ink-in-water, gears, dials, film gates, hands/props) driven by NB3 sprites + live SVG/Canvas animation.
5. **Graphic-Design Poster / Typographic Slams (3–4 scenes):** Full-screen Saul Bass / Albers / Ikko Tanaka / Swiss color-flip poster beats (1.5–2.0s) synced to punchline words.
6. **Live Archival Speaker Hero Cuts (3–4 scenes):** Full-frame / dramatic close-up speaker cuts on emotional peaks, transitioning seamlessly out via Z-axis dive, whip-pan, or tear-wipe.

### F. Hybrid Cloud + One-Click Local GPU Render Bundle (`.bat` / `.sh`)
Inspired by `@caesarscales` Step 11, heavy 3D Blender EEVEE/Cycles multi-set episodes should NOT burn cloud CPU hours when a local GPU is available:
- **Cloud Agent Builds Everything Deterministically:** Script, tightened audio + Whisper `words.json`, clause-by-clause `beat-sheet.md`, NB3 cutouts/puppets, Three.js/JSON camera plan, Python `blender/build_scenes.py` scripts, SFX stems, captions, and a **pre-render 24–30 panel contact sheet** for Steven's approval.
- **One-Click Local Render Runner:** Ship `render_local.bat` (Windows) and `render_local.sh` (macOS/Linux) inside the clip folder so Steven can double-click on his PC to execute Blender EEVEE/Cycles GPU frame rendering + FFmpeg optics/caption/audio assembly in minutes.
- **Cloud Fast Mode:** For HyperFrames + pre-baked Three.js + NB3/archival multi-world episodes, the cloud VM can still render and push complete `< 45 MB` `1080×1920` `.mp4`s directly to `renders/`.

---

## 3. Binary Media & Repo Backup Policy

- **Backed Up Directly in Git (`main`):**
  - `assets/hero-frames/` — verified bespoke hero frames (`01-*.jpg` .. `36-*.jpg`)
  - `assets/nb3/<clip-slug>/` — verified NB3 plates, cutouts & puppet sheets
  - `renders/<clip-slug>.mp4` — platform-ready `1080×1920` delivery `.mp4`s kept **under 45 MB** + `renders/qa/` contact sheets
  - All JSONs (`catalog.json`, `roster-36.json`, `words.json`), `.srt`, `.md`, `motion-library/`, `clips/`, Blender/Python/HyperFrames code, and local `.bat`/`.sh` render runners.
- **Out of Git (`.gitignore`d):** Huge raw downloaded `archive.org` source videos/audio (`sources/**/raw/*.mp4`, `*.wav`), intermediate frame sequences, and `> 50 MB` archival masters (kept locally or attached via releases/external storage).


