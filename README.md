# Sliding 15-Puzzle Blitz: Fastest Exact Solver

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/Mahgal/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/Mahgal/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Entry for the make.fun bounty of the same name. Free entry,
verified from the official kit: `competition.yaml` carries no
`entry_fee` field. The gate is one optimal move count per board, from `/input/<id>.in` to `/output/<id>.out`.

## Run

`python3 main.py` solves the boards in `$MAKEFUN_INPUT_DIR` (default `/input`) into `$MAKEFUN_OUTPUT_DIR` (default `/output`); `python3 main.py --selftest` checks table alignment and known optima. `pdb.txt` holds the additive pattern-database tables, compressed text within the 1 MiB repository cap.

Deterministic output, standard library only unless noted.

MIT licensed; see `LICENSE`.
