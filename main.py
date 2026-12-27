# Sliding 15-Puzzle Blitz: Fastest Solver
#
# Finds the fewest moves that solve each 4x4 sliding puzzle of a file.
# Exact IDA* search (iterative deepening A*) guided by an additive pattern
# database heuristic, so every answer is proven optimal by the search
# itself: the search only stops once no shorter solution can exist.
#
# Heuristic: the 15 tiles are split into three disjoint groups of six,
# six and three (tiles 1-6, 7-12, 13-15). For each group a table, worked
# out beforehand and shipped in pdb.txt, gives the fewest moves of that
# group's own tiles needed to bring them home (the blank may move freely
# through the other tiles). The three values are added; the sum never
# overshoots the true number of moves, because one slide moves exactly
# one tile, so it is counted by at most one group's table. Each table is
# stored as the excess over the group's Manhattan distance, indexed by
# the base-16 code of the group's tile positions, compressed, and read
# once per run.
#
# The search keeps, per round, the shallowest depth at which each board
# was already met, and skips a board met again at the same or a greater
# depth in that round (its subtree was already searched to the same bound).
# A slide is never immediately undone: no optimal solution contains one.
#
# Input:  /input/<id>.in  (or MAKEFUN_INPUT_DIR), a file of 1 to 14 boards,
#         each 4 lines of 4 space-separated integers, 0 is the blank.
# Output: /output/<id>.out (or MAKEFUN_OUTPUT_DIR), one line per board
#         with the fewest moves, in the same order.
# Run as: python3 -P -s main.py   (Python 3.13, standard library only)

import base64
import lzma
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))

# ---- pattern tables (additive pattern databases, excess over Manhattan) ----
with open(os.path.join(_HERE, "pdb.txt")) as _f:
    _lines = _f.read().split()
EXC0 = lzma.decompress(base64.b64decode(_lines[0]))  # tiles 1-6
EXC1 = lzma.decompress(base64.b64decode(_lines[1]))  # tiles 7-12
EXC2 = lzma.decompress(base64.b64decode(_lines[2]))  # tiles 13-15

# ---- static tables ----
# neighbours of each cell (row-major 4x4 board)
NEIGH = []
for _c in range(16):
    _r, _col = divmod(_c, 4)
    _ns = []
    if _r > 0:
        _ns.append(_c - 4)
    if _r < 3:
        _ns.append(_c + 4)
    if _col > 0:
        _ns.append(_c - 1)
    if _col < 3:
        _ns.append(_c + 1)
    NEIGH.append(tuple(_ns))

# MDT[t * 16 + cell]: Manhattan distance of tile t from cell to its home.
MDT = [0] * 256
for _t in range(1, 16):
    _gr, _gc = divmod(_t - 1, 4)
    for _cell in range(16):
        _r, _c = divmod(_cell, 4)
        MDT[_t * 16 + _cell] = abs(_r - _gr) + abs(_c - _gc)

# GT[t]: group of tile t (0, 1 or 2); P16J[t]: 16 ** (index of t in its group)
GT = [0] * 16
P16J = [0] * 16
for _t in range(1, 16):
    if _t <= 6:
        GT[_t] = 0
        P16J[_t] = 1 << (4 * (_t - 1))
    elif _t <= 12:
        GT[_t] = 1
        P16J[_t] = 1 << (4 * (_t - 7))
    else:
        GT[_t] = 2
        P16J[_t] = 1 << (4 * (_t - 13))

_INF = 1 << 28


