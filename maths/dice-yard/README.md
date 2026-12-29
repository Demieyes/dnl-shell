# Dice Yard maths

5 reels x 4 rows, 1,024 ways, left to right, wilds on reels 2 to 4. 6 or more eggs start the bonus (8 or more: the super one).

**Bonus:** 6 spins, only eggs land. Every egg doubles the multiplier of its tile, x2 up to x128 (super: tiles start at x4). 3 or more eggs in
a spin give 1 more spin. The wagon wheel may turn after a spin: +2 spins (40%), 5 eggs (35%), every marked tile doubles (25%). At most 15 spins.
Then every marked tile flips a coin (0.5x to 100x), smallest pay first, and pays coin x tile.

**Hen Stampede** (50x, one spin): the reels stop, then hens turn 3 to 12 cells of reels 2 to 4 into white dice, at least one on each, so it always wins. In
30% of the raw rounds a golden hen multiplies the win by 2, 3, 5 or 10.

**Bumper Crop** (500x a spin, DiceDad's idea, 29 Dec 2026): all 20 nests x64 and a coin (0.1x to 100x) on each, paid times 64. A swingy spin on purpose: the
poorest board pays 128x, a typical one about 260x, 1 in 20 pays 1,000x or more, max win (20 times its price) 1 in 400. The dice under it never show a win.

Rebuilt 29 December 2026 for Dylan: bonuses at 100x and 300x (were 50x and 150x), coins worth twice as much, bonuses half as often in the
main game. Every mode 96.700%, max win 10,000x, Stake's risk checks 6 of 6 (top bet $1,000), `tools/check-maths.py` PASS.

| mode | cost | what | hit 1 in | profit % | 1,000x 1 in | max win 1 in |
|---|---|---|---|---|---|---|
| base | 1x | main game: bonus 1 in 250, super 1 in 3,000 | 2.42 | 12.2 | 101,887 | 3,333,333 |
| boost | 3x | Extra Eggs: bonus 1 in 50, super 1 in 700 | 3.34 | 7.1 | 39,026 | 1,111,111 |
| bonus | 100x | Egg Bonus | 1 | 32.1 | 1,806 | 25,000 |
| super | 300x | Super Egg Bonus | 1 | 31.6 | 52 | 8,333 |
| stampede | 50x | Hen Stampede | 1 | 31.8 | 4,257 | 50,000 |
| crop | 500x | Bumper Crop | 1 | 21.6 | 20 | 400 |

Build, from the math-sdk folder with this folder linked as `games/dice_yard`: `PY=env/bin/python sh games/dice_yard/run_all.sh`.
Rounds are seeded, so they rebuild the same; the finished weight tables are kept in `weights/`. The two buys are weighted by `steady.py`,
because the SDK's optimiser made them far swingier than asked.
