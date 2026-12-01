# Tests

Manual checks run against the deliverable (a single-file renderer needs no
test framework). Re-verified after the pure-stdlib port and the
restructuring:

| # | Check | Method | Result |
|---|-------|--------|--------|
| 1 | Output written to `$OUTPUT_DIR/entry.png` | `OUTPUT_DIR=/tmp/t1 python3 main.py` | PASS |
| 2 | Image is square 1024x1024 | PNG IHDR width/height → `(1024, 1024)` | PASS |
| 3 | File size <= 1 MiB | file size ~21 KB (0.02 MiB) | PASS |
| 4 | Deterministic bytes | two runs to different dirs, `sha256sum` of both outputs identical | PASS |
| 5 | Missing output dir handled | `OUTPUT_DIR=/tmp/fresh` with nonexistent dir | PASS (dir auto-created) |
| 6 | Valid PNG | parsed IHDR/IDAT/IEND chunks, zlib-inflated scanlines decode to 1024 RGB rows | PASS |
| 7 | No third-party imports | imports are only `math`, `os`, `struct`, `zlib` | PASS |
| 8 | Robot is the clear subject | visual review: centered, generous margins | PASS |
| 9 | Cup clearly held by the robot | visual review: two hands overlap mug sides, arms connect | PASS |
| 10 | No rendering glitches | visual review x3: no stray, clipped or detached shapes | PASS |
