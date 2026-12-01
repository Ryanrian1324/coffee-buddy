# Tests

Manual checks run against the deliverable (no test framework needed for a
single-file renderer):

| # | Check | Method | Result |
|---|-------|--------|--------|
| 1 | Output written to `$OUTPUT_DIR/entry.png` | `OUTPUT_DIR=/tmp/t1 python3 main.py` | PASS |
| 2 | Image is square 1024x1024 | PIL `Image.open(...).size` → `(1024, 1024)` | PASS |
| 3 | File size <= 1 MiB | `ls -la` → 14,476 bytes (~0.014 MiB) | PASS |
| 4 | Deterministic bytes | two runs, `md5sum` of both outputs match (`17442113f290f01101608fe0bde76bab`) | PASS |
| 5 | Missing output dir handled | `OUTPUT_DIR=/tmp/fresh` with nonexistent dir | PASS (dir auto-created) |
| 6 | Valid PNG | PIL opens, mode RGB | PASS |
| 7 | Robot is the clear subject | visual review: centered, generous margins | PASS |
| 8 | Cup clearly held by the robot | visual review: two hands overlap mug sides, arms connect | PASS |
| 9 | No rendering glitches | visual review x3: no stray shapes, clipped or detached parts | PASS |
