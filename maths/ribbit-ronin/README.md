# Ribbit Ronin maths

6x5, 15,625 ways, 96.7% in all ten modes, 50,000x. Run with `run_all.sh` in the maths SDK (run, weigh, calm_tease, finish); `measure.py` prints what the game pays.

- **The Cut** (`game_executables.py`): a straight line between a point left of reel 1 and a point right of reel 6, both between rows. Every cell
  the line passes through turns into one symbol. Wilds on the line stay wild and a line through a bonus symbol is never picked. A spin's cuts all use the same symbol and always pay.
  The `slash` event goes out after the reveal and before the wins, with each cut's ends and cells.
- **The Golden Cut** (Dylan, 1 January 2027: "can you add in a slice that adds multis too?"): the last cut of a spin can be golden. 1 to 6 of the
  symbols it turns, never two on one reel, carry x2, x3, x5 or x10. They multiply each other and the total multiplies all the spin's wins
  (`slash` then also has `multis` and `total`, and that cut is marked `gold`). Any spin that can be cut can now reach 50,000x.
- **How often:** main game: a cut 1 spin in 20, and 1 in 106 has a golden one (pays 6x in the middle, 19x on average, 500x or more 1 in 180). Free spins: a cut on
  every spin, golden on 5% / 6% / 10% by bonus. Triple Cut 14%, Five Blades 12%, Max Ribbit 10% straight off the reels, before weighing.
- **The other way to the top:** five flat cuts into helmets fill the board: 15,625 ways x 3.2 = 50,000x.
- **The hidden bonus** (five bonus symbols, Ronin Rage) never pays under 1,000x or twice the price of the mode, whichever is more: a round that falls short is
  drawn again. Measured in every mode that has it: the least is 1,000.0x.
- **Results:** any bonus 1 in 307, profit chance 9.6%, 1,000x 1 in 12,425 spins (1 in 85 Swamp Duels, 1 in 30 Double Edges), held reels 1 in 35.
  All six of the SDK's risk checks pass, highest base bet up to $250.
