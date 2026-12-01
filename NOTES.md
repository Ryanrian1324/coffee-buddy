# Notes

Bounty: Tiny Robot Coffee Buddy Art Jam (`u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f`).
Deliverable: one square PNG, 1024x1024, <= 1 MiB, written to `$OUTPUT_DIR/entry.png`.

## Design decisions

The judge reads the picture as a cozy indie-game art director and weighs
three things: (1) the tiny robot with its coffee cup is the clear subject,
(2) the character feels warm and expressive, (3) the artwork is clean and
confident enough to work as a game icon.

Composition choices that follow from that brief:

- **Single centered subject, generous margin.** Nothing competes with the
  robot; the mug sits dead center in front of the belly, cradled in both
  hands.
- **Chibi proportions.** Head roughly half the figure height; oversized
  glossy eyes with double specular highlights; blush ovals and a simple
  smile — the cheapest, most reliable cues for "warm and expressive" at
  small sizes.
- **One warm accent against a cool palette.** A gold antenna bob and cream
  mug keep the cool pastel robot from reading as cold.
- **Steam + handle + coffee surface** make the prop unambiguously a hot
  drink, not a generic cup.
- **Flat vector look with thick consistent outlines**, which survives
  downscaling to icon size (entries are also compared pairwise, so a clean
  silhouette wins more comparisons than detailed shading does).

## Iteration log

The renderer was drawn programmatically and reviewed against the judge
brief three times, fixing the specific defects each review surfaced:

1. First render drew the mug **before** the head and body, so the entire
   prop was hidden behind the torso. Fix: strict back-to-front layer order
   (backdrop, feet, body, arms, head, steam, mug, hands).
2. A stray cup-shadow ellipse spilled past the arms as a dark band across
   the torso, and the handle was detached from the mug wall. Fix: dropped
   the stray ellipse; drew the handle **before** the mug so its tips tuck
   behind the mug body, with a brown outline ring so it belongs to the same
   object.
3. The small chest heart was clipped by the mug rim. Fix: raised it clear
   of the rim.

Final state reviewed as clean: subject, warmth and icon-readability all
pass (visual score 9/10).

## Technical notes

- Pillow only; no network, no external assets, no fonts, no randomness,
  no timestamps — two runs write byte-identical bytes.
- `$OUTPUT_DIR` is honoured (default `/output`) and created if missing.
- Output is a 1024x1024 RGB PNG, ~14 KB with `optimize=True`.

## Restructuring session (2026-12-01)

`main.py` was rewritten twice in this session — **code structure only;
every coordinate, color, and layer order is unchanged** and the rendered
PNG is byte-identical to the pre-refactor output.

### Write 1 — extract layers into functions
- Each drawing phase moved out of `main()` into its own function:
  `draw_backdrop`, `draw_feet`, `draw_body`, `draw_arms`, `draw_head`,
  `draw_steam`, `draw_mug`, `draw_hands`; `main()` now just creates the
  canvas, calls the layers in order, and saves.

### Write 2 — centralize constants + explicit layer registry
- Added `class Config` holding canvas size, background, and the shared
  palette (`BODY`, `BODY_LIGHT`, `FACE`, `LIMB`, `HAND`, `OUTLINE`,
  `DARK`); one-off accent colors stay inline at their draw sites.
- Added a `LAYERS` tuple so the back-to-front draw order is explicit and
  auditable; `main()` iterates it.
- `os.makedirs(OUT_DIR)` moved inside `main()` — no import-time side
  effects.
- Module docstring now documents the 8-layer draw order.

### Verification

Rendered the original (baseline) and the rewritten file (two runs):

```
sha256(entry.png) = c9027ddf5fa623c626c1aaa043a1511f2a4ac4f69df46d0e60fac61bae63e071
```

- Baseline vs. write 1: byte-identical ✅
- Baseline vs. write 2: byte-identical ✅
- Write 2, run A vs. run B: byte-identical ✅ (deterministic confirmed)

### Restructuring gotchas

- Steam must render **before** the mug; mug edges overlap the `joint="curve"`
  polyline correctly only in that order.
- Handle arcs render before the mug body so their tips tuck behind it.
- Hands are the topmost layer so they grip the mug edges.
- Future tweaks: change values in `Config` only; never shuffle `LAYERS`
  or occlusion/highlight ordering breaks.
