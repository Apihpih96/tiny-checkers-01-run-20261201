# Tiny Checkers Engine

A checkers engine in ≤4096 bytes of Python 3.13 for the make.fun competition "The strongest checkers engine in 4 KB of Python".

## Design

- **Search**: Negamax with alpha-beta pruning, iterative deepening up to depth 19 within a fixed 12,000 node budget per move (deterministic, no clock dependence)
- **Evaluation**: Material (man=100, king=140), advancement bonus (4×rank distance), center control (+5), back-rank guard (+8)
- **Move generation**: Full legal moves per OpenSpiel/English draughts rules — forced captures with multi-jump continuation, men promote on far rank (crowning ends move), kings move/jump all 4 diagonals
- **Protocol**: HTTP POST to MAKEFUN_ENV_URL at `/game` and `/move` endpoints

## Run locally

```bash
# From the kit directory
node cli/makefun.mjs grade-local --kit . --bot /home/hatch/workspace/makefun/tiny-checkers-01-run-20261201-bot --driver docker
```

## License

MIT — see LICENSE.