"""Tiny Robot Coffee Buddy — make.fun art jam entry (pure stdlib).

Renders a cute tiny robot buddy holding a cup of coffee as a square
1024x1024 PNG (well under 1 MiB) to ``$OUTPUT_DIR/entry.png``
(default ``/output``). Pure-stdlib: only math/os/struct/zlib — no Pillow,
no third-party packages, no network.

Fully deterministic: no randomness, no timestamps — two runs write
byte-identical PNGs.

Structure:
    - ``Config``        canvas size, palette, output dir (all constants)
    - raster helpers    span/ellipse/rrect/disc/arc/curve/rect (2x
                        supersampled software rasterizer)
    - ``draw()``        the 8 back-to-front layers
    - ``png_bytes()``   downsample 2x -> 1024 and encode a deterministic PNG

Layer order in ``draw()`` (later layers sit on top):
    1. backdrop  ->  2. feet/shadow  ->  3. body  ->  4. arms
    5. head      ->  6. steam        ->  7. mug   ->  8. hands
"""

import math
import os
import struct
import zlib


class Config:
    """All tunable constants in one place; drawing code reads from here."""

    S = 1024                     # canvas size (square)
    SS = 2                       # supersample factor
    OUT_DIR = os.environ.get("OUTPUT_DIR", "/output")

    # palette
    BG = (0x2b, 0x23, 0x40)          # cozy warm-night backdrop
    FLOOR = (0x3a, 0x2f, 0x52)
    FLOOR_EDGE = (0x4a, 0x3d, 0x68)
    BODY = (0x9d, 0xb8, 0xd8)
    BODY_LIGHT = (0xb9, 0xd0, 0xea)
    FACE = (0xc9, 0xdc, 0xf2)
    LIMB = (0x7d, 0x97, 0xb8)
    HAND = (0x8f, 0xa8, 0xc8)
    OUTLINE = (0x4c, 0x5f, 0x80)
    DARK = (0x2e, 0x25, 0x44)
    EYE = (0x33, 0x3a, 0x55)
    EYE_RIM = (0x22, 0x27, 0x3d)
    WHITE = (0xf5, 0xf2, 0xff)
    EYE_SOFT = (0x88, 0x92, 0xb8)
    BLUSH = (0xf0, 0xb4, 0xc0)
    HEART = (0xf2, 0xa2, 0xa2)
    HEART_RIM = (0xc9, 0x6a, 0x6a)
    GOLD = (0xff, 0xd9, 0x8a)
    GOLD_RIM = (0xd9, 0xa5, 0x52)
    GOLD_HI = (0xff, 0xf3, 0xd6)
    STEAM = (0xcf, 0xc4, 0xee)
    MUG = (0xf2, 0xe9, 0xda)
    MUG_RIM = (0x5a, 0x46, 0x32)
    COFFEE = (0x6f, 0x4a, 0x2a)
    CREMA = (0x8a, 0x5a, 0x33)


C = Config.S * Config.SS
ROW = C * 3
canvas = [bytearray(bytes(Config.BG) * C) for _ in range(C)]


