# The clip-forge Gauntlet Loop: Episodes #01–#03 Rebuild

> **Origin:** Adapted from the *Gauntlet Loop* adversarial multi-agent workflow (Matt Shumer's *Claude of Duty*, hardened on `MESOELFY_OS`: 28 → 71 → 87/100). That version was built for a game. This one is rebuilt for **~60-second archival-speaker shorts**: they're judged on a timeline, not on game states; the judge can't hear; renders are expensive; and binaries bloat git.
>
> **How to use:** Tell an orchestrating agent at the repo root: *"Execute `docs/GAUNTLET_LOOP.md`."* Or paste the **Drop-In Prompt** below into any orchestrator (Claude Code, Codex, Antigravity, Cursor). Only the three `[BRACKETED]` fields need filling in.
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
| `?qa=1` bridge + `stepSim()` | Seek the paused GSAP timeline (`window.__timelines.root`) + `window.__qa` scene/caption telemetry | Compositions are already deterministic; seek, never `sleep()` |
| Screenshots `00`–`06` of game states | Time-sampled evidence: 2 s contact sheet, hook strip, phone-scale safe-zone, climax strip, loop seam, scene manifest | A short lives or dies on its 2-second rhythm, first second, and last second |
| Judge sees screenshots | Judge also gets the **verbatim transcript** with timestamps, and is told it **cannot hear** | Noun→image fidelity needs the words; audio is judged only via telemetry |
| One build gate per round | **Animatic gate** (one still per shot) before any full render | A full CPU render costs ~4–5 min per episode; the animatic catches the 2-second-law failure for free |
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
- **Hero world budget:** at most 3 shots (≤ 15% of runtime), placed where it works hardest: the thumb-stop open, the punchline, or the loop seam. It is never the default background.
- **Portal, not container:** each hero frame already has natural doors (Moore's comic panels and porthole, Jung's loupe and slides, Hall's cabinet compartments). Open on the hero, Z-dive through a door, and don't come back until the punchline or the loop seam.
- **Every other world is designed for its clause**, not derived from the hero's palette or props. Cohesion comes from one lens per episode (e.g. print / optics / museum light: grain, grade family, type system, sound room) and from the idea's throughline, not from one set.
- **Kill test:** if the muted contact sheet reads as "one room with stuff added", the episode fails, however good the room is.

### 1. Benchmarks and Rubric (fixed, not regenerated)
The rubric, benchmark traits and hard gates live in `docs/gauntlet/JUDGE_RUBRIC.md`. Use it verbatim every round so scores are comparable across rounds. Don't rewrite it mid-loop. If you think it's wrong, note it in the hand-off.

### 2. Phase 0: Foundation Audit (fix the factory before the product)
Spawn 3 parallel **read-only** auditors: (a) pipeline reproducibility, (b) docs/rules consistency, (c) media provenance and rights. Then the coordinator fixes what they find and commits one green baseline. Confirm and fix at least these known issues:
1. **Compositions aren't reproducible from the repo.** `clips/0{1,2,3}-*/hyperframes_index.html` load `./assets/*.png` and `clip_raw.mp4`, which are not committed. `assets/nb3/*/manifest.json` point at absolute paths on another machine (`/home/antigravity/...`). Sprite sheets (e.g. `NB3-03-02_portrait_puppet_sheet.jpg`) need crop/key parameters that nobody recorded. → Add `clips/<slug>/assets.json` (source file, crop box, key mode, threshold/feather, output name) and `scripts/stage_assets.py`. The script rebuilds `clips/<slug>/assets/` deterministically from `assets/nb3/` via `scripts/prep_nb3_alpha.py`, and fetches and trims the source footage, recording URL, sha256 and in/out points in `clip.json`. Make the manifest paths repo-relative.
2. **Source and tool access.** The archival sources are on `archive.org`, and some cloud environments' network policies block it. Ask the user to allow it, or fetch on a machine that can reach it. Cache raw media outside git. NB3 generation needs a Gemini API key: store it as an environment secret, never in the repo.
3. **One render entry point:** `scripts/render_episode.sh <slug> [--draft]` runs stage assets → HyperFrames render (pin and record the version; docs name `v0.10.43`) → `motion-library/ffmpeg_post.py` (optics + SFX + 2-pass −14 LUFS **with a −1 dBTP true-peak ceiling**; v1 #01 shipped clipping at 0.0 dBTP) → `scripts/qa_video.py`.
4. **QA bridge** in every composition (see §3).
5. **Docs that contradict each other or the renders:** reconcile them. Add `gauntlet` fields (`round`, `score`, `gates_passed`, `verdict`) per clip to `catalog.json`. `status: "rendered"` must not be set on an episode that fails its gates.
6. **Git weight:** before overwriting a v1 MP4, attach it to a GitHub Release `v1-archive` (`gh release create`). From then on, an MP4 lands in `renders/` only when that episode PASSES.

### 3. Deterministic Capture Harness (the video equivalent of `?qa=1`)
- Each composition exposes a paused GSAP timeline at `window.__timelines.root`. Add `window.__qa` (only under `?qa=1`):
  - `seek(t)`
  - `scenes()` → the composition's declared `SCENES` array: `[{id, start, end, world, worldType (1–6 per RETENTION doc), nouns:[...]}]`
  - `telemetry(t)` → `{sceneId, world, captionBox:{x,y,w,h}, captionFontPx, captionContrast, missingAssets:[...], consoleErrors, pageErrors}`
- Harness (Playwright, Chromium is preinstalled): **seek and screenshot, never `sleep()`**. Sample telemetry every 0.5 s. Fail on any console/page error or missing asset (`naturalWidth === 0`, failed media). Assert every caption box sits inside the safe zone **x ∈ [60, 940], y ∈ [220, 1440]** on 1080×1920, with font ≥ 64 px and contrast ≥ 4.5:1.
- SFX telemetry: from `clips/<slug>/sfx_cues.json`, report cues/sec (target 0.7–0.85) and the share of scene boundaries with a cue within ±50 ms (target ≥ 90%).
- Per round and per episode, write to `renders/qa/gauntlet/round-NN/<slug>/`:
  - `00_contact_2s.jpg`, `01_hook_strip.jpg`, `02_phone_safezone.jpg`, `03_climax_strip.jpg`, `04_loop_seam.jpg`, `telemetry.json`. Get these by running `python3 scripts/qa_video.py renders/<slug>.mp4 --words clips/<slug>/words.json --hero assets/hero-frames/<slug>.jpg --climax <sec> --out …` on the rendered MP4 (render it to a scratch path for non-passing rounds).
  - `05_scene_manifest.jpg`: one still per declared scene, from bridge seeks. Label each panel with **shot #, time range and the spoken words only**, never the builder's description of what it is meant to be.
  - Merge the bridge telemetry into `telemetry.json`.

### 4. Pre-Production per Episode (before touching HyperFrames)
Each episode builder starts from its brief in `docs/gauntlet/EPISODE_BRIEFS_01-03.md` (hypotheses, not orders), then writes:
1. **Idea spine** (top of `clips/<slug>/edit-decisions.md`, 5 lines): the one-sentence idea; the hook (what is *seen* and *heard* in the first 1.0 s); the turn; the punchline with its timestamp; the loop seam (how the last frame flows into frame 0).
2. **Edit decisions** (`edit-decisions.md`): dead-air trims (gaps > 0.45 s cut to ~0.15–0.25 s unless designed as a visual reveal, which is listed as an exception) and any cold open. **Integrity:** whole-sentence moves only, never splice inside a sentence, never separate a question from its answer, on-screen quotes verbatim. Log every change with source timestamps. Then regenerate `words.json` and `subtitles-kinetic.srt` **for the new timeline**.
3. **Shot table:** rewrite `beat-sheet.md` as one table with columns `# | start–end | words | world | worldType | noun visuals | action | camera move | transition in | SFX`. Aim for 24–30 shots, ≥ 10 distinct worlds, no world type twice in a row, and the hero world in ≤ 3 rows.
4. **Asset budget** (`nb3-asset-plan.md`): reuse `assets/nb3/<slug>/` first. Cap new NB3 generations at ≤ 12 per episode per round, with prompts logged. Fill shot count with cheap worlds (typographic color-flip slams, speaker reframes, archival inserts, procedural macro worlds). Spend NB3 on the 6–8 worlds that carry the meaning.
5. **Animatic gate:** build the composition with placeholder-quality assets where needed, produce `05_scene_manifest.jpg` plus caption telemetry, and get a fresh Blind Critic read on rubric dimensions 2–4 only. Do the full render after the animatic shows no same-room runs.

### 5. Parallel Builders with Strict File Ownership
- **Wave A: one Systems builder, lands first.** Owns `motion-library/**`, `engine/**`, and `scripts/**` except `scripts/qa_video.py`. Delivers: caption engine safe-zone/size/contrast enforcement; the `window.__qa` helper; a transition kit (whip-pan, Z-axis portal dive, paper/cellophane tear-wipe, iris slam, full-frame color-flip slam, match-cut helper), each emitting a frame-locked SFX cue entry; `stage_assets.py`; `render_episode.sh`. It publishes the API in `motion-library/README.md` before Wave B starts.
- **Wave B: three Episode builders, in parallel.** Builder *N* owns only `clips/<slug>/**` and `assets/nb3/<slug>/**`. Builders render drafts (`--draft`, 540×960) and stills only, never full masters, and never run competing full renders.
- **Coordinator** owns `catalog.json`, `roster-36.json`, `renders/**`, `docs/**`, `AGENTS.md`, `README.md`, `scripts/qa_video.py` and the single gate: stage → full renders **sequentially** → `qa_video.py` + bridge capture → commit + push. Integration-seam fixes are coordinator-only.

### 6. Fresh-Context Blind Critic (one per episode, every round)
- Spawn a **brand-new, read-only** judge per episode with zero history. Hand it ONLY: `docs/gauntlet/JUDGE_RUBRIC.md`; that round's evidence images `00`–`05`; the unmodified `telemetry.json`; and the verbatim transcript with timestamps (the new edit's `words.json`, flattened to `[t] word` lines). Never give it beat sheets, code, briefs, prior scores, builder notes or this prompt.
- The judge writes `renders/qa/gauntlet/round-NN/<slug>/judge.md` in the format the rubric specifies.
- **Pass bar, per episode:** total ≥ **85/100**, every dimension ≥ **70%**, and **all hard gates green**.

### 7. Repeat Until a Verified Pass
- Feed each episode's Top 5 defects into its builder's next wave. Episodes pass independently, and a passed episode is frozen.
- Never self-grade, cherry-pick frames, edit evidence, or loosen a gate to get a pass. If a gate is wrong for a specific moment (e.g. a designed 0.9 s pause landing on a full-screen reveal), log it as an exception in `edit-decisions.md` with the rationale. The judge sees the exception list inside `telemetry.json`.
- Commit and push after every round (code, JSON, evidence JPGs ≤ ~2 MB per episode, judge reports). MP4s go in only on PASS, and must stay < 45 MB.
- Stop when all three pass, or at `[MAX_ROUNDS — default 4]` / `[TIME_OR_TOKEN_CUTOFF — optional]`. Then push the latest green state and hand off each failing episode's open Top 5.
- Finish with a before/after table (R0 → final: judge score, dominant-world %, longest same-world run, distinct worlds, dead air, first-payoff time, true peak), the final contact sheets, and updated `catalog.json` statuses.

### 8. Integrity and Platform Rules (non-negotiable)
- **Verbatim:** on-screen quotes match `words.json` exactly. Paraphrase only inside clearly title-styled hook cards. Reorder whole sentences only, and log it.
- **Real people:** use archival footage/photos with recorded provenance. A generated likeness of a real person must be visibly stylized (engraving, collage, paint) and never presented or labeled as a genuine photograph. If a realistic generated likeness ships, set the platform's altered/synthetic-content disclosure.
- **Rights:** record source, license/permission status and in/out points for every archival clip in `clip.json`.

### Operating Window
- **Branch:** `[BRANCH_NAME]` (push after every round)
- **In scope:** #01, #02, #03, plus the Phase-0 project fixes. **Next run:** #04–#06 (same disease, measured), then the `magic-*` storyboards.
- **Stop condition:** all three episodes PASS per §6, OR the round/time cutoff.
````

---

## Running It in This Repo (Practical Notes)

- **Network:** the archival sources live on `archive.org`. If your cloud environment's allowlist blocks it, add it before Phase 0's fetch step; nothing else in the loop needs it.
- **Re-measure anytime:**
  ```bash
  python3 scripts/qa_video.py renders/01-alan-moore.mp4 --words clips/01-alan-moore/words.json --hero assets/hero-frames/01-alan-moore.jpg --climax 47 --out renders/qa/gauntlet/round-00/01-alan-moore
  ```
- **Thresholds** live at the top of `scripts/qa_video.py` (`GATES`, `WORLD_SIM`). Change them only with a calibration note: measure a known-good and a known-bad video and record both readings in the script comment.
