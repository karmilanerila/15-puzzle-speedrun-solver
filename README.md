# 15-Puzzle Speedrun Solver

[![make.fun](https://make.fun/badge/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af.svg)](https://make.fun/c/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af?ref=h379tqrk)
[![rank](https://make.fun/badge/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af/karmilanerila/15-puzzle-speedrun-solver/rank.svg)](https://make.fun/c/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af?ref=h379tqrk)
[![reward](https://make.fun/badge/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af/karmilanerila/15-puzzle-speedrun-solver/reward.svg)](https://make.fun/c/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af?ref=h379tqrk)

Fastest optimal solver for the 15-puzzle, written for the
[15-Puzzle Speedrun bounty](https://make.fun/c/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af?ref=h379tqrk)
on make.fun. One program, `main.py`, Python 3.13 standard library only, no
network. It reads a batch of boards from `/input/<id>.in` (one board per
line, 16 numbers `0..15`, row-major, `0` is the blank) and writes the
canonical shortest move sequence per board to `/output/<id>.out`: the first
shortest sequence in move order D, L, R, U, blank-move letters, one line per
board, empty line for a solved board.

## How it works

IDA* (iterative deepening A*) with Manhattan distance plus linear
conflicts, both updated incrementally move by move. Linear conflicts are
counted the admissible way: per row and column, the number of tiles that
must leave the row/column (tiles in the row minus the longest increasing
run of their goal positions) — counting conflicting pairs instead would
overestimate when several conflicts share one tile and could return a
non-canonical answer. Moves are tried in D, L, R, U order, so the first
solution found at the optimal bound is the canonical sequence. Duplicate
boards inside one test are solved once and cached.

## Local results

All 5 public examples match the kit reference outputs byte-for-byte.
Simulated hidden-like tests (random walks from the goal, same compositions
as the hidden tests in the rules) on this machine, wall time including
Python startup, cap 0.8 s per test:

| test | boards | time |
|---|---|---|
| 52 boards, 14–22 moves | 52 | 0.079 s |
| 4 boards, 28–30 moves | 4 | 0.072 s |
| blank on each cell, 20–25 moves | 16 | 0.099 s |
| 62 mixed boards (hand-made + random) | 62 | 0.078 s |
| 64 boards, 12–20 moves | 64 | 0.099 s |
| 9-board practice test | 9 | 0.042 s |

Every answer was checked against an independent Manhattan-only IDA*
verifier (optimal length + greedy canonical reconstruction): 369 boards,
0 failures. Output is byte-identical across repeated runs.

## License

MIT — see [LICENSE](LICENSE).
