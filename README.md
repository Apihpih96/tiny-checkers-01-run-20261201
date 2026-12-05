# Tiny Checkers Engine

A checkers engine in ≤4,096 bytes of Python for the make.fun competition "The strongest checkers engine in 4 KB of Python".

## Design

- **Board representation**: 32-element array for dark squares only, rank-file order from Black's side
- **Move generation**: Full legal move generation with compulsory captures, multi-jumps, kings, promotion
- **Search**: Negamax with alpha-beta pruning, iterative deepening (depth 1-6), node budget (~30k nodes)
- **Evaluation**: Material (man=100, king=130) + positional (advancement, center control, back-rank guard)
- **Deterministic**: Fixed depth/node limits, no clock-based decisions, seeded by MAKEFUN_TRIAL_SEED

## Files

- `main.py` - The engine (≤4,096 bytes)
- `engine.py` - Development version (not submitted)
- `LICENSE` - MIT License
- `.makefun/owner.json` - Ownership claim

## Running locally

```bash
# Requires Docker and makefun CLI
node cli/makefun.mjs grade-local --kit . --bot <repo> --driver docker
```

## License

MIT - see LICENSE file.