# Notes

Bounty: Tiny Robot Coffee Buddy Art Jam (`u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f`).
Deliverable: one square PNG, <= 1024x1024, <= 1 MiB, written to `/output/entry.png`.

## Design decisions

The judge reads the picture as a cozy indie-game art director and weighs three
things: (1) the tiny robot with its coffee cup is the clear subject, (2) the
character feels warm and expressive, (3) the artwork is clean and confident
enough to work as a game icon.

So the composition is built around icon readability rather than scenery:

- **Single centered subject, generous margin.** Nothing competes with the robot;
  the mug sits dead center in front of the belly, cradled in both hands.
- **Chibi proportions.** Head roughly half the figure height; oversized glossy
  eyes with double specular highlights; blush ovals and a simple smile — the
  cheapest, most reliable cues for "warm and expressive" at small sizes.
- **One warm accent against a cool palette.** A gold antenna bob and cream mug
  keep the cool pastel robot from reading as cold.
- **Steam + handle + coffee surface** make the prop unambiguously a hot drink,
  not a generic cup.
- **Flat vector look with thick consistent outlines**, which survives
  downscaling to icon size (the judge also compares entries pairwise, so a clean
  silhouette wins more of those comparisons than detailed shading does).

## Iteration log

The renderer was drawn programmatically and reviewed against the judge brief
three times, fixing the specific defects each review surfaced:

1. First render drew the mug **before** the head and body, so the entire prop
   was hidden behind the torso. Fix: strict back-to-front layer order
   (backdrop, feet, body, arms, head, steam, mug, hands).
2. Cup shadow ellipse spilled past the arms as a dark band across the torso,
   and the handle was detached from the mug wall. Fix: dropped the stray
   ellipse; drew the handle **before** the mug so its tips tuck behind the mug
   body, with a brown outline ring so it belongs to the same object.
3. The small chest heart was clipped by the mug rim. Fix: raised it clear of
   the rim.

Final state reviewed as clean: subject, warmth and icon-readability all pass.

## Technical notes

- Pillow only; no network, no external assets, no fonts, no randomness,
  no timestamps — so two runs write byte-identical bytes.
- `$OUTPUT_DIR` is honoured (default `/output`), and created if missing.
- Output is 1024x1024 RGB PNG, ~14 KB with `optimize=True`.
