# Ribbit Ronin maths

6x5, 15,625 ways, 96.7% in all ten modes, 50,000x. Run with `run_all.sh` in the maths SDK (run, weigh, calm_tease, finish); `measure.py` prints what the game pays.

- **The Cut** (`game_executables.py`): a straight line between a point left of reel 1 and a point right of reel 6, both between rows. Every cell
  the line passes through turns into one symbol. Wilds on the line stay wild and a line through a bonus symbol is never picked. A spin's cuts all use the same symbol and always pay.
  The `slash` event goes out after the reveal and before the wins, with each cut's ends and cells.
- **How often:** main game 1 spin in 14.1; free spins every spin (1 to 3, 1 to 4, 2 to 4 cuts by bonus).
- **The most it can pay:** five flat cuts into helmets fill the board: 15,625 ways x 3.2 = 50,000x.
- **Results:** any bonus 1 in 281, profit chance 11.7%, 1,000x 1 in 12,281 spins (1 in 70 Swamp Duels, 1 in 25 Double Edges), near-misses 1 in 35.
  All six of the SDK's risk checks pass, highest base bet up to $250.
