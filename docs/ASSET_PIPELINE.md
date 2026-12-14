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
1. **Never Code 3D or Motion Blind (Self-Watching QA Loop):** Always auto-render multi-timestamp snapshots (`hyperframes snapshot`) — and for true 3D scenes, **4 camera angles + 2 close-up corner crops** — and inspect every frame via `view_file` before final master render. Fix clipping, halos, misregistration, and typography defects in code and re-verify.
2. **Bake 3D Lighting Offline Instead of Fighting WebGL:** On CPU-only VMs, never fight slow/flat real-time WebGL bounce lighting. Bake **directional lightmaps + contact AO** offline in Blender Cycles CPU (Intel Embree) or Python (~3–4 min bake) so Three.js/HyperFrames renders Unreal-grade shadows and bounced light cleanly at high speed.
3. **Procedural Geometry Works; Procedural Textures Don't:** Never leave bare mathematical shaders on physical surfaces. Pair clean procedural 3D meshes with **CC0 photo-scanned PBR maps (Poly Haven / AmbientCG)** (brushed brass, enamel steel, birch wood, lime plaster, slate, velvet) plus **NB3 custom prop label atlases** (apothecary bottles, Oblique Strategies cards, console tape, Dymaxion maps).
4. **Wide Shots Lie — Walk Corners Like a QA Tester:** Zoom into tight seams and corners on every QA pass. Use real **catenary gravity sag** for hanging cables/wires, **cloth/physics curves** for draped fabrics, and **thick bases + specular/refraction layers** for glass objects so nothing reads as stiff CG or plastic.
5. **The Last 15% of Realism Is Optics + Spatial Sound:** Unify mixed-media layers under one camera lens with subtle **35mm film grain (`noise`)**, **soft optical highlight bloom/vignette**, and **4× MSAA** (for WebGL). In audio (`mix_audio.py`), always layer a **continuous quiet physical room-tone bed** (print-shop air, faint lightbox hum, museum room tone), **L/R stereo panning** matched to where props live on screen, and **short room early-reflection reverb** on foley hits so every click, tear, and pencil stroke sits inside a real physical room.

---

## 3. Binary Media Storage Policy

- **In Git:** JSONs, `.srt`, `.vtt`, `.txt`, `.md`, Python/`bpy`/FFmpeg/Remotion scripts, Colab `.ipynb` render notebooks, `catalog.json`.
- **Out of Git (`.gitignore`d):** Raw `.mp4`/`.mp3`/`.wav`, high-res `.png`/`.jpg` frames, and rendered exports. Keep these in Google Drive or local `media/` / `assets_raw/` folders and record their source URL or Drive reference in `meta.json` / `clip.json`.

