# Dice Yard maths

5 reels x 4 rows, 1,024 ways, left to right, wilds on reels 2 to 4. 6 or more eggs start the bonus (8 or more: the super one).

**Bonus:** 6 spins, only eggs land. Every egg doubles the multiplier of its tile, x2 up to x128 (super: tiles start at x4). 3 or more eggs in
a spin give 1 more spin. The wagon wheel may turn after a spin: +2 spins (40%), 5 eggs (35%), every marked tile doubles (25%). At most 15 spins.
Then every marked tile flips a coin (0.2x to 50x), smallest pay first, and pays coin x tile.

Built 28 December 2026: every mode 96.700%, max win 10,000x, Stake's risk checks 6 of 6, `tools/check-maths.py` PASS. All 300,000 rounds
were also recounted from their events (tiles, wheel, coins, total): no mismatch.

| mode | cost | what | hit 1 in | profit % | middle bonus win | 1,000x 1 in | max win 1 in |
|---|---|---|---|---|---|---|---|
| base | 1x | main game: bonus 1 in 125, super 1 in 1,500 | 2.33 | 12.6 | 45x | 1,411,092 | 3,333,334 |
| boost | 3x | Extra Eggs: bonus 1 in 25, super 1 in 350 | 2.85 | 9.3 | 45x | 796,670 | 1,111,111 |
| bonus | 50x | Egg Bonus | 1 | 32.6 | 38x | 12,278 | 50,000 |
| super | 150x | Super Egg Bonus | 1 | 31.8 | 110x | 446 | 16,667 |

Build, from the math-sdk folder with this folder linked as `games/dice_yard`: `PY=env/bin/python sh games/dice_yard/run_all.sh`.
Rounds are seeded, so they rebuild the same; the finished weight tables are kept in `weights/`. The two buys are weighted by `steady.py`,
because the SDK's optimiser made them far swingier than asked.