# ------------------------------------------------------- raster primitives
def _clip(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def span(y, x0, x1, col):
    """Fill one supersampled row span [x0, x1) with a solid colour."""
    if y < 0 or y >= C:
        return
    x0 = int(x0 + 0.5)
    x1 = int(x1 + 0.5)
    x0 = _clip(x0, 0, C)
    x1 = _clip(x1, 0, C)
    if x1 <= x0:
        return
    canvas[y][x0 * 3:x1 * 3] = bytes(col) * (x1 - x0)


def ellipse(cx, cy, rx, ry, col, ring=None, width=0):
    """Filled ellipse; with ``ring`` an outline of ``width`` is drawn first."""
    if ring is not None:
        ellipse(cx, cy, rx, ry, ring)
        ellipse(cx, cy, max(0.0, rx - width), max(0.0, ry - width), col)
        return
    y0 = int((cy - ry) * Config.SS) - 1
    y1 = int((cy + ry) * Config.SS) + 2
    for py in range(max(0, y0), min(C, y1)):
        dy = (py + 0.5) / Config.SS - cy
        if abs(dy) > ry:
            continue
        q = 1.0 - (dy / ry) ** 2
        if q <= 0:
            continue
        hx = rx * math.sqrt(q)
        span(py, (cx - hx) * Config.SS, (cx + hx) * Config.SS, col)


def rrect(x0, y0, x1, y1, r, col, ring=None, width=0):
    """Filled rounded rectangle (optionally with an outline ring)."""
    if ring is not None:
        rrect(x0, y0, x1, y1, r, ring)
        rrect(x0 + width, y0 + width, x1 - width, y1 - width,
              max(0.0, r - width), col)
        return
    y0i = int(y0 * Config.SS) - 1
    y1i = int(y1 * Config.SS) + 2
    for py in range(max(0, y0i), min(C, y1i)):
        y = (py + 0.5) / Config.SS
        if y < y0 or y > y1:
            continue
        if y < y0 + r:
            dy = (y0 + r) - y
            dx = r - math.sqrt(max(0.0, r * r - dy * dy))
        elif y > y1 - r:
            dy = y - (y1 - r)
            dx = r - math.sqrt(max(0.0, r * r - dy * dy))
        else:
            dx = 0.0
        span(py, (x0 + dx) * Config.SS, (x1 - dx) * Config.SS, col)


def disc(cx, cy, rad, col):
    """Filled circle."""
    ellipse(cx, cy, rad, rad, col)


def arc(cx, cy, rx, ry, a0, a1, width, col):
    """Stroked elliptical arc from a0 to a1 degrees (stamp of discs)."""
    rad = width / 2.0
    steps = max(8, int(abs(a1 - a0) / 1.2))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        disc(cx + rx * math.cos(a), cy + ry * math.sin(a), rad, col)


def curve(pts, width, col):
    """Stroked polyline through ``pts`` (dense disc stamping)."""
    rad = width / 2.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        d = math.hypot(bx - ax, by - ay)
        n = max(1, int(d / (width / 4.0)))
        for i in range(n + 1):
            t = i / n
            disc(ax + (bx - ax) * t, ay + (by - ay) * t, rad, col)


def rect(x0, y0, x1, y1, col):
    """Filled axis-aligned rectangle."""
    for py in range(int(y0 * Config.SS), int(y1 * Config.SS)):
        span(py, x0 * Config.SS, x1 * Config.SS, col)


# ------------------------------------------------------------- draw layers
def draw():
    """Render the robot in strict back-to-front layer order."""
    conf = Config

    # layer 1: backdrop (flat) + horizontal floor band
    rect(0, 840, conf.S, conf.S, conf.FLOOR)
    rect(0, 840, conf.S, 852, conf.FLOOR_EDGE)

    # layer 2: feet + soft shadow
    ellipse(428, 846, 60, 34, conf.LIMB, ring=conf.OUTLINE, width=7)
    ellipse(596, 846, 60, 34, conf.LIMB, ring=conf.OUTLINE, width=7)
    ellipse(512, 890, 252, 28, conf.DARK)

    # layer 3: chibi torso with belly panel, heart, buttons
    rrect(330, 440, 694, 846, 90, conf.BODY, ring=conf.OUTLINE, width=10)
    rrect(368, 478, 656, 700, 60, conf.BODY_LIGHT)
    ellipse(512, 506, 20, 20, conf.HEART, ring=conf.HEART_RIM, width=5)
    ellipse(436, 628, 16, 8, conf.LIMB)
    ellipse(436, 654, 16, 8, conf.LIMB)

    # layer 4: arms reaching forward around the cup
    rrect(262, 560, 448, 680, 60, conf.BODY, ring=conf.OUTLINE, width=9)
    rrect(576, 560, 762, 680, 60, conf.BODY, ring=conf.OUTLINE, width=9)

    # layer 5: big chibi head with face plate, eyes, blush, antenna, ears
    rrect(300, 150, 724, 448, 110, conf.BODY, ring=conf.OUTLINE, width=10)
    rrect(348, 194, 676, 392, 84, conf.FACE)
    for ex in (420, 574):
        ellipse(ex, 292, 44, 44, conf.EYE, ring=conf.EYE_RIM, width=6)
        ellipse(ex - 8, 278, 14, 14, conf.WHITE)
        ellipse(ex + 17, 319, 9, 9, conf.EYE_SOFT)
    ellipse(377, 342, 27, 18, conf.BLUSH)
    ellipse(647, 342, 27, 18, conf.BLUSH)
    arc(512, 338, 54, 38, 15, 165, 12, conf.EYE)
    curve([(512, 150), (512, 98)], 12, conf.OUTLINE)   # antenna stem
    ellipse(512, 86, 22, 22, conf.GOLD, ring=conf.GOLD_RIM, width=6)
    ellipse(506, 80, 6, 6, conf.GOLD_HI)
    rrect(250, 260, 294, 340, 14, conf.LIMB, ring=conf.OUTLINE, width=6)  # ears
    rrect(702, 260, 746, 340, 14, conf.LIMB, ring=conf.OUTLINE, width=6)

    # layer 6: steam curls rising from the cup
    for sx, phase in ((468, 0.0), (512, 1.6), (556, 3.1)):
        pts = []
        for t in range(0, 51, 4):
            pts.append((sx + math.sin(phase + t / 8.0) * 16, 560 - t * 2.0))
        curve(pts, 9, conf.STEAM)

    # layer 7: mug — handle first so its tips tuck behind the mug wall
    arc(660, 646, 60, 66, -80, 120, 26, conf.MUG_RIM)
    arc(660, 646, 60, 66, -80, 120, 12, conf.MUG)
    rrect(404, 548, 620, 740, 36, conf.MUG, ring=conf.MUG_RIM, width=8)
    ellipse(512, 563, 92, 23, conf.COFFEE, ring=conf.MUG_RIM, width=6)
    ellipse(512, 561, 74, 13, conf.CREMA)

    # layer 8: stubby hands gripping the cup sides (topmost)
    ellipse(402, 630, 34, 34, conf.HAND, ring=conf.OUTLINE, width=7)
    ellipse(622, 630, 34, 34, conf.HAND, ring=conf.OUTLINE, width=7)


# ------------------------------------------------------------ PNG encoding
def downsample():
    """Average the 2x supersampled canvas down to S x S RGB rows."""
    rows = []
    for y in range(Config.S):
        a = canvas[y * Config.SS]
        b = canvas[y * Config.SS + 1]
        row = bytearray(Config.S * 3)
        for x in range(Config.S):
            i = x * 6
            j = x * 3
            row[j] = (a[i] + a[i + 3] + b[i] + b[i + 3]) >> 2
            row[j + 1] = (a[i + 1] + a[i + 4] + b[i + 1] + b[i + 4]) >> 2
            row[j + 2] = (a[i + 2] + a[i + 5] + b[i + 2] + b[i + 5]) >> 2
        rows.append(b"\x00" + bytes(row))
    return b"".join(rows)


def png_bytes():
    """Encode the finished image as a deterministic PNG byte string."""

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", Config.S, Config.S, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(downsample(), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    os.makedirs(Config.OUT_DIR, exist_ok=True)
    with open(os.path.join(Config.OUT_DIR, "entry.png"), "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
