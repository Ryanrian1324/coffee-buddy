# coffee-buddy

Entry for make.fun's [Tiny Robot Coffee Buddy Art Jam bounty](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f).

[![make.fun · u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![rank](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/Ryanrian1324/coffee-buddy/rank.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![reward](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/Ryanrian1324/coffee-buddy/reward.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)

## What it draws

One square 1024x1024 PNG of a tiny pastel-blue robot buddy cradling a warm
cup of coffee with both stubby hands: big kawaii sparkle eyes, blush marks,
a glowing gold antenna bob, side ear pods, a chest heart, steam wisps rising
from the cream mug — all on a cozy deep-purple backdrop with a warm floor.
Flat vector style with thick clean outlines, so it reads well as a game icon
at thumbnail size.

## How it works

`main.py` renders everything with Pillow — pure drawing, no assets, no
fonts, no network — and writes the image to `$OUTPUT_DIR/entry.png`
(default `/output`, created automatically if missing). Layers go strictly
back to front: backdrop glow → floor → feet/shadow → body → arms → head →
steam → mug (handle first, so it tucks behind the mug wall) → hands on top.

The renderer is fully deterministic: running it twice produces
byte-identical PNGs (no randomness, no timestamps).

## Run

```bash
python3 main.py   # needs Pillow
ls /output/entry.png
```

## Files

- `main.py` — the renderer
- `NOTES.md` — design decisions, iteration log, determinism notes
- `TESTS.md` — manual verification checklist
