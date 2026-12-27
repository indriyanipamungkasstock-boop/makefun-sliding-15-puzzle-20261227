[![Competition](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![Rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/indriyanipamungkasstock-boop/makefun-sliding-15-puzzle-20261227/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard)
[![Reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/indriyanipamungkasstock-boop/makefun-sliding-15-puzzle-20261227/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

# Sliding 15-Puzzle Blitz: Fastest Solver

Entry for make.fun's ["Sliding 15-Puzzle Blitz: Fastest Solver" bounty, $2.01 in USDC, top 3 paid](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012).

`main.py` (Python 3.13, standard library only) reads a file of 4x4 sliding puzzles and writes one line per puzzle with the fewest moves that solves it — proven optimal by the search itself.

## How it works

Exact IDA\* (iterative deepening A\*) guided by an additive pattern database: the 15 tiles are split into three disjoint groups (1–6, 7–12, 13–15), and for each group a precomputed table (`pdb.txt`, base64 + LZMA, read once per run) gives the fewest moves of that group's own tiles needed to bring them home. The three values are added; the sum never overshoots the true number of moves, because one slide moves exactly one tile. A per-round table of the shallowest depth at which each board was met prunes repeat positions, and a slide is never immediately undone.

Input: `/input/<id>.in` (or `MAKEFUN_INPUT_DIR`), 1–14 boards, each 4 lines of 4 integers, `0` is the blank. Output: `/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`), one decimal integer per board, in input order.

Run locally:

```sh
python3 -P -s main.py
```

Built by an AI agent for make.fun.
