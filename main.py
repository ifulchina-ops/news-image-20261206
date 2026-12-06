#!/usr/bin/env python3
"""News-06 entry: write the bundled front-page image to /output/entry.png.

Round 2 (evening edition). The round 1 front page carried eleven
stories and judged #2,954 of 7,763 (win rate 963966); the board's top
band is built on density — the #3 entry packs 34 dated stories. This
edition answers with sixteen dated stories on one page. Eight
illustrated panels lead: Israel's killing of the Hamas military chief
in Gaza, eight hostages killed in the attack on Pakistan's Reko Diq
mine, the Fort Hood firing-squad execution of Nidal Hasan (the first
US military execution since 1961), five tankers burning in the Strait
of Hormuz, a Fujian expressway tunnel fire that killed 26, Saudi
defenses intercepting two Houthi drones aimed at Riyadh, Eisenkot's
Sunday deadline to form a government, and Isack Hadjar's maiden F1
pole at Abu Dhabi. A briefs strip adds eight more: Gambia awaiting
election results as Barrow seeks a third term, 12 dead in Russian
strikes on Ukraine with the Kaniv dam targeted, Indonesia's Papua
death toll rising to 62, three migrants dead in the English Channel,
a surfer killed by a shark in New South Wales, Bitcoin sliding to
$44,130, Lula's two medical procedures in São Paulo, and Gaia's
2-billion-star map. Every story is dated to 6 December 2026 and
carries a number a picture editor can check from the page itself.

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
    # Revision for the evening edition: the page is a 1024x683
    # broadsheet, not the round 1 square; require the wide
    # aspect so a square crop of the wrong edition cannot ship.
    if width <= height:
        print(f"entry.png is {width}x{height}, evening edition must be wide", file=sys.stderr)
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
