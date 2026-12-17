#!/usr/bin/env python3
"""Sofa Fluff Denial - entry writer.

Reads the bundled sofa.jpg (1024x1024 JPEG) beside this file, verifies its
JPEG framing and size, and writes it as entry.png into the output directory
named by MAKEFUN_OUTPUT_DIR (falling back to /output).
"""

import hashlib
import os
import struct
import sys

MAX_BYTES = 1048576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def jpeg_dimensions(data):
    """Return (width, height) parsed from the first SOF marker, or None."""
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        # Standalone markers carry no length field.
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7 or marker == 0x01:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if length < 2 or pos + 2 + length > len(data):
            return None
        # SOF0/SOF1/SOF2 hold precision(1), height(2), width(2).
        if marker in (0xC0, 0xC1, 0xC2):
            if length < 7:
                return None
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xDA:  # start of scan: no SOF found before image data
            return None
        pos += 2 + length
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "sofa.jpg")
    with open(source, "rb") as handle:
        data = handle.read()

    if not data:
        sys.exit("sofa.jpg is empty")
    if len(data) > MAX_BYTES:
        sys.exit("sofa.jpg is %d bytes, over the %d byte limit" % (len(data), MAX_BYTES))
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        sys.exit("sofa.jpg is missing JPEG SOI/EOI framing")
    dims = jpeg_dimensions(data)
    if dims is None:
        sys.exit("could not parse JPEG dimensions from sofa.jpg")
    width, height = dims
    if width <= 0 or height <= 0:
        sys.exit("sofa.jpg has invalid dimensions %dx%d: width and height "
                 "must both be positive" % (width, height))
    if width != height:
        sys.exit("sofa.jpg is %dx%d, expected a square %dx%d image: "
                 "width must equal height"
                 % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))
    if width != EXPECTED_WIDTH:
        sys.exit("sofa.jpg width is %d px, expected exactly %d px "
                 "(full dimensions %dx%d, expected %dx%d)"
                 % (width, EXPECTED_WIDTH, width, height,
                    EXPECTED_WIDTH, EXPECTED_HEIGHT))
    if height != EXPECTED_HEIGHT:
        sys.exit("sofa.jpg height is %d px, expected exactly %d px "
                 "(full dimensions %dx%d, expected %dx%d)"
                 % (height, EXPECTED_HEIGHT, width, height,
                    EXPECTED_WIDTH, EXPECTED_HEIGHT))
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        sys.exit("sofa.jpg is %dx%d, expected exactly %dx%d"
                 % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as handle:
        handle.write(data)
    os.chmod(out_path, 0o644)

    with open(out_path, "rb") as handle:
        written = handle.read()
    digest = hashlib.sha256(data).hexdigest()
    if hashlib.sha256(written).hexdigest() != digest:
        sys.exit("read-back verification failed for %s" % out_path)

    print("wrote %s" % out_path)
    print("size: %d bytes (limit %d)" % (len(data), MAX_BYTES))
    print("dimensions: %dx%d" % (width, height))
    print("sha256: %s" % digest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
