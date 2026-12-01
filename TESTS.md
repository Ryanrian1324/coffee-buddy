# Tests

Manual checks run against the deliverable (a single-file renderer needs no
test framework). Re-verified after every renderer change:

| # | Check | Method | Result |
|---|-------|--------|--------|
| 1 | Output written to `$OUTPUT_DIR/entry.png` | `OUTPUT_DIR=/tmp/t1 python3 main.py` | PASS |
| 2 | Image is square 1024x1024 | PIL `Image.open(...).size` → `(1024, 1024)` | PASS |
| 3 | File size <= 1 MiB | file size ~14 KB (0.014 MiB) | PASS |
| 4 | Deterministic bytes | two runs to different dirs, `md5sum` of both outputs identical | PASS |
| 5 | Missing output dir handled | `OUTPUT_DIR=/tmp/fresh` with nonexistent dir | PASS (dir auto-created) |
| 6 | Valid PNG | PIL opens the file, mode RGB | PASS |
| 7 | Robot is the clear subject | visual review: centered, generous margins | PASS |
| 8 | Cup clearly held by the robot | visual review: two hands overlap mug sides, arms connect | PASS |
| 9 | No rendering glitches | visual review x3: no stray, clipped or detached shapes | PASS |
