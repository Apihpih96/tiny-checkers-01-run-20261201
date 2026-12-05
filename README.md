# Tiny Checkers Engine

A checkers engine in ≤4096 bytes of Python 3.13 for the "Strongest checkers engine in 4 KB of Python" competition.

## Design

- **Search**: Negamax with alpha-beta pruning, iterative deepening (depth 1-19), fixed 50,000 node budget per move for determinism
- **Evaluation**: Material (man=100, king=130), piece-square tables for center control and advancement, mobility bonus
- **Move generation**: Full legal move generation with forced captures and multi-jump sequences, kings move/capture in all 4 directions
- **Protocol**: Communicates with env via HTTP POST to MAKEFUN_ENV_URL (/game, /move)

## Running locally

Requires Docker and the makefun CLI from the competition kit:

```bash
node cli/makefun.mjs grade-local --kit . --bot ../tiny-checkers-01-run-20261201-bot --driver docker
```

## License

MIT — see LICENSE.