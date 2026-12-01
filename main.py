#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy Art Jam.

Writes the entry image to /output/entry.png (or $OUTPUT_DIR/entry.png
when set, so it can be run locally). The artwork itself ships in this
repository as robot.png: a tiny robot buddy holding a steaming cup of
coffee, drawn for this bounty. The program validates the image before
writing it, so a bad asset can never silently become the entry.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "robot.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) of a PNG, checked from its IHDR chunk."""
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> int:
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_path = out_dir / "entry.png"

    data = SOURCE.read_bytes()
    if len(data) > MAX_BYTES:
        print(f"robot.png is {len(data)} bytes, over the 1 MiB cap", file=sys.stderr)
        return 1
    width, height = png_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"robot.png is {width}x{height}, over the 1024 cap", file=sys.stderr)
        return 1
    if width != height:
        print(f"robot.png is {width}x{height}, must be square", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, out_path)
    written = out_path.read_bytes()
    if written != data:
        print("written file differs from robot.png", file=sys.stderr)
        return 1
    digest = hashlib.sha256(written).hexdigest()
    print(f"wrote {out_path} ({width}x{height}, {len(data)} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
