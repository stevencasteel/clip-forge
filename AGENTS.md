# AGENTS.md — Playbook for AI Agents

Welcome to **clip-forge**. This repo is designed so multiple AI agents across cloud and local sessions can collaborate cleanly on transcription, clip selection, asset generation, and ~60-second short-form video production for **@stevencasteel** (YouTube Shorts, TikTok, X).

## 1. Orientation Checklist (Start Here Every Session)
1. Read `catalog.json` to see all ingested `sources` and in-progress/completed `clips`.
2. Read `docs/STYLE_GUIDE.md` before proposing creative direction, motion design, or visual treatments.
3. Read `docs/ASSET_PIPELINE.md` before generating images or ingesting new audio/video transcripts.
4. Read `docs/RETENTION_AND_MOTION_BENCHMARKS.md` before designing ANY storyboard, beat sheet, or video render — **mandatory 2-second radical scene-change law (24–30 distinct scenes per 60s episode, never one static room)**.
5. **Idea-first, not frame-first.** Design every episode from the transcript outward (idea spine → hook → clause map → world casting → shots → assets). The hero frame is one cast member (≤ 3 shots: thumb-stop, punchline, or loop seam), a portal you dive out of — never the container the whole episode lives in.
6. To rebuild or raise the quality of existing episodes, run the **Gauntlet Loop**: `docs/GAUNTLET_LOOP.md` (Blind Critic packet: `docs/gauntlet/JUDGE_RUBRIC.md`).

## 2. Standard Workflows

### A. Ingesting a New Talk / Interview
1. Create `sources/<slug>/` with `meta.json` and `raw/`.
2. Save the AI Studio **Gemini Transcribe 1** export (from Google Drive `Google AI Studio/` folder, with `enableWordTimestamps: true` in Verbatim mode) into `sources/<slug>/raw/`.
3. Run the parser:
   ```bash
   python3 scripts/parse_aistudio.py sources/<slug>/raw/<file>.json --out-dir sources/<slug> --prefix <part>
   ```
4. Register the new source in `catalog.json`.

### B. Designing a New ~60-Second Clip
1. Create `clips/<clip-slug>/` containing:
   - `clip.json` — source slug, start/end timestamps (seconds), target platforms (`youtube_shorts`, `tiktok`, `x`), chosen style blend, and status (`ideation` | `scripted` | `assets_ready` | `rendered` | `published`).
   - `beat-sheet.md` — second-by-second breakdown synced to word timestamps: spoken line, visual layer (real footage vs. Nano Banana 3 transparent cutout vs. animated collage/effect), camera move/transition, and SFX/music cue.
   - `asset-prompts.md` — exact prompts for **Nano Banana 3** (transparent up to 8K photorealistic cutouts/elements) and any archival/real image references.
2. Update `catalog.json` under `clips`.
3. **QA gate before `status: "rendered"`:** run `python3 scripts/qa_video.py renders/<slug>.mp4 --words clips/<slug>/words.json --hero assets/hero-frames/<slug>.jpg --out renders/qa/gauntlet/round-NN/<slug>` and inspect every evidence image. Do not mark a new episode `rendered` while it fails its hard gates (dominant world > 25%, same-world run > 6 s, dead air > 0.8 s, true peak > −1 dBTP, captions outside the phone safe zone). Record the result under the clip's `gauntlet` field in `catalog.json` (v1 Episodes #01–#06 carry `verdict: "FAIL"` from the Round-0 baseline until rebuilt).

### C. Visual & Aesthetic Rules (Important!)
- **Prefer real-looking, tactile, photorealistic imagery** (transparent 8K cutouts via Nano Banana 3 + real archival photography/art) animated and transforming *around* real footage of the speaker.
- **Avoid generic procedural-only motion graphics** (flat vector circles/bars) unless intentionally layered as a small accent (e.g., Vox-style callouts or HUD overlays).
- **Blend styles deliberately** — see `docs/STYLE_GUIDE.md` for the approved palette (Speed Ramp/Velocity, Anime OP / 3D Manga, Vox / MagnatesMedia Editorial, Paper-Rip Mixed-Media Collage, 3D Tracking, and Brainrot).

## 3. Git Hygiene & Repo Backup Policy
- **Back up finished creative assets in the repo** (no Google Drive required):
  - `assets/hero-frames/` — verified bespoke hero frames (`01-*.jpg` .. `36-*.jpg`)
  - `assets/nb3/<clip-slug>/` — verified NB3 plates, cutouts & puppet sheets
  - `renders/<clip-slug>.mp4` — platform-ready `1080×1920` delivery `.mp4`s kept under **45 MB** (under GitHub's 50 MB warning / 100 MB hard limit) + `renders/qa/` contact sheets
- **For `> 50 MB` archival-bitrate masters**, attach them directly to **GitHub Releases** (`gh release create`) on this repository (supports up to 2 GB/file without bloating Git history).
- **Commit a delivery `.mp4` only when that episode passes its QA gate.** Per-iteration QA evidence (contact sheets as JPG, `telemetry.json`, judge reports) is committed every round instead — re-committing 30 MB renders each iteration bloats history permanently.
- Never commit huge raw downloaded source videos/audio (`sources/**/raw/*.mp4`, `*.wav`, or 8K raw exports — already ignored by `.gitignore`).
- Always keep `catalog.json` and `roster-36.json` valid JSON and up to date after adding a source or clip.
- Use clear, descriptive commit messages (e.g., `Add mckenna-john-hazard-1998 transcript and kinetic SRT`).
