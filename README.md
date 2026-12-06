# Tiny Checkers Engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Apihpih96/tiny-checkers-01-run-20261201/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Apihpih96/tiny-checkers-01-run-20261201/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A strong checkers engine in ≤4096 bytes of Python 3.13 for the make.fun "tiny-checkers-01" competition.

## Design

- **Search**: Negamax with alpha-beta pruning, iterative deepening up to depth 20, fixed node budget (9999 nodes)
- **Evaluation**: Material (man=100, king=130), advancement bonus for men, mobility, king center control
- **Move ordering**: Captures first, then killer moves and history heuristic
- **Deterministic**: Fixed node count, no clock-based decisions, seeded randomness only from MAKEFUN_TRIAL_SEED

## Rules

English draughts (8x8) per OpenSpiel:
- Men move/capture forward diagonally; kings in all 4 directions
- Captures compulsory, multi-jumps must continue
- Crowning ends move (no flying kings)
- Draw after 40 plies without capture or 400 plies total
- No repetition draw

## Protocol

Communicates with environment via HTTP at MAKEFUN_ENV_URL:
- POST /game {} → get current game
- POST /move {game, move} → play move
- Move format: squares piece stands on (e.g., "c3d4", "a3c5e7")

## Run locally

```bash
cd tiny-checkers-01-run-20261201-kit
node cli/makefun.mjs grade-local --kit . --bot ../tiny-checkers-01-run-20261201-bot --driver docker
```

Licence: MIT — see LICENSE.