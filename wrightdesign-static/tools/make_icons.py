#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate the raster brand assets (apple-touch-icon.png, og-image.png) from the
same geometry as favicon.svg, using nothing but the standard library.

Run from the project root:  python3 tools/make_icons.py

These are placeholders in the sense that a photograph would serve the OG image
better, but they are real, correctly-sized, on-brand files — not empty stubs.
"""

from __future__ import annotations

import pathlib
import struct
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "public_html" / "assets" / "img"

INK = (0x14, 0x14, 0x1A)
PAPER = (0xF6, 0xF4, 0xF1)
ACCENT = (0xC1, 0x45, 0x2A)

# The "W" mark, traced from favicon.svg's path in its 64x64 viewBox.
W_MARK = [
    (12, 20), (18.5, 44), (23.7, 44), (28, 30.5), (32.3, 44), (37.5, 44),
    (44, 20), (38.6, 20), (34.6, 36.2), (30.6, 20), (25.4, 20),
    (21.4, 36.2), (17.4, 20),
]
DOT_CENTRE, DOT_R = (49.0, 24.0), 4.0
SS = 3  # supersampling factor, for clean edges without a graphics library


def inside_polygon(x: float, y: float, poly) -> bool:
    """Ray-casting point-in-polygon test."""
    hit = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xint = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xint:
                hit = not hit
    return hit


def write_png(path: pathlib.Path, width: int, height: int, pixels) -> None:
    """Minimal PNG encoder: 8-bit truecolour, no alpha, filter type 0."""
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        row = pixels[y]
        for r, g, b in row:
            raw += bytes((r, g, b))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    path.write_bytes(png)


def blend(base, top, alpha: float):
    return tuple(round(b + (t - b) * alpha) for b, t in zip(base, top))


def render(width: int, height: int, mark_scale: float, mark_cx: float,
           mark_cy: float, bg, show_dot: bool, rule: bool = False):
    """Rasterise the mark centred on a flat background, with supersampling."""
    # Transform: the 64x64 mark box scaled and centred at (mark_cx, mark_cy)
    def to_mark_space(px: float, py: float):
        return ((px - mark_cx) / mark_scale + 32.0,
                (py - mark_cy) / mark_scale + 32.0)

    rows = []
    for y in range(height):
        row = []
        for x in range(width):
            cover_mark = 0
            cover_dot = 0
            for sy in range(SS):
                for sx in range(SS):
                    px = x + (sx + 0.5) / SS
                    py = y + (sy + 0.5) / SS
                    mx, my = to_mark_space(px, py)
                    if inside_polygon(mx, my, W_MARK):
                        cover_mark += 1
                    if show_dot:
                        dx, dy = mx - DOT_CENTRE[0], my - DOT_CENTRE[1]
                        if dx * dx + dy * dy <= DOT_R * DOT_R:
                            cover_dot += 1
            total = SS * SS
            colour = bg
            if rule and height - 8 <= y < height - 4:
                colour = ACCENT
            if cover_mark:
                colour = blend(colour, PAPER, cover_mark / total)
            if cover_dot:
                colour = blend(colour, ACCENT, cover_dot / total)
            row.append(colour)
        rows.append(row)
    return rows


def main() -> None:
    IMG.mkdir(parents=True, exist_ok=True)

    # Apple touch icon — 180x180, mark filling most of the tile.
    size = 180
    scale = size / 64 * 0.86
    px = render(size, size, scale, size / 2, size / 2, INK, show_dot=True)
    write_png(IMG / "apple-touch-icon.png", size, size, px)
    print("  wrote assets/img/apple-touch-icon.png (180x180)")

    # Open Graph card — 1200x630, mark left of centre with an accent rule.
    w, h = 1200, 630
    px = render(w, h, 5.6, w / 2, h / 2 - 10, INK, show_dot=True, rule=True)
    write_png(IMG / "og-image.png", w, h, px)
    print("  wrote assets/img/og-image.png (1200x630)")


if __name__ == "__main__":
    main()
