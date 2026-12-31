# God of Dice maths

6 columns x 5 rows. 8 or more of a symbol anywhere pays; winners tumble.

- Main game: after a win the hand may come down at random and roll 2 to 6 dice; their total multiplies the win (1 spin in 25).
- Bonus (4 or more S): 10 free spins. Every S that lands is grabbed: +1 dice, +1 spin, and new symbols fall in. At the end all
  the dice he holds (2 to 10) are rolled once and the total multiplies everything the round has won. 5 or more S: starts with 3 dice.
- Hand of God (30x): always wins, always a roll of 4 to 10 dice.

Built 31 December 2026: every mode 96.700%, max win 25,000x, risk checks 6 of 6, `tools/check-maths.py` PASS.
Main game: a win 1 in 2.7, a bonus 1 in 353. Divine Favor: a bonus 1 in 66.

Build: `sh games/dnl_god_of_dice/run_all.sh` from the math-sdk folder (PY=env/bin/python). `quick.py`, `look.py` and `tune.py` try settings.
The version before (dice read side by side) is in git, 31 December 2026.