def _solve_board(board):
    """board: list of 16 ints (row-major, 0 = blank). Returns fewest moves."""
    code = 0
    blank = 0
    md = 0
    j0 = 0
    j1 = 0
    j2 = 0
    for cell in range(16):
        t = board[cell]
        if t == 0:
            blank = cell
        else:
            code |= t << (4 * cell)
            md += MDT[t * 16 + cell]
            if GT[t] == 0:
                j0 += cell * P16J[t]
            elif GT[t] == 1:
                j1 += cell * P16J[t]
            else:
                j2 += cell * P16J[t]
    e0 = EXC0[j0]
    e1 = EXC1[j1]
    e2 = EXC2[j2]
    # Bind the hot tables as locals so the search below reads them fast.
    E0 = EXC0
    E1 = EXC1
    E2 = EXC2
    MDTL = MDT
    GTL = GT
    P16JL = P16J
    NEIGHL = NEIGH
    INF = _INF

    # Depth-first search bounded by `bound`. Returns -1 when the solved
    # board is reached, else the smallest f over nodes cut off by the bound.
    def dfs(code, blank, g, bound, prev, md, j0, j1, j2, e0, e1, e2, tt):
        h = md + e0 + e1 + e2
        if h == 0:
            return -1
        seen = tt.get(code)
        if seen is not None and seen <= g:
            return INF
        tt[code] = g
        nxt = INF
        ng = g + 1
        for n in NEIGHL[blank]:
            if n == prev:
                continue
            t = (code >> (4 * n)) & 15
            nmd = md + MDTL[t * 16 + blank] - MDTL[t * 16 + n]
            d = blank - n
            gt = GTL[t]
            if gt == 0:
                nj0 = j0 + d * P16JL[t]
                ne0 = E0[nj0]
                nf = ng + nmd + ne0 + e1 + e2
                if nf <= bound:
                    r = dfs(code ^ (t << (4 * blank)) ^ (t << (4 * n)),
                            n, ng, bound, blank, nmd, nj0, j1, j2,
                            ne0, e1, e2, tt)
                    if r < 0:
                        return -1
                    if r < nxt:
                        nxt = r
                elif nf < nxt:
                    nxt = nf
            elif gt == 1:
                nj1 = j1 + d * P16JL[t]
                ne1 = E1[nj1]
                nf = ng + nmd + e0 + ne1 + e2
                if nf <= bound:
                    r = dfs(code ^ (t << (4 * blank)) ^ (t << (4 * n)),
                            n, ng, bound, blank, nmd, j0, nj1, j2,
                            e0, ne1, e2, tt)
                    if r < 0:
                        return -1
                    if r < nxt:
                        nxt = r
                elif nf < nxt:
                    nxt = nf
            else:
                nj2 = j2 + d * P16JL[t]
                ne2 = E2[nj2]
                nf = ng + nmd + e0 + e1 + ne2
                if nf <= bound:
                    r = dfs(code ^ (t << (4 * blank)) ^ (t << (4 * n)),
                            n, ng, bound, blank, nmd, j0, j1, nj2,
                            e0, e1, ne2, tt)
                    if r < 0:
                        return -1
                    if r < nxt:
                        nxt = r
                elif nf < nxt:
                    nxt = nf
        return nxt

    bound = md + e0 + e1 + e2
    while True:
        r = dfs(code, blank, 0, bound, -1, md, j0, j1, j2, e0, e1, e2, {})
        if r < 0:
            return bound
        bound = r


def _solve_text(text):
    nums = list(map(int, text.split()))
    answers = []
    for k in range(0, len(nums) - 15, 16):
        answers.append(_solve_board(nums[k:k + 16]))
    return answers


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    in_path = None
    if in_dir:
        for name in sorted(os.listdir(in_dir)):
            if name.endswith(".in"):
                in_path = os.path.join(in_dir, name)
                break
    if in_path is None and os.path.isdir("/input"):
        for name in sorted(os.listdir("/input")):
            if name.endswith(".in"):
                in_path = os.path.join("/input", name)
                break
    if in_path is not None:
        with open(in_path) as f:
            text = f.read()
        base = os.path.basename(in_path)[:-3]
        if out_dir:
            out_path = os.path.join(out_dir, base + ".out")
        else:
            out_path = os.path.join("/output", base + ".out")
    else:
        # No input directory: read from standard input (local use only).
        text = sys.stdin.read()
        out_path = None
    out = "\n".join(str(a) for a in _solve_text(text)) + "\n"
    if out_path is not None:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w") as f:
            f.write(out)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
