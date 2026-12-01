"""Coffee Buddy — a small robot enjoying a hot drink.

This is my make.fun art-jam entry. Everything is drawn by hand with the
Python standard library only: a tiny scanline rasterizer paints the scene
into an oversized buffer, and a small PNG writer packs the result into
``$MAKEFUN_OUTPUT_DIR/entry.png`` (falls back to ``OUTPUT_DIR`` then
``/output``). No Pillow, no numpy, no fonts, no downloads.

Determinism matters here: the program never consults the clock or a random
source, so re-running it reproduces the exact same file, bit for bit.

How the file is organised:

* palette + settings — flat dicts of every colour and dimension used
* ``Screen``         — the pixel buffer plus span/shape painting methods
* layer functions    — one function per visual layer, called in order
* ``render()``       — runs the layers and hands the buffer to the encoder
* ``encode_png()``   — box-filters 2x -> 1x and emits PNG chunks

Painting order (each layer covers parts of the previous one):
shadowed feet, torso, arms, head/face, steam, mug+handle, hands.
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------- settings
CANVAS = 1024        # final image edge, in pixels
SCALE = 2            # internal supersampling factor
SHEET = CANVAS * SCALE   # edge of the internal paint buffer

OUT_NAME = "entry.png"


def _output_dir():
    """Where the finished PNG goes. Jam runner wins, env fallbacks after."""
    for var in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        val = os.environ.get(var)
        if val:
            return val
    return "/output"


# Every colour lives in one flat dict so the palette is easy to audit.
C = {
    "wall":        (0x2b, 0x23, 0x40),
    "floor":       (0x3a, 0x2f, 0x52),
    "floor_edge":  (0x4a, 0x3d, 0x68),
    "shell":       (0x9d, 0xb8, 0xd8),
    "shell_lite":  (0xb9, 0xd0, 0xea),
    "faceplate":   (0xc9, 0xdc, 0xf2),
    "limb":        (0x7d, 0x97, 0xb8),
    "palm":        (0x8f, 0xa8, 0xc8),
    "ink":         (0x4c, 0x5f, 0x80),
    "shade":       (0x2e, 0x25, 0x44),
    "pupil":       (0x33, 0x3a, 0x55),
    "pupil_edge":  (0x22, 0x27, 0x3d),
    "paper":       (0xf5, 0xf2, 0xff),
    "pupil_soft":  (0x88, 0x92, 0xb8),
    "blush":       (0xf0, 0xb4, 0xc0),
    "heart":       (0xf2, 0xa2, 0xa2),
    "heart_edge":  (0xc9, 0x6a, 0x6a),
    "gold":        (0xff, 0xd9, 0x8a),
    "gold_edge":   (0xd9, 0xa5, 0x52),
    "gold_glint":  (0xff, 0xf3, 0xd6),
    "steam":       (0xcf, 0xc4, 0xee),
    "mug":         (0xf2, 0xe9, 0xda),
    "mug_edge":    (0x5a, 0x46, 0x32),
    "brew":        (0x6f, 0x4a, 0x2a),
    "crema":       (0x8a, 0x5a, 0x33),
}


def _bound(v, lo, hi):
    """Clamp v into [lo, hi]."""
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


class Screen:
    """A row-major RGB byte buffer with scanline shape painting.

    Coordinates are given in final-image units (1024 space); the class
    multiplies by ``SCALE`` internally. Shapes are painted as horizontal
    runs, one run per buffer row, which keeps the whole thing fast enough
    and gives free 2x anti-aliasing when the buffer is averaged down.
    """

    def __init__(self, fill):
        self.px = [bytearray(bytes(fill) * SHEET) for _ in range(SHEET)]

    def run(self, buf_y, x_start, x_stop, color):
        """Solid horizontal run on buffer row buf_y, in buffer x units."""
        if not 0 <= buf_y < SHEET:
            return
        a = _bound(int(x_start + 0.5), 0, SHEET)
        b = _bound(int(x_stop + 0.5), 0, SHEET)
        if b > a:
            self.px[buf_y][a * 3:b * 3] = bytes(color) * (b - a)

    def _rows(self, top, bottom):
        """Buffer row range covering final-image y span (top, bottom)."""
        lo = max(0, int(top * SCALE) - 1)
        hi = min(SHEET, int(bottom * SCALE) + 2)
        return lo, hi

    def oval(self, cx, cy, rx, ry, color, edge=None, edge_w=0):
        """Filled ellipse; with ``edge`` an outlined ellipse is painted."""
        if edge is not None:
            self.oval(cx, cy, rx, ry, edge)
            self.oval(cx, cy, max(0.0, rx - edge_w), max(0.0, ry - edge_w),
                      color)
            return
        lo, _ = self._rows(cy - ry, cy + ry)
        for by in range(lo, min(SHEET, int((cy + ry) * SCALE) + 2)):
            dy = (by + 0.5) / SCALE - cy
            if abs(dy) >= ry:
                continue
            half = rx * math.sqrt(1.0 - (dy / ry) ** 2)
            self.run(by, (cx - half) * SCALE, (cx + half) * SCALE, color)

    def slab(self, x0, y0, x1, y1, color):
        """Axis-aligned rectangle in final-image coordinates."""
        for by in range(int(y0 * SCALE), int(y1 * SCALE)):
            self.run(by, x0 * SCALE, x1 * SCALE, color)

    def rounded(self, x0, y0, x1, y1, rad, color, edge=None, edge_w=0):
        """Filled rounded rectangle, optionally with an outline first."""
        if edge is not None:
            self.rounded(x0, y0, x1, y1, rad, edge)
            self.rounded(x0 + edge_w, y0 + edge_w, x1 - edge_w, y1 - edge_w,
                         max(0.0, rad - edge_w), color)
            return
        for by in range(max(0, int(y0 * SCALE) - 1),
                        min(SHEET, int(y1 * SCALE) + 2)):
            y = (by + 0.5) / SCALE
            if not y0 <= y <= y1:
                continue
            if y < y0 + rad:
                off = (y0 + rad) - y
            elif y > y1 - rad:
                off = y - (y1 - rad)
            else:
                off = 0.0
            inset = rad - math.sqrt(max(0.0, rad * rad - off * off))
            self.run(by, (x0 + inset) * SCALE, (x1 - inset) * SCALE, color)

    def dot(self, cx, cy, r, color):
        """Filled circle."""
        self.oval(cx, cy, r, r, color)

    def stroke_arc(self, cx, cy, rx, ry, deg_from, deg_to, thick, color):
        """Elliptical arc stroked by stamping overlapping dots."""
        half = thick / 2.0
        stamps = max(8, int(abs(deg_to - deg_from) / 1.2))
        for i in range(stamps + 1):
            ang = math.radians(deg_from + (deg_to - deg_from) * i / stamps)
            self.dot(cx + rx * math.cos(ang), cy + ry * math.sin(ang),
                     half, color)

    def stroke_path(self, points, thick, color):
        """Polyline stroked by stamping dots densely along each segment."""
        half = thick / 2.0
        for (xa, ya), (xb, yb) in zip(points, points[1:]):
            seg = math.hypot(xb - xa, yb - ya)
            steps = max(1, int(seg / (thick / 4.0)))
            for k in range(steps + 1):
                f = k / steps
                self.dot(xa + (xb - xa) * f, ya + (yb - ya) * f, half, color)


# ------------------------------------------------------------------ layers
def layer_ground(s):
    """Wall stays as the buffer fill; add the floor band and its lip."""
    s.slab(0, 840, CANVAS, CANVAS, C["floor"])
    s.slab(0, 840, CANVAS, 852, C["floor_edge"])


def layer_feet(s):
    """Two boots plus the soft shadow pooling under the robot."""
    s.oval(428, 846, 60, 34, C["limb"], edge=C["ink"], edge_w=7)
    s.oval(596, 846, 60, 34, C["limb"], edge=C["ink"], edge_w=7)
    s.oval(512, 890, 252, 28, C["shade"])


def layer_torso(s):
    """Chibi body: shell, belly plate, chest heart, vent slits."""
    s.rounded(330, 440, 694, 846, 90, C["shell"], edge=C["ink"], edge_w=10)
    s.rounded(368, 478, 656, 700, 60, C["shell_lite"])
    s.oval(512, 506, 20, 20, C["heart"], edge=C["heart_edge"], edge_w=5)
    s.oval(436, 628, 16, 8, C["limb"])
    s.oval(436, 654, 16, 8, C["limb"])


def layer_arms(s):
    """Both arms curl forward from the shoulders to cradle the cup."""
    s.rounded(262, 560, 448, 680, 60, C["shell"], edge=C["ink"], edge_w=9)
    s.rounded(576, 560, 762, 680, 60, C["shell"], edge=C["ink"], edge_w=9)


def _eye(s, ex):
    """One big glossy eye: dark pupil, rim, two highlights of unequal size."""
    s.oval(ex, 292, 44, 44, C["pupil"], edge=C["pupil_edge"], edge_w=6)
    s.oval(ex - 8, 278, 14, 14, C["paper"])
    s.oval(ex + 17, 319, 9, 9, C["pupil_soft"])


def _ear(s, x0):
    """Side audio pod on the head edge."""
    s.rounded(x0, 260, x0 + 44, 340, 14, C["limb"], edge=C["ink"], edge_w=6)


def layer_head(s):
    """Oversized head, faceplate, eyes, blush, smile, antenna, ear pods."""
    s.rounded(300, 150, 724, 448, 110, C["shell"], edge=C["ink"], edge_w=10)
    s.rounded(348, 194, 676, 392, 84, C["faceplate"])
    for ex in (420, 574):
        _eye(s, ex)
    s.oval(377, 342, 27, 18, C["blush"])
    s.oval(647, 342, 27, 18, C["blush"])
    s.stroke_arc(512, 338, 54, 38, 15, 165, 12, C["pupil"])
    s.stroke_path([(512, 150), (512, 98)], 12, C["ink"])
    s.oval(512, 86, 22, 22, C["gold"], edge=C["gold_edge"], edge_w=6)
    s.oval(506, 80, 6, 6, C["gold_glint"])
    _ear(s, 250)
    _ear(s, 702)


def _steam_column(s, base_x, wobble):
    """One rising steam ribbon; sine phase ``wobble`` differs per column."""
    nodes = []
    for step in range(0, 51, 4):
        nodes.append((base_x + math.sin(wobble + step / 8.0) * 16,
                      560 - step * 2.0))
    s.stroke_path(nodes, 9, C["steam"])


def layer_steam(s):
    """Three steam curls drifting up from the coffee surface."""
    for base_x, wobble in ((468, 0.0), (512, 1.6), (556, 3.1)):
        _steam_column(s, base_x, wobble)


def layer_mug(s):
    """Handle first (its ends hide behind the wall), then cup and coffee."""
    s.stroke_arc(660, 646, 60, 66, -80, 120, 26, C["mug_edge"])
    s.stroke_arc(660, 646, 60, 66, -80, 120, 12, C["mug"])
    s.rounded(404, 548, 620, 740, 36, C["mug"], edge=C["mug_edge"], edge_w=8)
    s.oval(512, 563, 92, 23, C["brew"], edge=C["mug_edge"], edge_w=6)
    s.oval(512, 561, 74, 13, C["crema"])


def layer_hands(s):
    """Stubby palms gripping the cup — the very last, topmost layer."""
    s.oval(402, 630, 34, 34, C["palm"], edge=C["ink"], edge_w=7)
    s.oval(622, 630, 34, 34, C["palm"], edge=C["ink"], edge_w=7)


LAYERS = (
    layer_ground,
    layer_feet,
    layer_torso,
    layer_arms,
    layer_head,
    layer_steam,
    layer_mug,
    layer_hands,
)


# ----------------------------------------------------------------- encoding
def shrink(screen):
    """Box-average the SCALE-x buffer down to CANVAS x CANVAS scanlines.

    Each output pixel averages the SCALE x SCALE block of buffer pixels
    above it; filter byte 0 (None) prefixes every raw scanline.
    """
    out = []
    for y in range(CANVAS):
        top = screen.px[y * SCALE]
        bot = screen.px[y * SCALE + 1]
        row = bytearray(CANVAS * 3)
        for x in range(CANVAS):
            i = x * 6
            j = x * 3
            for k in range(3):
                row[j + k] = (top[i + k] + top[i + 3 + k]
                              + bot[i + k] + bot[i + 3 + k]) >> 2
        out.append(b"\x00" + bytes(row))
    return b"".join(out)


def _chunk(tag, body):
    """One PNG chunk: length, tag, body, CRC."""
    crc = zlib.crc32(tag + body) & 0xFFFFFFFF
    return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", crc)


def encode_png(screen):
    """Assemble the finished deterministic PNG byte string."""
    header = struct.pack(">IIBBBBB", CANVAS, CANVAS, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", header)
            + _chunk(b"IDAT", zlib.compress(shrink(screen), 9))
            + _chunk(b"IEND", b""))


def render():
    """Paint every layer back to front and return the encoded PNG bytes."""
    sheet = Screen(C["wall"])
    for paint in LAYERS:
        paint(sheet)
    return encode_png(sheet)


def main():
    """Entry point: render and write entry.png into the output dir."""
    directory = _output_dir()
    os.makedirs(directory, exist_ok=True)
    data = render()
    with open(os.path.join(directory, OUT_NAME), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
