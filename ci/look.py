#!/usr/bin/env python3
"""Checks that a screenshot of pdbv shows a molecule and plots, not empty areas.

    look.py PICTURE.png

It counts the colours in the middle, where the molecule is, and on the right, where the plots are.
"""
import struct
import sys
import zlib


def read_png(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG file"
    at, packed = 8, b""
    while at < len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + size]
        if kind == b"IHDR":
            w, h, bits, color, _, _, interlaced = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            packed += body
        at += size + 12
    assert bits == 8 and color in (2, 6) and not interlaced, "another kind of PNG file"
    n = 3 if color == 2 else 4
    raw, stride, rows, last = zlib.decompress(packed), w * n, [], bytearray(w * n)
    for y in range(h):
        kind = raw[y * (stride + 1)]
        row = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        if kind:
            for i in range(stride):
                a = row[i - n] if i >= n else 0
                b = last[i]
                c = last[i - n] if i >= n else 0
                if kind == 1:
                    guess = a
                elif kind == 2:
                    guess = b
                elif kind == 3:
                    guess = (a + b) // 2
                else:
                    p = a + b - c
                    guess = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
                row[i] = (row[i] + guess) & 255
        rows.append(row)
        last = row
    return w, h, n, rows


def main():
    w, h, n, rows = read_png(sys.argv[1])
    good = True
    for name, left, right in (("molecule", 0.3, 0.7), ("plots", 0.75, 0.98)):
        seen = {}
        for y in range(h // 5, h * 4 // 5):
            for x in range(int(w * left), int(w * right)):
                c = bytes(rows[y][x * n:x * n + 3])
                seen[c] = seen.get(c, 0) + 1
        part = 1 - max(seen.values()) / sum(seen.values())
        ok = len(seen) >= 100 and part >= 0.01
        good = good and ok
        print(f"{name}: {len(seen)} colours, {part:.1%} not background: {'ok' if ok else 'TOO EMPTY'}")
    sys.exit(0 if good else 1)


main()
