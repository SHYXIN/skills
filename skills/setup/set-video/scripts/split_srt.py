#!/usr/bin/env python3
"""Split over-long SRT cues so libass captions do not overflow the frame.

edge-tts writes one cue per spoken sentence. A 30+ CJK character cue overflows
splice's default caption size (1280x720 tested: ~18 chars fit, 34 overflow;
9:16 is tighter). This script splits each cue at punctuation (or hard-wraps a
single long segment) and distributes the cue's time span by character count.
Stdlib only; works on Windows / macOS / Linux.

Usage:
  python split_srt.py narration.srt narration.fixed.srt --max-chars 18
  python split_srt.py narration.srt --max-chars 12 > narration.fixed.srt
"""

import argparse
import re
import sys
from pathlib import Path

TIME_RE = re.compile(
    r"(\d\d):(\d\d):(\d\d)[,.](\d\d\d)\s*-->\s*(\d\d):(\d\d):(\d\d)[,.](\d\d\d)"
)
PUNCT = "，。！？；：、,.!?;:"


def parse_ms(h, m, s, ms):
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def fmt_ms(t):
    t = max(0, int(round(t)))
    ms = t % 1000
    t //= 1000
    s = t % 60
    t //= 60
    m = t % 60
    h = t // 60
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def split_segments(text):
    """Break text after punctuation, keeping the punctuation attached."""
    segs = []
    cur = ""
    for ch in text:
        cur += ch
        if ch in PUNCT:
            segs.append(cur.strip())
            cur = ""
    if cur.strip():
        segs.append(cur.strip())
    return [s for s in segs if s]


def chunk_segments(segs, max_chars):
    chunks = []
    cur = ""
    for seg in segs:
        if len(cur) + len(seg) <= max_chars:
            cur += seg
            continue
        if cur:
            chunks.append(cur)
            cur = ""
        rest = seg
        while len(rest) > max_chars:
            cut = rest.rfind(" ", 0, max_chars + 1)
            if cut <= 0:
                cut = max_chars
            tail = rest[cut:].strip()
            while cut > 1 and tail and all(ch in PUNCT for ch in tail):
                cut -= 1
                tail = rest[cut:].strip()
            chunks.append(rest[:cut].strip())
            rest = rest[cut:].strip()
        cur = rest
    if cur:
        chunks.append(cur)
    return [c for c in chunks if c]


def parse_srt(raw):
    raw = raw.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = [line for line in block.split("\n") if line.strip()]
        if len(lines) < 2:
            continue
        time_idx = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if time_idx is None:
            continue
        match = TIME_RE.search(lines[time_idx])
        if not match:
            continue
        start = parse_ms(*match.groups()[:4])
        end = parse_ms(*match.groups()[4:8])
        text = re.sub(r"\s+", " ", " ".join(lines[time_idx + 1:])).strip()
        if text:
            cues.append((start, end, text))
    return cues


def reflow(cues, max_chars):
    out = []
    for start, end, text in cues:
        chunks = chunk_segments(split_segments(text), max_chars)
        total = sum(len(c) for c in chunks) or 1
        elapsed = 0
        t = start
        for i, chunk in enumerate(chunks):
            elapsed += len(chunk)
            if i == len(chunks) - 1:
                ce = end
            else:
                ce = start + (end - start) * elapsed / total
            ce = max(int(round(ce)), t + 1)
            out.append((t, ce, chunk))
            t = ce
    return out


def to_srt(cues):
    blocks = []
    for i, (start, end, text) in enumerate(cues, 1):
        blocks.append(f"{i}\n{fmt_ms(start)} --> {fmt_ms(end)}\n{text}")
    return "\n\n".join(blocks) + "\n"


def main():
    parser = argparse.ArgumentParser(
        description="Split over-long SRT cues for splice/libass captions."
    )
    parser.add_argument("input", help="input SRT (e.g. from edge-tts)")
    parser.add_argument("output", nargs="?", help="output SRT; omit for stdout")
    parser.add_argument(
        "--max-chars",
        type=int,
        default=18,
        help="max characters per cue (default 18; use 10-12 for 9:16)",
    )
    args = parser.parse_args()
    if args.max_chars < 4:
        parser.error("--max-chars must be >= 4")
    raw = Path(args.input).read_text(encoding="utf-8-sig")
    cues = parse_srt(raw)
    if not cues:
        print(f"no cues parsed from {args.input}", file=sys.stderr)
        return 2
    result = to_srt(reflow(cues, args.max_chars))
    if args.output:
        Path(args.output).write_text(result, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
