# The clip-forge Gauntlet Loop: Episodes #01–#03 Rebuild

> **Origin:** Adapted from the *Gauntlet Loop* adversarial multi-agent workflow (Matt Shumer's *Claude of Duty*, hardened on `MESOELFY_OS`: 28 → 71 → 87/100). That version was built for a game. This one is rebuilt for **~60-second archival-speaker shorts**: they're judged on a timeline, not on game states; the judge can't hear; renders are expensive; and binaries bloat git.
>
> **How to use:** Tell an orchestrating agent at the repo root: *"Execute `docs/GAUNTLET_LOOP.md`."* Or paste the **Drop-In Prompt** below into any orchestrator (Claude Code, Codex, Antigravity, Cursor). The three `[BRACKETED]` fields have defaults.
>
> **Companion files:**
> - [`docs/gauntlet/JUDGE_RUBRIC.md`](gauntlet/JUDGE_RUBRIC.md): the **only** document the Blind Critic sees.
> - [`docs/gauntlet/EPISODE_BRIEFS_01-03.md`](gauntlet/EPISODE_BRIEFS_01-03.md): builder-only starting hypotheses. **Never** give it to the judge.
> - [`scripts/qa_video.py`](../scripts/qa_video.py): the evidence-pack + telemetry generator.
> - [`renders/qa/gauntlet/round-00/`](../renders/qa/gauntlet/round-00/): the measured v1 baseline.

---

## Why v1 Needs a Gauntlet: The Round-0 Baseline (Measured, Not Claimed)

The v1 hero frames are genuinely strong. The failure is that **each episode was designed *from* its hero frame**: the still was decomposed into layers and the camera stayed in that one room for a minute. Docs written after v1 already ban this ("the hero frame is ONLY Scene 1"), but #01–#03 were never rebuilt, and nothing measured it, so pixel-motion checks passed while the layout never changed.

`scripts/qa_video.py` on the shipped v1 renders (Dec 2026):

| Metric (gate) | #01 Alan Moore | #02 Carl Jung | #03 Manly P. Hall |
|---|---|---|---|
| **Dominant world share** (≤ 25%) | 48% ❌ | 63% ❌ | 84% ❌ |
| **Longest same-world run** (≤ 6 s) | 18 s ❌ | 30 s ❌ | 42 s ❌ |
| **Distinct worlds** (≥ 10) | 7 ❌ | 4 ❌ | 3 ❌ |
| **Dead air > 0.45 s** (max gap ≤ 0.8 s) | 4.8 s total, max 1.08 s ❌ | 9.3 s total, max 2.22 s ❌ | 6.7 s total, max 1.2 s ❌ |
| **Freeze spans > 0.5 s** | 0.5 s ❌ | 2.8 s ❌ | 4.5 s ❌ |
| **True peak** (≤ −1 dBTP) | **0.0 dBTP (clipping)** ❌ | −1.5 ✅ | −1.5 ✅ |
| Integrated loudness (−14 ±1 LUFS) | −14.3 ✅ | −14.0 ✅ | −14.0 ✅ |
| Captions inside phone safe zone (eye check, `02_phone_safezone.jpg`) | ❌ (y≈1522) | ❌ (y≈1388–1628, unspoken words at 42% opacity) | ❌ (y≈1650, 35 px serif, illegible) |
| First hook payoff | "magician" at 13–16 s | strongest line at 34.5 s | ✅ opening line; then 1.14 s of dead air at 3.1 s |
| Active-motion % (weak signal) | 90% | 86% | 70% |

The same disease runs through #04–#06 (dominant world 81–87%, same-world runs of 20–64 s). They're next in line, after this loop proves the method on #01–#03.

**Calibration:** a synthetic 2-second world-switching montage reads 17% dominant world, 2 s longest run, 13 distinct worlds. So the gates are achievable and they discriminate. These metrics are still proxies: the judge's eyes decide, and the metrics stop anyone arguing with them.

---

## What Changed vs. the Game Edition

| Game Gauntlet | clip-forge Gauntlet | Why |
|---|---|---|
| Build features, judge states | **Idea-first, not frame-first:** transcript → hook → clause map → world casting → shots → assets | The v1 failure was a design-order failure, not a polish failure |
| `?qa=1` bridge + `stepSim()` | Seek the paused GSAP timeline (`window.__timelines.root`); the harness measures captions and errors from the DOM | Compositions are already deterministic; seek, never `sleep()`. Measure, don't trust self-reports |
| Screenshots `00`–`06` of game states | Time-sampled evidence: 2 s contact sheet, hook strip, phone-scale safe-zone, climax strip, loop seam, scene manifest | A short lives or dies on its 2-second rhythm, first second, and last second |
| Judge sees screenshots | Judge works in an **isolated packet directory** and also gets the verbatim transcript; it's told it **cannot hear** | Noun→image fidelity needs the words; audio is judged only via measured telemetry; no repo access means no leaked builder intent |
| One build gate per round | **Animatic gate:** a scored 540×960 draft render (dimensions 1–4 + world/speech/bridge gates) before any full render | A full CPU render costs ~4–5 min per episode; the draft catches the 2-second-law failure and settles hook A/B tests cheaply |
| Builders split by specialty | Builders split **by episode**, plus one Systems builder that lands first | Disjoint file ownership falls out naturally (`clips/<slug>/**`) |
| "Technical Stability" scored /15 | Technical = **hard gates** (pass/fail) | Zero errors isn't a matter of taste; the points go to creative dimensions |
| Ship every green round | Ship code + JSON + JPG evidence every round; **MP4s only on PASS** | `renders/` is already ~195 MB; three rounds × three 30 MB renders would add ~270 MB of history |

---

## The Drop-In Prompt

````markdown
Your job is to orchestrate a multi-agent **Gauntlet Loop** that rebuilds clip-forge Episodes **#01 Alan Moore, #02 Carl Jung, #03 Manly P. Hall** (`stevencasteel/clip-forge`) into unmistakably best-in-class ~60-second vertical shorts: they stop a thumb in 0.3 s, hold it with a visual change every ~2 s, land the idea, and loop into a rewatch. This is a re-edit and re-design from the idea outward, not polish. Then fix the project-level causes so Episodes #04–#36 start right.

Read first: `AGENTS.md`, `docs/STYLE_GUIDE.md`, `docs/RETENTION_AND_MOTION_BENCHMARKS.md`, `docs/ASSET_PIPELINE.md`, this file (`docs/GAUNTLET_LOOP.md`, especially the Round-0 baseline), and `renders/qa/gauntlet/round-00/`.

### 0. The Law: Idea-First, Not Frame-First
v1 started from a gorgeous hero frame and decomposed it into layers, so each episode lived inside that one room (measured dominant-world share: 48% / 63% / 84%). Keep the hero frames, but demote them:
- **Design order:** transcript → idea spine → hook → clause map → world casting → shot table → assets. The hero frame enters at the casting step, as one cast member.
- **Hero world budget:** at most 3 shots (~≤ 15% of runtime; telemetry gate `hero_world_dwell_le_20pct`), placed where it works hardest: the thumb-stop open, the punchline, or the loop seam. It is never the default background.
- **Portal, not container:** each hero frame already has natural doors (Moore's comic panels and porthole, Jung's loupe and slides, Hall's cabinet compartments). Open on the hero, Z-dive through a door, and don't come back until the punchline or the loop seam.
- **Every other world is designed for its clause**, not derived from the hero's palette or props. Cohesion comes from one lens per episode (e.g. print / optics / museum light: grain, grade family, type system, sound room) and from the idea's throughline, not from one set.
- **Kill test:** if the muted contact sheet reads as "one room with stuff added", the episode fails, however good the room is.

### 1. Benchmarks and Rubric (fixed, not regenerated)
The rubric, benchmark traits and hard gates live in `docs/gauntlet/JUDGE_RUBRIC.md`. Use it verbatim every round so scores are comparable across rounds. Don't rewrite it mid-loop. If you think it's wrong, note it in the hand-off.

### 2. Phase 0: Foundation (fix the factory before the product)
**Step 0, coordinator, before anything else (in parallel):**
- **Access check.** Verify each of these: `archive.org` (source footage; some cloud network policies block it), a Gemini API key for NB3 (`generativelanguage.googleapis.com`, stored as an environment secret, never in the repo), npm (to install HyperFrames; pin and record the version, docs name `v0.10.43`), and GitHub releases. If one is blocked, ask the user. Don't work around it.
- **Round-0 judge.** Run the Blind Critic (§6) on the committed `renders/qa/gauntlet/round-00/<slug>/` packs to get R0 scores for the before/after table. Bridge gates show as "not measured" for v1; that's expected.
- **Audit.** Spawn 3 parallel **read-only** auditors: (a) pipeline reproducibility, (b) docs/rules consistency, (c) media provenance and rights. They report; they don't fix.

**Known issues to confirm and fix.** Items 1–4 are built by the Wave A Systems builder (§5). Items 5–6 belong to the coordinator.
1. **Reproducible staging: `scripts/stage_assets.py`.** The compositions in `clips/0{1,2,3}-*/hyperframes_index.html` load `./assets/*.png`, `./assets/gsap.min.js` and `clip_raw.mp4`, none of which are committed. `assets/nb3/*/manifest.json` point at absolute paths on another machine (`/home/antigravity/...`). Sprite sheets (e.g. `NB3-03-02_portrait_puppet_sheet.jpg`) need crop/key parameters that nobody recorded. → Add `clips/<slug>/assets.json` (source file, crop box, key mode, threshold/feather, output name). `stage_assets.py` then rebuilds `clips/<slug>/assets/` deterministically: NB3 cut-outs via `scripts/prep_nb3_alpha.py`, `gsap.min.js` copied from `engine/vendor/`, and the source footage fetched and trimmed to the v1 clip window as `exports/<slug>.clip_raw.mp4`, with URL, sha256 and in/out points recorded in `clip.json`. Make the manifest paths repo-relative.
2. **Edit decision list: `scripts/apply_edl.py`.** Trims and reorders live in `clips/<slug>/edl.json`: an ordered list of `{"in": s, "out": s}` segments in **v1 clip seconds**, the same timebase as the committed v1 `words.json`. `apply_edl.py` cuts the voice stem `exports/<slug>.rNN.voice.wav` from `clip_raw.mp4` and **derives** the new `words.json` and `subtitles-kinetic.srt` by mapping the v1 word timestamps through the EDL. No re-transcription is needed. Keep the v1 words as `clips/<slug>/words.v1.json`. Never hand-edit the derived `words.json`.
3. **One render entry point: `scripts/render_episode.sh <slug> <round> [--draft]`.** It runs stage → `apply_edl.py` → HyperFrames render → `motion-library/ffmpeg_post.py` (voice stem + `clips/<slug>/sfx_cues.json` + optics + 2-pass −14 LUFS) → capture harness → `scripts/qa_video.py`. Output goes to `exports/<slug>.rNN[.draft].mp4`; `exports/` is gitignored. Note: `ffmpeg_post.py` already targets −1.5 dBTP, yet v1 #01 shipped at **0.0 dBTP**. Find out which path produced it. The gate checks the output, never the setting.
4. **Capture harness: `scripts/qa_capture.mjs`** (Playwright; Chromium is preinstalled; see §3).
5. **Docs and catalog** (coordinator): reconcile any remaining contradictions the auditors find. `catalog.json` clips carry `gauntlet: {round, telemetry, gates_passed, failed_gates, unmeasured_gates, judge_score, verdict}` (R0 is already filled). v1 #01–#06 keep `status: "rendered"` with `verdict: "FAIL"`. A rebuilt episode gets `status: "rendered"` only with `verdict: "PASS"`.
6. **Git weight** (coordinator): before overwriting a v1 MP4, attach it to a GitHub Release `v1-archive` (`gh release create`). Candidate renders live in `exports/` only. An MP4 is copied to `renders/<slug>.mp4` only when that episode PASSES.

### 3. Deterministic Capture Harness (the video equivalent of `?qa=1`)
- Each composition exposes a paused GSAP timeline at `window.__timelines.root`. Under `?qa=1` it also exposes `window.__qa = { seek(t), scenes() }`, where `scenes()` returns `[{id, start, end, ...}]`. Any extra fields (world names, intents) are for the builder's own debugging only.
- `qa_capture.mjs`: **seek and screenshot, never `sleep()`**. Sample every 0.5 s. It writes `exports/<slug>.rNN.bridge.json` with exactly this schema; `qa_video.py` drops any other key so builder labels never reach the judge:
  `{consoleErrors:[...], pageErrors:[...], missingAssets:[...], captions:{samples, outsideSafeZone:[{t,box}], undersized:[{t,px}], lowContrast:[{t,ratio}]}, sceneBoundaries:[t,...], sfx:{cues_per_sec, boundary_cue_pct}}`
  - **Captions are measured from the DOM, not self-reported.** Tag caption elements `data-qa-caption`. The harness reads `getBoundingClientRect()` and the computed font size, and computes contrast from the caption's computed color against the screenshot pixels behind its box. Safe zone: **x ∈ [60, 940], y ∈ [220, 1440]** on 1080×1920. Font ≥ 64 px. Contrast ≥ 4.5:1.
  - **Errors:** console errors, page errors, failed requests, `<img>` with `naturalWidth === 0`, and media that never reaches `readyState ≥ 2`.
  - **SFX:** `clips/<slug>/sfx_cues.json` is the actual mix input to `ffmpeg_post.py`, so it's measured, not claimed. Report cues/sec (target 0.7–0.85) and the share of `sceneBoundaries` with a cue within ±50 ms (target ≥ 90%).
  - It also writes `05_scene_manifest.jpg`: one still per scene, labeled with **shot #, time range and the spoken words only**.
- Evidence and telemetry come from **one command**, never hand-merged. Its `telemetry.json` goes to the judge unmodified:
  `python3 scripts/qa_video.py exports/<slug>.rNN.mp4 --words clips/<slug>/words.json --voice exports/<slug>.rNN.voice.wav --hero assets/hero-frames/<slug>.jpg --bridge exports/<slug>.rNN.bridge.json --exceptions clips/<slug>/exceptions.json --label "<slug> | round NN" --out renders/qa/gauntlet/round-NN/<slug>`
  Don't pass `--climax` or any descriptive label: builder-chosen windows bias the judge. The climax strip always covers the final 12 s through the last frame.

### 4. Pre-Production per Episode (before touching HyperFrames)
Each episode builder starts from its brief in `docs/gauntlet/EPISODE_BRIEFS_01-03.md` (hypotheses, not orders), then writes:
1. **Idea spine** (top of `clips/<slug>/edit-decisions.md`, 5 lines): the one-sentence idea; the hook (what is *seen* and *heard* in the first 1.0 s); the turn; the punchline with its timestamp; the loop seam (how the last frame flows into frame 0).
2. **Edit decisions:** `edit-decisions.md` holds the human-readable log; `edl.json` is the machine version. Trim dead air (gaps > 0.45 s to ~0.15–0.25 s) and add any cold open. **Integrity:** whole-sentence moves only; never splice inside a sentence; never separate a question from its answer; on-screen quotes verbatim. A deliberately kept pause goes in `clips/<slug>/exceptions.json` as `{gate, at_sec, rationale ≤ 160 chars}`. That rationale is the **only** builder-written text the judge ever sees.
3. **Shot table:** rewrite `beat-sheet.md` as one table with columns `# | start–end | words | world | worldType | noun visuals | action | camera move | transition in | SFX`. Aim for 24–30 shots, ≥ 10 distinct worlds, no world type twice in a row, and the hero world in ≤ 3 rows. The RETENTION doc's **design** rule (no same-room hold > 2.5 s) is audited on this table. The telemetry gate is 6 s because palette-similar shots merge when measured.
4. **Asset budget** (`nb3-asset-plan.md`): reuse `assets/nb3/<slug>/` first. Cap new NB3 generations at ≤ 12 per episode per round, with prompts logged. Fill shot count with cheap worlds: typographic color-flip slams, archival inserts, procedural macro worlds, and speaker reframes where speaker footage exists (#03 has none). Spend NB3 on the 6–8 worlds that carry the meaning.
5. **Animatic gate (cheap, scored).** Run `render_episode.sh <slug> NN --draft` (540×960; placeholder assets allowed), then `qa_video.py --mode animatic`, which skips the delivery-spec gates and keeps the rest. A fresh Blind Critic scores **dimensions 1–4** on the draft evidence; the hook score decides A/B choices such as #02's cold open. The animatic passes when every counted world, speech and bridge gate is green and dimensions 1–4 are each ≥ 70%. Only then do the full render.

### 5. Parallel Builders with Strict File Ownership
- **Wave A: one Systems builder, lands first.** Owns `motion-library/**`, `engine/**`, `scripts/**` (except `scripts/qa_video.py`). `exports/` is already gitignored (`**/exports/`). Delivers Phase-0 items 1–4: `stage_assets.py`, `apply_edl.py`, `render_episode.sh` and `qa_capture.mjs`. It also delivers caption-engine safe-zone/size/contrast enforcement with `data-qa-caption` tagging, the `window.__qa` helper, and a transition kit (whip-pan, Z-axis portal dive, paper/cellophane tear-wipe, iris slam, full-frame color-flip slam, match-cut helper). Each transition helper returns its SFX cue entry for the builder to place in `sfx_cues.json`. Wave A proves the chain end to end on v1 #01 before publishing the API in `motion-library/README.md`. Wave B starts only after that.
- **Wave B: three Episode builders, in parallel.** Builder *N* owns only `clips/<slug>/**` and `assets/nb3/<slug>/**`. Builders run `--draft` renders into `exports/` and stills only, never full masters, and never competing full renders.
- **Coordinator** owns `catalog.json`, `roster-36.json`, `renders/**`, `docs/**`, `AGENTS.md`, `README.md`, `scripts/qa_video.py` and the single gate: full renders **sequentially** → `qa_video.py` → judges → commit + push. Integration-seam fixes are coordinator-only.

### 6. Fresh-Context Blind Critic (one per episode, every round)
- The coordinator assembles an **isolated packet directory outside the repo**, e.g. `/tmp/gauntlet-judge/<slug>-rNN/`, containing: `JUDGE_RUBRIC.md` (copied from `docs/gauntlet/`), that round's evidence images `00`–`05`, the unmodified `telemetry.json`, and `transcript.txt` (the derived `words.json` flattened to `[t] word` lines).
- Spawn a **brand-new** judge per episode with zero history and that directory as its working directory, not the repo, so repo instructions like `AGENTS.md` don't load. Tell it to read only files in that directory. It returns `judge.md` in its final message, and the coordinator saves it verbatim to `renders/qa/gauntlet/round-NN/<slug>/judge.md`. The judge never sees beat sheets, code, briefs, earlier judge reports, builder notes or this prompt.
- **Pass bar, per episode:** total ≥ **85/100**, every dimension ≥ **70%**, and **all hard gates green**. A gate that isn't measured counts as red.

### 7. Repeat Until a Verified Pass
- Feed each episode's Top 5 defects into its builder's next wave. Episodes pass independently, and a passed episode is frozen.
- Never self-grade, cherry-pick frames, edit evidence, or loosen a gate to get a pass. Gate exceptions go only through `exceptions.json` (§4.2), and the judge decides whether the evidence supports them.
- Commit and push after every round: code, JSON, evidence JPGs (≤ ~2 MB per episode) and judge reports. On PASS, copy `exports/<slug>.rNN.mp4` to `renders/<slug>.mp4`; it must stay < 45 MB.
- Stop when all three pass, or at `[MAX_ROUNDS — default 4]` / `[TIME_OR_TOKEN_CUTOFF — default none]`. Then push the latest green state and hand off each failing episode's open Top 5.
- Finish with a before/after table (R0 → final: judge score, dominant-world %, longest same-world run, distinct worlds, dead air, first-payoff time, true peak), the final contact sheets, and updated `catalog.json` `gauntlet` fields.

### 8. Integrity and Platform Rules (non-negotiable)
- **Verbatim:** on-screen quotes match `words.json` exactly. Paraphrase only inside clearly title-styled hook cards. Reorder whole sentences only, and log it.
- **Real people:** use archival footage/photos with recorded provenance. A generated likeness of a real person must be visibly stylized (engraving, collage, paint) and never presented or labeled as a genuine photograph. If a realistic generated likeness ships, set the platform's altered/synthetic-content disclosure.
- **Rights:** record source, license/permission status and in/out points for every archival clip in `clip.json`.

### Operating Window
- **Branch:** `[BRANCH_NAME]`. Default: the branch your session was assigned; otherwise create `gauntlet/episodes-01-03`. Push after every round.
- **In scope:** #01, #02, #03, plus the Phase-0 project fixes. **Next run:** #04–#06 (same disease, measured), then the `magic-*` storyboards.
- **Stop condition:** all three episodes PASS per §6, OR the round/time cutoff.
````

---

## Running It in This Repo (Practical Notes)

- **Network and keys:** `archive.org` (source footage; blocked in some cloud environments), a Gemini API key for NB3, npm for HyperFrames, and GitHub for the `v1-archive` release. Sort these out before Phase 0. Everything else runs offline.
- **Re-measure the v1 baseline anytime** (no voice stem or bridge exists for v1, so those gates read "not measured"):
  ```bash
  python3 scripts/qa_video.py renders/01-alan-moore.mp4 --words clips/01-alan-moore/words.json --hero assets/hero-frames/01-alan-moore.jpg --label "01-alan-moore | round 00" --out renders/qa/gauntlet/round-00/01-alan-moore
  ```
- **Thresholds** live at the top of `scripts/qa_video.py` (`GATES`, `WORLD_SIM`). Change them only with a calibration note: measure a known-good and a known-bad video and record both readings in the script comment.
