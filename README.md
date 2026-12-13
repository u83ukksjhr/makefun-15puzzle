# makefun-15puzzle

[![make.fun · u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea](https://make.fun/badge/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea.svg)](https://make.fun/bounty/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea)
[![rank](https://make.fun/badge/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea/u83ukksjhr/makefun-15puzzle/rank.svg)](https://make.fun/bounty/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea)
[![reward](https://make.fun/badge/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea/u83ukksjhr/makefun-15puzzle/reward.svg)](https://make.fun/bounty/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea)

Entry for the [15-Puzzle Speed Sprint](https://make.fun/bounty/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea) on make.fun: an exact, optimal 15-puzzle solver.

Reads the single batch at `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes one line per
board to `/output/<id>.out`: the canonical shortest move string in the order D, L, R, U (blank
movement), an empty line for a solved board, or `unsolvable`. Python 3.13, standard library
only, nothing printed.

## Run it

```sh
MAKEFUN_INPUT_DIR=examples/input MAKEFUN_OUTPUT_DIR=/tmp/out python3.13 -P -s main.py
```

Approach: solvability decided by permutation parity against the blank's row from the bottom
before any search; then IDA* with Manhattan distance plus linear conflicts, both updated
incrementally per move from precomputed tables, depth-first in the order D, L, R, U so the
first solution found at the optimal depth is the canonical one; repeated boards within a batch
are memoised.
