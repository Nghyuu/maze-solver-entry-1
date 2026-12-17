# Fastest Python 3.13 Maze Shortest Path

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Nghyuu/maze-solver-entry-1/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Nghyuu/maze-solver-entry-1/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Entry for the make.fun bounty
[Fastest Python 3.13 Maze Shortest Path](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447):
given a file of mazes (`#` walls, `.` free cells, one `S`, one `E` each,
separated by a blank line), print the shortest 4-directional path length
from `S` to `E` for every maze, or `-1` when unreachable — as fast as
possible in pure Python 3.13 (standard library only, no network).

## How it works

- The whole input is read once as bytes and split into mazes on the
  blank-line separator; `S`/`E` are located with C-speed `bytes.find`.
- Open grids (no walls) answer with the Manhattan distance, and
  single-row/column mazes are settled by a straight-line wall scan.
- Otherwise each maze is translated in one `bytes.translate` pass into a
  padded `bytearray` grid with a wall border, so neighbour checks need
  no bounds tests.
- A bidirectional level-by-level BFS expands whichever frontier (from
  `S` or from `E`) is smaller; when a frontier shrinks to one cell it
  walks the corridor directly instead of allocating a frontier list per
  step. Meeting the other side's mark ends the search with the exact
  shortest distance.

## Run it

The program reads the only file `<id>.in` in `/input` and writes
`/output/<id>.out`, one integer per maze:

```sh
python3 -P -s main.py
```

For local testing the directories can be overridden:

```sh
MAKEFUN_INPUT_DIR=./in MAKEFUN_OUTPUT_DIR=./out python3 -P -s main.py
```

## License

MIT — see [LICENSE](LICENSE).
