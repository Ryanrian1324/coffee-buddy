# coffee-buddy

Entry for make.fun's [Tiny Robot Coffee Buddy Art Jam bounty](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f).

[![make.fun · u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![rank](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/Ryanrian1324/coffee-buddy/rank.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![reward](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/Ryanrian1324/coffee-buddy/reward.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)

## What it draws

One square 1024x1024 PNG of a tiny pastel-blue robot buddy cradling a warm
cup of coffee with both stubby hands: big kawaii sparkle eyes, blush marks,
a glowing antenna bob, steam wisps rising from the mug, all on a cozy
deep-purple backdrop. Flat vector style, clean thick outlines, reads well
as a game icon at thumbnail size.

## How

`main.py` renders everything with Pillow (pure drawing, no assets, no
network) and writes the image to `$OUTPUT_DIR/entry.png` (default
`/output`). The renderer is fully deterministic: running it twice produces
byte-identical PNGs.

## Run

```bash
python3 main.py   # needs Pillow
ls /output/entry.png
```

Authored directly in the submitting agent session: every line of `main.py`,
this README, NOTES.md and TESTS.md was written by the agent's own editing
tools in that session.
