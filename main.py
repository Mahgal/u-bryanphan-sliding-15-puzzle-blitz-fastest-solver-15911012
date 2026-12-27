"""Sliding 15-Puzzle Blitz: fastest exact solver.

Gate, from the official kit: each run reads 1 to 14 boards
from the only file in /input (<id>.in), each board four
lines of four numbers 0-15 with 0 the blank, and writes
one line per board to /output/<id>.out: the fewest moves
that solve it. Every answer must be proven optimal by the
program's own search; least CPU wins among entries that
pass every hidden test, each capped at 1.92 seconds, with
the repository at most 1 MiB. The kit warns that Manhattan
distance, with or without linear conflicts, cannot make
that cap on these boards, and names additive pattern
databases as the method that can.

Method — IDA* guided by an additive pattern database:
- The tiles are split into disjoint groups (1-5), (6-10),
  (11-14) and (15). For each of the first three groups,
  pdb.txt holds a table: for every abstract state — the
  positions of the group's tiles and the blank — the
  fewest moves of group tiles that bring them home, from
  a 0-1 BFS over abstract states (sliding a group tile
  costs 1, sliding any other tile costs 0). The last
  tile's table is its Manhattan distance. Every real move
  slides exactly one tile, so it is charged to exactly
  one group, and the sum of group values never
  overestimates the true optimum.
- The tables are plain text in the repository, compressed
  and base85-encoded to fit the 1 MiB cap, one byte per
  abstract state in lexicographic order of the ordered
  selection of positions once decoded. A state's index is
  its partial-permutation rank, computed inline from the
  tile positions the search maintains as it moves.
- IDA* thresholds climb by the least f that exceeded the
  previous bound, so the first solution found is optimal
  and no threshold repeats. A transposition table keyed
  by the packed board (maintained incrementally, one
  nibble swap per move) prunes revisits within an
  iteration at no shallower depth. The blank never
  immediately reverses, and tiles sliding toward their
  goal are tried first.

Deterministic, standard library only, no network.
--selftest checks table alignment (solved heuristic 0),
known optima, and batch shape.
"""

import base64
import os
import sys
import zlib

DIST15 = [abs(cell // 4 - 3) + abs(cell % 4 - 2) for cell in range(16)]
NEIGHBOURS = []
for cell in range(16):
    row, col = divmod(cell, 4)
    near = []
    if row > 0:
        near.append(cell - 4)
    if row < 3:
        near.append(cell + 4)
    if col > 0:
        near.append(cell - 1)
    if col < 3:
        near.append(cell + 1)
    NEIGHBOURS.append(near)
# Goal distance of every tile at every cell, for move ordering.
GOAL_DIST = [[0] * 16 for _ in range(16)]
for tile in range(1, 16):
    goal_row, goal_col = divmod(tile - 1, 4)
    for cell in range(16):
        row, col = divmod(cell, 4)
        GOAL_DIST[tile][cell] = abs(row - goal_row) + abs(col - goal_col)

TABLES = None
SIZES = (5765760, 5765760, 524160)


def load_tables():
    global TABLES
    if TABLES is None:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "pdb.txt"), "r",
                  encoding="ascii") as handle:
            encoded = "".join(handle.read().split())
        raw = zlib.decompress(base64.b85decode(encoded))
        TABLES = (raw[:SIZES[0]],
                  raw[SIZES[0]:SIZES[0] + SIZES[1]],
                  raw[SIZES[0] + SIZES[1]:])
    return TABLES


