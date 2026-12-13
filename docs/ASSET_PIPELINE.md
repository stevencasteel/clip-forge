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

## 2. High-Res Visual Assets (Nano Banana 3 via AI Studio)

For photorealistic cutouts, surreal objects, and collage layers:
- **Tool:** **Nano Banana 3** in Google AI Studio (accessible by local/browser-equipped agents via Chrome).
- **Target output:** **Transparent PNGs up to 8K resolution** with clean edges, realistic lighting, and tactile materials so they composite naturally around real footage of the speaker.
- **Prompting convention:** Save all prompts in `clips/<clip-slug>/asset-prompts.md` with:
  - Asset filename (e.g., `01-glowing-mushroom-cutout.png`)
  - Timestamp range where it appears
  - Exact Nano Banana 3 prompt (specifying photorealism, lighting direction to match speaker footage, and transparent background)
  - Intended animation (e.g., 3D parallax float, speed-ramp zoom, morph/collage pop-in)

---

## 3. Binary Media Storage Policy

- **In Git:** JSONs, `.srt`, `.vtt`, `.txt`, `.md`, Python/FFmpeg/Remotion scripts, `catalog.json`.
- **Out of Git (`.gitignore`d):** Raw `.mp4`/`.mp3`/`.wav`, 8K `.png` layers, and rendered exports. Keep these in Google Drive or local `media/` / `assets_raw/` folders and record their source URL or Drive reference in `meta.json` / `clip.json`.
