# Tiny Checkers Engine

A 4 KB checkers engine for the "Strongest checkers engine in 4 KB of Python" competition.

## Design

- **Search**: Negamax with alpha-beta pruning, iterative deepening up to depth 50 or 40,000 nodes per move
- **Evaluation**: Material (man=100, king=150), piece-square tables (back-rank guard, advancement bonus, center control for kings), mobility
- **Move generation**: Full English draughts rules (forced captures, multi-jumps, kings, crowning ends move)
- **Determinism**: Fixed node budget, seeded RNG for tie-breaking (no clock-based decisions)

## Files

- `main.py` - Engine entry point (≤4096 bytes)
- `LICENSE` - MIT License

## Running locally

Requires the competition kit and Docker:

```bash
node cli/makefun.mjs grade-local --kit . --bot <repo> --driver docker
```

Licence: MIT — see LICENSE.