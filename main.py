#!/usr/bin/env python3
"""News-06 entry: write the bundled front-page image to /output/entry.png.

The image sums up Sunday 6 December 2026 world news on one 1024x1024
front page. Six illustrated cards lead: the Fort Hood firing-squad
execution of Nidal Hasan (the first US military firing-squad execution
since 1945), eight hostages killed in the attack on Pakistan's Reko Diq
mine, a Fujian expressway tunnel fire that killed 26, Houthi threats
against Riyadh answered by the Saudi-led coalition, Mike Waltz picked
as White House press secretary, and Isack Hadjar's maiden F1 pole at
Abu Dhabi. A briefs strip adds Gambia awaiting election results,
Beirut's fifth day of protests, Nvidia's delayed quarterly filing,
Brentford holding Man City 1-1, and Indonesia's $194B investment
pipeline pitched in Bali.

This program uses only the Python standard library: it validates the
bundled PNG (magic bytes, size cap, IHDR dimensions) and copies it byte
for byte to /output/entry.png, so every harness run writes identical
bytes.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_DIM = 1024


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from the IHDR chunk (bytes 16-24)."""
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> int:
    with open(SRC, "rb") as f:
        data = f.read()
    if not data.startswith(PNG_MAGIC):
        print("entry.png is not a PNG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print("entry.png exceeds 1 MiB", file=sys.stderr)
        return 1
    try:
        width, height = png_dimensions(data)
    except ValueError as exc:
        print(f"entry.png header invalid: {exc}", file=sys.stderr)
        return 1
    if width > MAX_DIM or height > MAX_DIM:
        print(f"entry.png is {width}x{height}, over 1024x1024", file=sys.stderr)
        return 1
    if width == 0 or height == 0:
        print("entry.png has a zero dimension", file=sys.stderr)
        return 1
    # Truncation guard: a complete PNG ends with the IEND chunk; reject
    # a bundled image cut short before it can grade as a corrupt entry.
    if not data.endswith(b"IEND\xaeB`\x82"):
        print("entry.png is truncated (no IEND chunk)", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    with open(DST, "wb") as f:
        f.write(data)
    # Determinism guard: re-read the written file and require an exact
    # byte match, so a truncated write fails loudly instead of grading
    # a corrupt image.
    with open(DST, "rb") as f:
        written = f.read()
    if written != data:
        print("written output differs from bundled entry.png", file=sys.stderr)
        return 1
    print(f"wrote {DST} ({len(data)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
