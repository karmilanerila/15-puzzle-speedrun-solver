"""15-Puzzle Speedrun: fastest optimal solver.

Reads one test file from /input (a single <id>.in holding 1-64 boards,
one board per line, 16 space-separated numbers 0..15, row-major, 0 blank,
goal 1..15,0) and writes the canonical shortest move sequence per board
to /output/<id>.out: the first shortest sequence in move order D, L, R, U,
blank-move letters, one line per board, empty line for a solved board.

Method: IDA* (iterative deepening A*) with Manhattan distance plus linear
conflicts, both updated incrementally move by move, exploring moves in
D, L, R, U order. The first solution found at the optimal bound is the
canonical sequence, because depth-first search in that order enumerates
candidate sequences lexicographically and the heuristic never prunes a
branch that could still hold a solution within the bound. Duplicate
boards inside one test are solved once and cached.
"""

import os

# Goal row / column of each tile 1..15 (tile t belongs at position t-1).
_GR = [0] * 16
_GC = [0] * 16
for _t in range(1, 16):
    _GR[_t] = (_t - 1) // 4
    _GC[_t] = (_t - 1) % 4

# Manhattan distance table: _MD[t * 16 + p] = distance of tile t at pos p.
_MD = [0] * 256
for _t in range(1, 16):
    _gr = _GR[_t]
    _gc = _GC[_t]
    _base = _t * 16
    for _p in range(16):
        _MD[_base + _p] = abs(_p // 4 - _gr) + abs(_p % 4 - _gc)

# Moves per blank position, in canonical order D, L, R, U.
# Each entry: (new blank position, direction letter, direction code).
# Direction codes: 0=D, 1=L, 2=R, 3=U. Reverse pairs: D<->U, L<->R.
_MOVES = []
for _z in range(16):
    _r = _z // 4
    _c = _z % 4
    _ms = []
    if _r < 3:
        _ms.append((_z + 4, "D", 0))
    if _c > 0:
        _ms.append((_z - 1, "L", 1))
    if _c < 3:
        _ms.append((_z + 1, "R", 2))
    if _r > 0:
        _ms.append((_z - 4, "U", 3))
    _MOVES.append(tuple(_ms))
_REV = (3, 2, 1, 0)


def _row_lc(b, r):
    """Linear conflicts inside row r, as the number of tiles that must
    leave the row: tiles belonging in row r, in left-to-right order, minus
    the longest increasing run of their goal columns. (Counting conflicting
    PAIRS instead would overestimate when several conflicts share one tile
    -- one tile leaving the row resolves them all at once -- so pair
    counting is not admissible. This removal count is.)"""
    base = r * 4
    t0 = t1 = t2 = t3 = 99
    n = 0
    for i in range(4):
        t = b[base + i]
        if t and _GR[t] == r:
            x = _GC[t]
            n += 1
            if x <= t0:
                t0 = x
            elif x <= t1:
                t1 = x
            elif x <= t2:
                t2 = x
            else:
                t3 = x
    if n < 2:
        return 0
    lis = (t0 < 99) + (t1 < 99) + (t2 < 99) + (t3 < 99)
    return n - lis


def _col_lc(b, c):
    """Linear conflicts inside column c, as the number of tiles that must
    leave the column: tiles belonging in column c, in top-to-bottom order,
    minus the longest increasing run of their goal rows. (See _row_lc.)"""
    t0 = t1 = t2 = t3 = 99
    n = 0
    for i in range(4):
        t = b[c + 4 * i]
        if t and _GC[t] == c:
            x = _GR[t]
            n += 1
            if x <= t0:
                t0 = x
            elif x <= t1:
                t1 = x
            elif x <= t2:
                t2 = x
            else:
                t3 = x
    if n < 2:
        return 0
    lis = (t0 < 99) + (t1 < 99) + (t2 < 99) + (t3 < 99)
    return n - lis


def solve(board):
    """Return the canonical shortest move sequence for one board."""
    b = list(board)
    z = b.index(0)
    md = 0
    for p in range(16):
        t = b[p]
        if t:
            md += _MD[t * 16 + p]
    if md == 0:
        return ""
    rlc = [_row_lc(b, r) for r in range(4)]
    clc = [_col_lc(b, c) for c in range(4)]
    lc = rlc[0] + rlc[1] + rlc[2] + rlc[3] + clc[0] + clc[1] + clc[2] + clc[3]
    path = [""] * 64  # depth never exceeds 30 per the rules; 64 is margin
    found = [-1]
    MD = _MD
    MOVES = _MOVES
    REV = _REV
    RC = _row_lc
    CC = _col_lc

    def dfs(z, g, bound, prev, md, lc):
        f = g + md + (lc << 1)
        if f > bound:
            return f
        if md == 0:
            found[0] = g
            return -1
        nxt = 1 << 30
        for nz, ch, code in MOVES[z]:
            if prev >= 0 and code == REV[prev]:
                continue
            t = b[nz]
            md2 = md + MD[t * 16 + z] - MD[t * 16 + nz]
            if code == 0 or code == 3:
                # Blank moves vertically: the tile changes row.
                r_old = nz // 4
                r_new = z // 4
                o1 = rlc[r_old]
                o2 = rlc[r_new]
                old = o1 + o2
                b[z] = t
                b[nz] = 0
                n1 = RC(b, r_old)
                n2 = RC(b, r_new)
                rlc[r_old] = n1
                rlc[r_new] = n2
                path[g] = ch
                r = dfs(nz, g + 1, bound, code, md2, lc - old + n1 + n2)
                rlc[r_old] = o1
                rlc[r_new] = o2
                b[z] = 0
                b[nz] = t
            else:
                # Blank moves horizontally: the tile changes column.
                c_old = nz % 4
                c_new = z % 4
                o1 = clc[c_old]
                o2 = clc[c_new]
                old = o1 + o2
                b[z] = t
                b[nz] = 0
                n1 = CC(b, c_old)
                n2 = CC(b, c_new)
                clc[c_old] = n1
                clc[c_new] = n2
                path[g] = ch
                r = dfs(nz, g + 1, bound, code, md2, lc - old + n1 + n2)
                clc[c_old] = o1
                clc[c_new] = o2
                b[z] = 0
                b[nz] = t
            if r == -1:
                return -1
            if r < nxt:
                nxt = r
        return nxt

    bound = md + (lc << 1)
    while True:
        r = dfs(z, 0, bound, -1, md, lc)
        if r == -1:
            return "".join(path[: found[0]])
        bound = r


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    if not names:
        names = [n for n in os.listdir(in_dir)
                 if os.path.isfile(os.path.join(in_dir, n))]
    names.sort()
    in_name = names[0]
    with open(os.path.join(in_dir, in_name), "rb") as fh:
        data = fh.read().split()
    nums = list(map(int, data))
    cache = {}
    out_lines = []
    for i in range(0, len(nums) - 15, 16):
        key = tuple(nums[i:i + 16])
        ans = cache.get(key)
        if ans is None:
            ans = solve(key)
            cache[key] = ans
        out_lines.append(ans)
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, out_name)
    with open(out_path, "wb") as fh:
        fh.write(("\n".join(out_lines) + "\n").encode("ascii"))
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
