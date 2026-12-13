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

GitHub has a 100 MB per-file limit, and large binaries slow down cloud agent clones.
- **Store in Git:** transcripts, word-level JSONs, `.srt`/`.vtt` subtitles, AI Studio saved JSONs, clip scripts, style guides, asset prompts, edit timelines, and `catalog.json`.
- **Store outside Git (Google Drive / local disk / cloud bucket):** raw `.mp4`/`.mp3` recordings, 8K transparent PNG assets, and final rendered `.mp4` exports. Reference them via `meta.json` or `clip.json`.
