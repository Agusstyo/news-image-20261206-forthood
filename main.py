#!/usr/bin/env python3
"""Entry program for news-image-20261206 (Python 3, standard library only).

The entry image is the entry.png sitting beside this file. The
program validates it against the gate limits (a whole PNG or JPEG,
at most 1 MiB and 1024x1024 pixels), copies it byte-for-byte to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output) with mode 0644,
verifies the copy is identical, and prints a PASS line.
"""
import os
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024


def picture_size(data):
    """Width and height from a PNG IHDR or a JPEG frame header."""
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        width, height = struct.unpack(">II", data[16:24])
        return width, height
    if len(data) < 3 or data[0] != 0xFF or data[1] != 0xD8 or data[2] != 0xFF:
        return None
    at = 2
    while at + 9 <= len(data) and data[at] == 0xFF:
        marker = data[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height = struct.unpack(">H", data[at + 5:at + 7])[0]
            width = struct.unpack(">H", data[at + 7:at + 9])[0]
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as fh:
        data = fh.read()
    if not data:
        print("FAIL: entry.png is empty", file=sys.stderr)
        return 1
    size = picture_size(data)
    if size is None:
        print("FAIL: entry.png is neither a PNG nor a JPEG whose size can be read",
              file=sys.stderr)
        return 1
    width, height = size
    if len(data) > MAX_BYTES:
        print("FAIL: entry.png is %d bytes (max %d)" % (len(data), MAX_BYTES),
              file=sys.stderr)
        return 1
    if not (1 <= width <= MAX_DIM and 1 <= height <= MAX_DIM):
        print("FAIL: entry.png is %dx%d pixels (max %dx%d)"
              % (width, height, MAX_DIM, MAX_DIM), file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as fh:
        fh.write(data)
    os.chmod(target, 0o644)
    with open(target, "rb") as fh:
        copied = fh.read()
    if copied != data:
        print("FAIL: copied entry.png differs from the source", file=sys.stderr)
        return 1
    print("PASS: entry.png %dx%d, %d bytes, copied identical to %s"
          % (width, height, len(data), target))
    return 0


if __name__ == "__main__":
    sys.exit(main())
