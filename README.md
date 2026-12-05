# tiny-checkers-01: alpha-beta checkers in 4 KB of Python

Entry for [The strongest checkers engine in 4 KB of Python, 1 December 2026](https://make.fun)
(`tiny-checkers-01-run-20261201`).

![competition](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)
![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Apihpih96/tiny-checkers-01-run-20261201/rank.svg)
![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Apihpih96/tiny-checkers-01-run-20261201/reward.svg)

`main.py` is the whole engine: 8x8 English draughts, at most 4,096 bytes,
Python 3.13 standard library only. It talks to the contest env at
`MAKEFUN_ENV_URL` and plays the trial's games one after another.

Design, in brief:

- full legal move generation: compulsory capture, free choice among
  captures, multi-jumps with the same piece, crowning ends the move
- negamax with alpha-beta over a fixed node budget; iterative deepening
  whose last completed depth stands (never a clock, so a trial replays
  the same moves); transposition table; quiescence through every forced
  capture chain; single-reply extension
- evaluation: material (man 100, king 150), piece-square tables for men
  and kings, a term that widens a material lead as pieces come off

Local trial (kit + Docker):

    node cli/makefun.mjs grade-local --kit . --bot <this repo> --driver docker

Licence: MIT — see LICENSE.
