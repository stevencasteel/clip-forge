# clip-forge

Agent-driven short-form video clipping, transcription, and mixed-media production studio by **@stevencasteel** (YouTube Shorts, TikTok, X).

## Vision

Turn iconic talks, interviews, and deep-dive ideas into original, high-impact **~60-second videos** that blend real archival footage with photorealistic generated cutouts, animated collages, and modern flashy editing styles.

- **Starting point:** Terence McKenna talks & interviews
- **Expansion:** Exploring the broader web of thinkers, books, and philosophies referenced in those talks (Carl Jung, William Blake, John Dee, Marshall McLuhan, Alfred North Whitehead, Philip K. Dick, Aldous Huxley, and beyond)

## Repository Layout

```text
clip-forge/
├── README.md                 # Project overview & quickstart
├── AGENTS.md                 # Operating playbook for AI agents across cloud & local sessions
├── catalog.json              # Master machine-readable index of all sources and clips
├── docs/
│   ├── STYLE_GUIDE.md        # Visual & editing style taxonomy + hybrid aesthetic direction
│   └── ASSET_PIPELINE.md     # Transcription, Nano Banana 3 (8K transparent PNGs), & media storage workflow
├── vocab/
│   └── terence-mckenna.txt   # Custom vocabulary list for Gemini Transcribe 1 (one term/line, no commas)
├── scripts/
│   └── parse_aistudio.py     # Parses saved AI Studio JSON -> words.json, .srt, kinetic .srt, timestamped .txt
├── sources/
│   └── <source-slug>/
│       ├── meta.json         # Source metadata, URLs, speakers, parts, media storage pointers
│       ├── raw/              # Saved AI Studio JSON exports (source of truth for word timestamps)
│       ├── *-words.json      # Clean word-level timestamp array
│       ├── *-subtitles.srt   # Standard readable captions
│       ├── *-subtitles-kinetic.srt  # 1–3 word punchy captions for short-form edits
│       └── *-transcript.txt  # Timestamped readable transcript
└── clips/
    └── <clip-slug>/          # Individual ~60s clip specs, beat sheets, asset prompts, & render scripts
```

## Quickstart

### Parse a saved AI Studio Transcribe JSON export
```bash
python3 scripts/parse_aistudio.py \
  sources/mckenna-last-interview-1999/raw/pt1-aistudio.json \
  --out-dir sources/mckenna-last-interview-1999 \
  --prefix pt1
```

## Media Storage Policy

GitHub has a 100 MB per-file limit, and large binaries slow down cloud agent clones. (See `AGENTS.md` §3 — this is the single source of truth.)
- **Store in Git:** transcripts, word-level JSONs, `.srt`/`.vtt` subtitles, AI Studio saved JSONs, clip scripts, style guides, asset prompts, edit timelines, `catalog.json`, verified hero frames (`assets/hero-frames/`), verified NB3 plates (`assets/nb3/<slug>/`), **QA-passing** `1080×1920` delivery renders under 45 MB (`renders/`), and QA evidence (`renders/qa/`).
- **Store outside Git:** raw downloaded source `.mp4`/`.wav`, intermediate frame sequences, and `> 50 MB` archival masters (attach those to GitHub Releases).

## Quality Gate & Gauntlet Loop

- `scripts/qa_video.py` — measures a finished render the way a viewer experiences it (world-switch cadence, dominant-world share, dead air, loudness/true peak, phone-scale safe zones) and writes the evidence pack a judge reviews.
- `docs/GAUNTLET_LOOP.md` — the adversarial builder ⇄ Blind Critic loop used to rebuild Episodes #01–#03 (and next #04–#06) to a verified bar. Round-0 baseline lives in `renders/qa/gauntlet/round-00/`.
