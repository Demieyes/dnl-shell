## DUMPSTER FIRE - game details (front 0.1.0)

**Grid:** 7 reels x 5 rows, pay anywhere: 8 or more of a symbol anywhere on the board, winning symbols tumble away and new ones fall in. **RTP:** 96.70 % in every mode. **Max win:** 50,000x the bet (the round ends as soon as it is reached). **Modes:** 10.

**Features**

- Wins pay for 8 or more of the same symbol anywhere on the board.
- Winning symbols burst. The symbols above fall down and new symbols drop in. This repeats until there is no win.
- The fire multiplier applies to every win. It goes up by 1 with every tumble.
- A petrol can adds its value to the fire multiplier when it lands.
- In the main game the fire multiplier starts again at x1 on every spin (x9 in Inferno Hunt).
- 4 bonus symbols start Dumpster Fire with 10 free spins, 5 start Grease Fire with 12, and 6 or more start Inferno with 15.
- In free spins the fire multiplier never resets. It starts on x1, x10 or x25 by bonus.
- Inferno always pays at least 1,000x the bet.
- 3 or more bonus symbols in a free spin add 3 to 10 more free spins.
- Flare Up, Blaze Spin and Max Burn are single spins that start with the fire already high. They do not start free spins.
- The most a round can pay is 50,000x the bet. The round ends if that is reached.

**Modes and prices**

| Mode | Cost | What it is |
|---|---|---|
| base | 1x | base game - 67 % of rounds without a win |
| boost | 3x | BONUS BOOST: Free spins land more often (activated in the menu, played every round until switched off) - 64 % of rounds without a win |
| blood | 6x | HOT STREAK: Every bonus that lands is Grease Fire or Inferno (activated in the menu, played every round until switched off) - 65 % of rounds without a win |
| crown | 20x | INFERNO HUNT: Every bonus that lands is Inferno, and every spin starts with the fire on x9 (activated in the menu, played every round until switched off) - 65 % of rounds without a win |
| attack | 250x | FLARE UP: One spin that starts with the fire on x330 |
| spins | 1,000x | BLAZE SPIN: One spin that starts with the fire on x1,350 |
| maxh | 2,000x | MAX BURN: One spin that starts with the fire on x2,650 |
| swarm | 100x | buy DUMPSTER FIRE |
| super | 300x | buy GREASE FIRE |
| mystery | 500x | MYSTERY BIN: Always a bonus: Dumpster Fire, Grease Fire or Inferno |

**Replay event IDs (every ID is a round the RGS can draw, weight > 0; figure = win x base bet)**

| Mode (cost) | Loss / lowest | Normal win | Big win | Max win 50,000x | Bonus triggers / mode outcomes |
|---|---|---|---|---|---|
| base (1x) | 0 (0x) | 33 (1.30x) | 17 (134x) | 202 | DUMPSTER FIRE 8 / GREASE FIRE 59 / INFERNO 114 |
| boost (3x) | 0 (0x) | 60 (5.40x) | 27 (344.50x) | 318 | DUMPSTER FIRE 9 / GREASE FIRE 27 / INFERNO 84 |
| blood (6x) | 1 (0x) | 373 (11x) | 0 (152.10x) | 849 | GREASE FIRE 0 / INFERNO 9 |
| crown (20x) | 0 (0x) | 232 (26.70x) | 1 (1,122.60x) | 219 | INFERNO 1 |
| attack (250x) | 0 (33x) | 1 (330.80x) | 42001 (3,809x) | 33 | every round is the spin |
| spins (1000x) | 0 (135x) | 1 (1,350.80x) | 42001 (15,539x) | 33 | every round is the spin |
| maxh (2000x) | 0 (265x) | 1 (2,650.80x) | 42001 (30,489x) | 33 | every round is the spin |
| swarm (100x) | 22442 (1x) | 0 (143.60x) | 33779 (1,091.70x) | 33 | every round is the bonus |
| super (300x) | 47879 (2x) | 3 (446.40x) | 925 (2,882.50x) | 33 | every round is the bonus |
| mystery (500x) | 3867 (1.20x) | 1 (1,122.60x) | 25639 (8,230.40x) | 238 | DUMPSTER FIRE 3 / GREASE FIRE 0 / INFERNO 1 |

Normal win = 1.2x to 3x the mode's cost (0.5x to 5x where none lies there); big win = 25x to 200x the mode's cost, or the highest win under the max win where the mode cannot reach that.

**Notes for testing**

- The BONUS menu (button left of the bar) holds every mode. A mode is chosen, confirmed, then started with the spin button; nothing starts until spin is pressed. A chosen mode stays chosen until it is switched off.
- A press on the screen, the spin button or the space bar during a round hurries the falls and tumbles and shortens the current animation (it never changes the outcome).
- SKIP BONUS during free spins asks first, and warns when a big win is still to come.
- Turbo switches off on the way into every bonus; autoplay stops when a bonus is spun in.
- The INFO page (menu -> INFO) has the rules, the paytable at the current bet, every mode with its price and RTP, and the controls.
