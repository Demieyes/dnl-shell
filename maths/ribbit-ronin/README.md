# Ribbit Ronin maths

6x5, 15,625 ways, 96.7% in all ten modes, 50,000x. Run with `run_all.sh` in the maths SDK (run, weigh, calm_tease, finish); `measure.py` prints what the game pays.

- **The Cut** (`game_executables.py`): a straight line between a point left of reel 1 and a point right of reel 6, both between rows. Every cell
  the line passes through turns into one symbol. Wilds on the line stay wild and a line through a bonus symbol is never picked. A spin's cuts all use the same symbol and always pay.
  The `slash` event goes out after the reveal and before the wins, with each cut's ends and cells.
- **The Golden Cut** (Dylan, 1 January 2027: "can you add in a slice that adds multis too?"): the last cut of a spin can be golden. 1 to 6 of the
  symbols it turns, never two on one reel, carry x2, x3, x5 or x10. They multiply each other and the total multiplies all the spin's wins
  (`slash` then also has `multis` and `total`, and that cut is marked `gold`). Any spin that can be cut can now reach 50,000x.
- **It builds** (Dylan, 1 January 2027: "it still feels a bit off"): in the free spins a golden cut's total goes on the bonus's own multiplier (`slash.bonus`). It starts at
  x1; the first golden cut sets it, later ones add, and it multiplies every win until the free spins end. Golden cuts there carry 1 to 3 multipliers.
- **How often:** main game: any win 1 spin in 2.8, a cut 1 in 14, a golden one 1 in 112 (7x in the middle, 500x or more 1 in 180). A cut always pays 1x or more and a golden
  one 3x (`least` in game_config.py): a round whose cut comes to less is drawn again. Free spins: a cut on every spin; 62% of Swamp Duels and 81% of Double Edges grow a multiplier.
- **The other way to the top:** five flat cuts into helmets fill the board: 15,625 ways x 3.2 = 50,000x.
- **The hidden bonus** (five bonus symbols, Ronin Rage) never pays under 1,000x or twice the price of the mode, whichever is more: a round that falls short is
  drawn again. Measured in every mode that has it: the least is 1,000.0x.
- **Results:** any bonus 1 in 288, profit chance 11.3%, 1,000x 1 in 14,565 spins, 50,000x 1 in 15.9 million, held reels 1 in 35. A bonus beats its price 30% (Swamp Duel), 32% (Double Edge),
  27% (Mystery Scroll). All six of the SDK's risk checks pass, highest base bet up to $250.