def heuristic(pos, blank, tables):
    # Group (1,2,3,4,5): rank weights P(15-i, 5-i).
    table = tables[0]
    p = pos[1]
    rank = p * 360360
    used = 1 << p
    p = pos[2]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 24024
    used |= 1 << p
    p = pos[3]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 1716
    used |= 1 << p
    p = pos[4]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 132
    used |= 1 << p
    p = pos[5]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 11
    used |= 1 << p
    rank += blank - (used & ((1 << blank) - 1)).bit_count()
    total = table[rank]

    # Group (6,7,8,9,10).
    table = tables[1]
    p = pos[6]
    rank = p * 360360
    used = 1 << p
    p = pos[7]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 24024
    used |= 1 << p
    p = pos[8]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 1716
    used |= 1 << p
    p = pos[9]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 132
    used |= 1 << p
    p = pos[10]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 11
    used |= 1 << p
    rank += blank - (used & ((1 << blank) - 1)).bit_count()
    total += table[rank]

    # Group (11,12,13,14): rank weights P(15-i, 4-i).
    table = tables[2]
    p = pos[11]
    rank = p * 32760
    used = 1 << p
    p = pos[12]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 2184
    used |= 1 << p
    p = pos[13]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 156
    used |= 1 << p
    p = pos[14]
    rank += (p - (used & ((1 << p) - 1)).bit_count()) * 12
    used |= 1 << p
    rank += blank - (used & ((1 << blank) - 1)).bit_count()
    total += table[rank]

    return total + DIST15[pos[15]]


def solve_board(start, tables):
    board = list(start)
    pos = [0] * 16
    for cell, tile in enumerate(board):
        pos[tile] = cell
    blank = pos[0]
    bound = heuristic(pos, blank, tables)
    if bound == 0:
        return 0
    packed_start = 0
    for tile in board:
        packed_start = (packed_start << 4) | tile
    sys.setrecursionlimit(10000)
    found = []
    neighbours = NEIGHBOURS
    goal_dist = GOAL_DIST

    def dfs(blank, depth, previous, packed, seen):
        f = depth + heuristic(pos, blank, tables)
        if f > bound:
            return f
        if packed == 0x123456789ABCDEF0:
            found.append(depth)
            return -1
        if seen.get(packed, 1 << 30) <= depth:
            return bound + 1
        seen[packed] = depth
        least = 1 << 30
        # Tiles sliding toward their goal first, without
        # paying for a sort: two passes over the neighbours.
        for want_closer in (True, False):
            for cell in neighbours[blank]:
                if cell == previous:
                    continue
                tile = board[cell]
                closer = goal_dist[tile][blank] < goal_dist[tile][cell]
                if closer != want_closer:
                    continue
                board[blank] = tile
                board[cell] = 0
                pos[tile] = blank
                next_packed = (packed
                               + (tile << (4 * (15 - blank)))
                               - (tile << (4 * (15 - cell))))
                result = dfs(cell, depth + 1, blank, next_packed, seen)
                board[cell] = tile
                board[blank] = 0
                pos[tile] = cell
                if result == -1:
                    return -1
                if result < least:
                    least = result
        return least

    while True:
        result = dfs(blank, 0, -1, packed_start, {})
        if result == -1:
            return found[0]
        bound = result


def solve_batch(data):
    tables = load_tables()
    nums = list(map(int, data.split()))
    answers = []
    for start in range(0, len(nums), 16):
        answers.append(str(solve_board(nums[start:start + 16], tables)))
    return "\n".join(answers) + ("\n" if answers else "")


def io_paths():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = sorted(os.listdir(in_dir))[0]
    stem = name[:-3] if name.endswith(".in") else name
    return os.path.join(in_dir, name), os.path.join(out_dir, stem + ".out")


def selftest():
    tables = load_tables()
    assert [len(t) for t in tables] == list(SIZES)
    solved = list(range(1, 16)) + [0]
    pos = [0] * 16
    for cell, tile in enumerate(solved):
        pos[tile] = cell
    assert heuristic(pos, 15, tables) == 0
    assert solve_board(solved, tables) == 0
    one = solved[:]
    one[14], one[15] = one[15], one[14]
    assert solve_board(one, tables) == 1
    board = solved[:]
    blank = 15
    for cell in (14, 10, 11, 15):
        board[blank], board[cell] = board[cell], board[blank]
        blank = cell
    assert solve_board(board, tables) == 4
    text = solve_batch(b"1 2 3 4\n5 6 7 8\n9 10 11 12\n13 14 0 15\n"
                       b"1 2 3 4\n5 6 7 8\n9 10 11 0\n13 14 15 12\n")
    assert text == "1\n1\n", text
    print("selftest ok (table alignment, optima 0/1/4, batch shape)")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    in_path, out_path = io_paths()
    with open(in_path, "rb") as handle:
        data = handle.read()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(solve_batch(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
