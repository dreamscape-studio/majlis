#!/usr/bin/env python3
"""Screenshot gate for device-layers CI: fail on blank frames.

Measured defect 2026-12-31 (run 52967422604): the web job uploaded a
5,290-byte solid-grey web-home.png and stayed green because nothing
asserted on the screenshot. This gate decodes the PNG with the
standard library only (no Pillow on runners) and fails when the file
is missing/tiny, is not a PNG, or renders (nearly) one colour.

Usage: check_screenshot.py <png> [--min-colors N] [--min-bytes N]
Exit 0 = real rendered frame, 1 = blank/invalid, 2 = usage/IO error.
"""
import struct
import sys
import zlib

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def decode_rgb_rows(data: bytes):
    """Return (width, height, bytes_per_pixel, [row bytes]) for 8-bit PNGs."""
    if not data.startswith(PNG_MAGIC):
        raise ValueError("not a PNG (bad magic)")
    pos = len(PNG_MAGIC)
    width = height = bit_depth = color_type = None
    idat = bytearray()
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            width, height, bit_depth, color_type = struct.unpack(
                ">IIBB", chunk[:10])
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
        pos += 12 + length
    if width is None or not idat:
        raise ValueError("PNG missing IHDR/IDAT")
    if bit_depth != 8 or color_type not in (0, 2, 4, 6):
        raise ValueError(
            f"unsupported PNG bit_depth={bit_depth} color_type={color_type}")
    channels = {0: 1, 2: 3, 4: 2, 6: 4}[color_type]
    raw = zlib.decompress(bytes(idat))
    stride = width * channels
    rows = []
    prev = bytearray(stride)
    offset = 0
    for _ in range(height):
        ftype = raw[offset]
        offset += 1
        line = bytearray(raw[offset:offset + stride])
        offset += stride
        if ftype == 1:  # Sub
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif ftype == 2:  # Up
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:  # Average
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + (left + prev[i]) // 2) & 0xFF
        elif ftype == 4:  # Paeth
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pred) & 0xFF
        elif ftype != 0:
            raise ValueError(f"unknown PNG filter {ftype}")
        rows.append(bytes(line))
        prev = line
    return width, height, channels, rows


def distinct_colors(width, height, channels, rows, cap=4096):
    """Sampled distinct RGB colours (alpha ignored), early-exit at cap."""
    colors = set()
    step_y = max(1, height // 180)
    step_x = max(1, width // 320)
    for y in range(0, height, step_y):
        row = rows[y]
        for x in range(0, width, step_x):
            i = x * channels
            if channels >= 3:
                colors.add(row[i:i + 3])
            else:
                colors.add(row[i:i + 1])
            if len(colors) >= cap:
                return colors
    return colors


def check(path, min_colors=16, min_bytes=8000):
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) < min_bytes:
        return False, f"{path}: {len(data)} bytes < {min_bytes} (blank/truncated?)"
    try:
        width, height, channels, rows = decode_rgb_rows(data)
    except (ValueError, zlib.error, struct.error, IndexError) as exc:
        return False, f"{path}: invalid PNG: {exc}"
    colors = distinct_colors(width, height, channels, rows)
    if len(colors) < min_colors:
        return False, (
            f"{path}: {width}x{height} but only {len(colors)} distinct "
            f"sampled colours < {min_colors} (blank frame)")
    return True, (
        f"{path}: OK {width}x{height}, {len(data)} bytes, "
        f">={len(colors)} distinct sampled colours")


def main(argv):
    args = []
    min_colors, min_bytes = 16, 8000
    it = iter(argv[1:])
    for a in it:
        if a.startswith("--min-colors="):
            min_colors = int(a.split("=", 1)[1])
        elif a == "--min-colors":
            min_colors = int(next(it, "0"))
        elif a.startswith("--min-bytes="):
            min_bytes = int(a.split("=", 1)[1])
        elif a == "--min-bytes":
            min_bytes = int(next(it, "0"))
        elif not a.startswith("--"):
            args.append(a)
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        ok, msg = check(args[0], min_colors, min_bytes)
    except OSError as exc:
        print(f"FAIL {exc}")
        return 2
    print(("PASS " if ok else "FAIL ") + msg)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
