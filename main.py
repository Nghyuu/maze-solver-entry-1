#!/usr/bin/env python3
"""Fastest maze shortest path (Python 3.13, stdlib only).

Reads the single ``<id>.in`` file in the input directory and writes
``<id>.out`` in the output directory: one integer per maze, the number
of 4-directional moves from S to E, or -1 when unreachable.

Algorithm: parse the whole file as bytes once, split mazes on the
blank-line separator, and run a bidirectional level-by-level BFS
(always expanding the smaller frontier) over a padded bytearray grid
with a wall border, so neighbour checks need no bounds tests.  When a
frontier shrinks to a single cell the search walks the corridor
directly instead of allocating a frontier list per step.  Open grids
(no walls) and single-row/column mazes are answered without a search.
"""

import os
import sys

# Translation table: '#' -> 3 (wall), everything else -> 0 (free).
_TABLE = bytes(3 if i == 35 else 0 for i in range(256))


def solve_maze(maze):
    """Return the shortest S->E distance for one maze given as bytes."""
    nl = maze.find(b"\n")
    if nl == -1:
        cols = len(maze)
        rows = 1
    else:
        cols = nl
        rows = maze.count(b"\n") + 1

    s_pos = maze.find(b"S")
    e_pos = maze.find(b"E")
    stride = cols + 1  # bytes per line including the newline
    s_row, s_col = divmod(s_pos, stride)
    e_row, e_col = divmod(e_pos, stride)
    manhattan = abs(s_row - e_row) + abs(s_col - e_col)

    if manhattan == 1:
        return 1

    # Single row or column: the only route is straight along the line.
    if rows == 1 or cols == 1:
        lo, hi = (s_pos, e_pos) if s_pos < e_pos else (e_pos, s_pos)
        if maze.find(b"#", lo, hi) != -1:
            return -1
        return manhattan

    # No walls at all: Manhattan distance is achievable.
    if maze.find(b"#") == -1:
        return manhattan

    width = cols + 2
    # Padded grid: 3 = wall (including the border), 0 = free,
    # 1 = reached from S, 2 = reached from E.  Translating the whole
    # maze at once (newlines become 0 and are skipped by the stride)
    # is faster than translating row by row.
    vis = bytearray(b"\x03") * (width * (rows + 2))
    flat = maze.translate(_TABLE)
    base = width + 1
    src = 0
    for _ in range(rows):
        vis[base:base + cols] = flat[src:src + cols]
        base += width
        src += stride

    s_idx = (s_row + 1) * width + s_col + 1
    e_idx = (e_row + 1) * width + e_col + 1
    vis[s_idx] = 1
    vis[e_idx] = 2

    front_s = [s_idx]
    front_e = [e_idx]
    dist_s = 0
    dist_e = 0
    w = width
    v = vis

    while front_s and front_e:
        # Expand the smaller frontier one whole level.  A neighbour
        # marked by the other side must sit in that side's current
        # frontier (an older cell would have detected the meeting
        # when it was expanded), so its distance is dist_other.
        if len(front_s) <= len(front_e):
            frontier, mark, other, expand_s = front_s, 1, 2, True
            dist, dist_other = dist_s, dist_e
        else:
            frontier, mark, other, expand_s = front_e, 2, 1, False
            dist, dist_other = dist_e, dist_s

        if len(frontier) == 1:
            # Corridor walk: follow the only way onward without
            # building a one-cell frontier list at every step.
            u = frontier[0]
            while True:
                nxt_free = -1
                free_count = 0
                for n in (u - 1, u + 1, u - w, u + w):
                    cell = v[n]
                    if not cell:
                        free_count += 1
                        nxt_free = n
                    elif cell == other:
                        return dist + 1 + dist_other
                if free_count == 1:
                    v[nxt_free] = mark
                    dist += 1
                    u = nxt_free
                elif free_count == 0:
                    # This side is fully explored; E was never met.
                    return -1
                else:
                    break
            frontier = [u]

        dist += 1
        total = dist + dist_other
        if expand_s:
            dist_s = dist
        else:
            dist_e = dist

        nxt = []
        append = nxt.append
        for u in frontier:
            n = u - 1
            cell = v[n]
            if not cell:
                v[n] = mark
                append(n)
            elif cell == other:
                return total

            n = u + 1
            cell = v[n]
            if not cell:
                v[n] = mark
                append(n)
            elif cell == other:
                return total

            n = u - w
            cell = v[n]
            if not cell:
                v[n] = mark
                append(n)
            elif cell == other:
                return total

            n = u + w
            cell = v[n]
            if not cell:
                v[n] = mark
                append(n)
            elif cell == other:
                return total

        if expand_s:
            front_s = nxt
        else:
            front_e = nxt

    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    names = os.listdir(in_dir)
    if not names:
        return 1
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()

    # No trailing empty line per spec; tolerate a final newline anyway.
    if data.endswith(b"\n"):
        data = data.rstrip(b"\n")

    if data:
        answers = [str(solve_maze(maze)) for maze in data.split(b"\n\n")]
        out_text = "\n".join(answers) + "\n"
    else:
        out_text = ""

    stem = name.rsplit(".", 1)[0] if "." in name else name
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
        fh.write(out_text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
