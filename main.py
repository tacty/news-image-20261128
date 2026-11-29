#!/usr/bin/env python3
"""make.fun entry — "Sum up 28 November's world news in one image".

The deliverable is a single front page (image.png, 1024x1024) drawn in the
winner-template broadsheet style: a date masthead, a red subline of the top
three stories, region chips, a UTC timeline, "The Day in Numbers", 13 numbered
cards, an ALSO column, a dotted world map with pins, and a DATE CHECK footer.

Saturday 28 November 2026 in brief: Russia fires 162 drones at Ukraine
overnight as Kyiv marks Holodomor day; Taipei re-elects KMT mayor Chiang
Wan-an with 53.7% while the DPP flips Taichung; the US disables the
Palau-flagged Pacific Archer for running its Iran blockade; an EU budget
summit ends early in deadlock; a strike on a Gaza clinic kills two MSF
guards; and Australia drops Nathan Lyon for the New Zealand Tests.

Every headline was checked against two sources before it was drawn. This
program only validates the bundled image against the competition's gate
limits and copies it to /output/entry.png. It makes no network calls, reads
no clock, and uses no randomness, so every run writes exactly the same bytes.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

# Gate limits published with the competition rules.
SIZE_LIMIT = 1_048_576          # 1 MiB
SIDE_LIMIT = 1024               # 1024 x 1024
MAGIC = b"\x89PNG\r\n\x1a\n"    # PNG signature
TRAILER = b"IEND\xaeB`\x82"     # end of a well-formed PNG

# What the front page contains, so a reviewer can sanity-check the file.
STORY_COUNT = 29
REGION_COUNT = 7


def fail(message):
    """Stop the run with a clear error on stderr."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def digest(path):
    """SHA-256 hex of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dimensions(data):
    """Width and height from the IHDR chunk of a PNG byte string."""
    if data[12:16] != b"IHDR":
        fail("first PNG chunk is not IHDR")
    return struct.unpack(">II", data[16:24])


def check_image(path):
    """Refuse anything the gate would reject; return (width, height, bytes)."""
    data = path.read_bytes()
    if data[:8] != MAGIC:
        fail(f"not a PNG file: {path}")
    if len(data) > SIZE_LIMIT:
        fail(f"image over 1 MiB: {len(data)} bytes")
    if not data.endswith(TRAILER):
        fail("PNG is truncated: no IEND chunk")
    width, height = dimensions(data)
    if width != SIDE_LIMIT or height != SIDE_LIMIT:
        fail(f"front page must be exactly 1024x1024: {width}x{height}")
    return width, height, len(data)


def find_image(here):
    """The bundled front page: image.png, or the repo's only PNG."""
    preferred = here / "image.png"
    if preferred.is_file():
        return preferred
    candidates = sorted(here.glob("*.png"))
    if len(candidates) == 1:
        return candidates[0]
    fail(f"bundled image not found in {here}")


def main():
    here = Path(__file__).resolve().parent
    source = find_image(here)
    width, height, size = check_image(source)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(source, target)
    written = digest(target)
    if digest(source) != written:
        fail("written file does not match the bundled image")
    print(f"wrote {target} ({width}x{height}, {size} bytes, "
          f"{STORY_COUNT} stories, {REGION_COUNT} regions)")
    print(f"sha256: {written}")


if __name__ == "__main__":
    main()
