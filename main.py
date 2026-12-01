"""Tiny Robot Coffee Buddy — make.fun art jam entry.

Renders a cute tiny robot buddy holding a cup of coffee as a square
1024x1024 PNG (well under 1 MiB) to ``$OUTPUT_DIR/entry.png``
(default ``/output``).

Fully deterministic: no randomness, no timestamps — two runs write
byte-identical PNGs.
"""

import math
import os

from PIL import Image, ImageDraw

S = 1024  # canvas size (square)
OUT_DIR = os.environ.get("OUTPUT_DIR", "/output")
os.makedirs(OUT_DIR, exist_ok=True)


def rr(d, box, r, fill, outline=None, width=0):
    """Rounded-rectangle shorthand."""
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def main():
    img = Image.new("RGB", (S, S), "#2b2340")  # cozy warm-night backdrop
    d = ImageDraw.Draw(img)

    # --- backdrop: soft radial glow + warm floor ---
    cx, cy = S // 2, S // 2 + 40
    for i in range(120, 0, -1):
        a = i / 120
        col = (int(43 + 42 * a), int(35 + 34 * a), int(64 + 40 * a))
        r = int(430 * (1 - a)) + 120
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.rectangle([0, 840, S, S], fill="#3a2f52")      # floor
    d.rectangle([0, 840, S, 852], fill="#4a3d68")    # floor edge

    # --- feet + soft shadow under the robot ---
    d.ellipse([368, 812, 488, 880], fill="#7d97b8", outline="#4c5f80", width=7)
    d.ellipse([536, 812, 656, 880], fill="#7d97b8", outline="#4c5f80", width=7)
    d.ellipse([260, 862, 764, 918], fill="#2e2544")

    # --- robot body (chibi torso with belly panel, heart, buttons) ---
    rr(d, [330, 440, 694, 846], 90, "#9db8d8", outline="#4c5f80", width=10)
    rr(d, [368, 478, 656, 700], 60, "#b9d0ea")       # belly panel
    d.ellipse([492, 486, 532, 526], fill="#f2a2a2", outline="#c96a6a", width=5)  # chest heart
    d.ellipse([420, 620, 452, 636], fill="#7d97b8")  # belly buttons
    d.ellipse([420, 646, 452, 662], fill="#7d97b8")

    # --- arms reaching forward around the cup ---
    rr(d, [262, 560, 448, 680], 60, "#9db8d8", outline="#4c5f80", width=9)
    rr(d, [576, 560, 762, 680], 60, "#9db8d8", outline="#4c5f80", width=9)

    # --- head: big chibi head with face plate ---
    rr(d, [300, 150, 724, 448], 110, "#9db8d8", outline="#4c5f80", width=10)
    rr(d, [348, 194, 676, 392], 84, "#c9dcf2")       # face plate
    # eyes: big, warm, with double highlights
    for ex in (420, 574):
        d.ellipse([ex - 44, 248, ex + 44, 336], fill="#333a55", outline="#22273d", width=6)
        d.ellipse([ex - 22, 264, ex + 6, 292], fill="#f5f2ff")
        d.ellipse([ex + 8, 310, ex + 26, 328], fill="#8892b8")
    # happy blush + smile
    d.ellipse([350, 324, 404, 360], fill="#f0b4c0")
    d.ellipse([620, 324, 674, 360], fill="#f0b4c0")
    d.arc([458, 300, 566, 376], start=15, end=165, fill="#333a55", width=12)
    # antenna with glowing gold bob
    d.line([512, 150, 512, 98], fill="#4c5f80", width=12)
    d.ellipse([490, 64, 534, 108], fill="#ffd98a", outline="#d9a552", width=6)
    d.ellipse([500, 74, 512, 86], fill="#fff3d6")
    # --- ears (side pods) ---
    for ex in (272, 724):
        rr(d, [ex - 22, 260, ex + 22, 340], 14, "#7d97b8", outline="#4c5f80", width=6)

    # --- steam curls rising from the cup ---
    for sx, phase in ((468, 0.0), (512, 1.6), (556, 3.1)):
        pts = []
        for t in range(0, 51, 4):
            y = 560 - t * 2.0
            x = sx + math.sin(phase + t / 8.0) * 16
            pts.append((x, y))
        d.line(pts, fill="#cfc4ee", width=9, joint="curve")

    # --- mug of coffee cradled in front of the belly (drawn last = on top) ---
    # handle first, so its tips tuck behind the mug body
    d.arc([600, 580, 720, 712], start=-80, end=120, fill="#5a4632", width=26)   # handle outline
    d.arc([600, 580, 720, 712], start=-80, end=120, fill="#f2e9da", width=12)   # handle fill
    rr(d, [404, 548, 620, 740], 36, "#f2e9da", outline="#5a4632", width=8)      # mug body
    d.ellipse([420, 540, 604, 586], fill="#6f4a2a", outline="#5a4632", width=6) # coffee top
    d.ellipse([438, 548, 586, 574], fill="#8a5a33")                             # crema

    # --- stubby hands gripping the cup sides (on top of cup edges) ---
    d.ellipse([368, 596, 436, 664], fill="#8fa8c8", outline="#4c5f80", width=7)
    d.ellipse([588, 596, 656, 664], fill="#8fa8c8", outline="#4c5f80", width=7)

    img.save(os.path.join(OUT_DIR, "entry.png"), "PNG", optimize=True)


if __name__ == "__main__":
    main()
