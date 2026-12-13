#!/usr/bin/env python3
"""Parse saved Google AI Studio (Gemini Transcribe 1) JSON exports.

Extracts word-level timestamps and writes:
  - <prefix>-words.json             Clean list of {word, start, end} (seconds)
  - <prefix>-subtitles.srt          Standard readable captions (~42 chars/line)
  - <prefix>-subtitles-kinetic.srt  Short 1-3 word captions for 60s edits
  - <prefix>-transcript.txt         Timestamped paragraph transcript

Usage:
  python3 scripts/parse_aistudio.py <input.json> --out-dir <dir> --prefix pt1
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def parse_offset(value: str | float | int) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if s.endswith("s"):
        s = s[:-1]
    return float(s)


def fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1_000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def fmt_bracket_time(seconds: float) -> str:
    total = max(0, int(seconds))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def extract_words(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Locate audioTranscription.words anywhere inside an AI Studio saved JSON."""
    words_out: list[dict[str, Any]] = []

    def walk(obj: Any) -> None:
        if isinstance(obj, dict):
            if "audioTranscription" in obj and isinstance(obj["audioTranscription"], dict):
                raw_words = obj["audioTranscription"].get("words", [])
                for w in raw_words:
                    if isinstance(w, dict) and "word" in w:
                        words_out.append(
                            {
                                "word": w["word"],
                                "start": round(parse_offset(w.get("startOffset", w.get("start", 0))), 3),
                                "end": round(parse_offset(w.get("endOffset", w.get("end", 0))), 3),
                            }
                        )
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    walk(data)
    return words_out


def build_srt(
    words: list[dict[str, Any]],
    max_words: int = 10,
    max_chars: int = 42,
    max_gap: float = 0.8,
) -> str:
    cues: list[tuple[float, float, str]] = []
    buf: list[dict[str, Any]] = []

    def flush() -> None:
        if not buf:
            return
        start = buf[0]["start"]
        end = max(buf[-1]["end"], start + 0.1)
        text = " ".join(item["word"] for item in buf)
        cues.append((start, end, text))
        buf.clear()

    for w in words:
        if buf:
            gap = w["start"] - buf[-1]["end"]
            proj_text = " ".join([*(x["word"] for x in buf), w["word"]])
            prev_ends_sentence = buf[-1]["word"].endswith((".", "?", "!"))
            if (
                gap > max_gap
                or len(buf) >= max_words
                or len(proj_text) > max_chars
                or (prev_ends_sentence and len(buf) >= max(2, max_words // 2))
            ):
                flush()
        buf.append(w)
    flush()

    lines: list[str] = []
    for idx, (start, end, text) in enumerate(cues, start=1):
        lines.append(f"{idx}\n{fmt_srt_time(start)} --> {fmt_srt_time(end)}\n{text}\n")
    return "\n".join(lines)


def build_timestamped_transcript(words: list[dict[str, Any]], block_seconds: float = 45.0) -> str:
    paragraphs: list[str] = []
    buf: list[dict[str, Any]] = []
    block_start: float | None = None

    def flush() -> None:
        nonlocal block_start
        if not buf:
            return
        ts = fmt_bracket_time(buf[0]["start"])
        text = " ".join(x["word"] for x in buf)
        paragraphs.append(f"[{ts}] {text}")
        buf.clear()
        block_start = None

    for w in words:
        if block_start is None:
            block_start = w["start"]
        buf.append(w)
        ends_sentence = w["word"].endswith((".", "?", "!"))
        if ends_sentence and (w["end"] - block_start) >= block_seconds:
            flush()
    flush()
    return "\n\n".join(paragraphs) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse AI Studio Gemini Transcribe 1 JSON.")
    parser.add_argument("input", type=Path, help="Path to saved AI Studio JSON file")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory")
    parser.add_argument("--prefix", type=str, default="transcript", help="Output filename prefix")
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding="utf-8"))
    words = extract_words(data)
    if not words:
        raise SystemExit("No audioTranscription.words found in input file.")

    args.out_dir.mkdir(parents=True, exist_ok=True)

    words_path = args.out_dir / f"{args.prefix}-words.json"
    srt_path = args.out_dir / f"{args.prefix}-subtitles.srt"
    kinetic_path = args.out_dir / f"{args.prefix}-subtitles-kinetic.srt"
    txt_path = args.out_dir / f"{args.prefix}-transcript.txt"

    words_path.write_text(json.dumps(words, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    srt_path.write_text(build_srt(words, max_words=10, max_chars=42, max_gap=0.8), encoding="utf-8")
    kinetic_path.write_text(build_srt(words, max_words=3, max_chars=18, max_gap=0.4), encoding="utf-8")
    txt_path.write_text(build_timestamped_transcript(words, block_seconds=45.0), encoding="utf-8")

    duration = words[-1]["end"]
    print(f"Parsed {len(words)} words ({fmt_bracket_time(duration)}) -> {args.out_dir}")


if __name__ == "__main__":
    main()
