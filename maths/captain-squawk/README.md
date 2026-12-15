# Captain Squawk maths

A Stake Engine Math SDK game. Written for this repo; built on the SDK (MIT), commit `141b4e8`.

- 5 reels x 4 rows, 1,024 ways, 50,000x max win, 96.70% in every mode
- Ten modes: the main game plus the nine DNL ladder features (`manifest/ladder.js`)
- Squawk's Grab: gold coins land with values (x bet); Squawk the parrot grabs every coin on the board. In the main game he lands on reel 5 only. In the free spins coins stay where they land, every parrot grabs them all again, and every 3 parrots lift the grab a level (x1, x2, x3, x5, x10)

| File | What it holds |
| --- | --- |
| `game_config.py` | Pays, coin value tables, grab levels, bonus tiers, the ten modes |
| `gamestate.py` | How a round plays: main spin, feature spins, the free spins |
| `game_executables.py` | Coins held, the parrot's grab, grab levels |
| `game_events.py` | The `coinsHeld` and `squawkGrab` events the shell reads |
| `game_optimization.py` | How each mode's 96.70% is split, and the lean towards profitable rounds |
| `make_reels.py`, `reels/` | Reel strips (the CSVs are what the game uses) |
| `run.py` | Simulate, optimise, write files |

## Running it

```
git clone https://github.com/StakeEngine/math-sdk && cd math-sdk     # set up as its README says
cp -r <this folder> games/dnl_captain_squawk
sh games/dnl_captain_squawk/run_all.sh
```

`run_all.sh` writes the compressed books, optimises one mode at a time (retrying a mode
that fails to converge), then runs the SDK's upload checks. The upload files land in
`games/dnl_captain_squawk/library/publish_files` (about 390 MB; not kept in this repo).
On two cores it takes about 45 minutes. `run.py` has options for doing one part or one mode.

Then, from this repo:

```
python3 tools/check-maths.py <math-sdk>/games/dnl_captain_squawk/library
python3 tools/export-dev-books.py <math-sdk>/games/dnl_captain_squawk/library games/vampire-husband
```

Rounds are seeded: the same code gives the same books every time. 100,000 rounds for the
main game and each chance feature, 50,000 for each buy.

## Last full run (14 December 2026)

The SDK's upload checks pass and Stake's risk checks pass 6 of 6 (max base bet up to $250).
Mystery Chest gives Treasure Spins 51.5%, Golden Haul 30.0%, Squawk's Fortune 18.4% (weighted by its lookup table).

```
mode       cost    rtp %  zero %  profit %  hit 1 in  1000x 1 in  max win 1 in   top x   books
base          1   96.700    56.5      15.2      2.30      36,919    25,000,015   50000  100000
boost         3   96.700    58.9       8.7      2.43       6,221     7,246,381   50000  100000
blood         6   96.700    54.9       4.1      2.22         919     2,252,252   50000  100000
crown        20   96.700    56.3       3.0      2.29         105       357,143   50000  100000
attack      250   96.700     0.0      23.5      1.00          46        20,000   50000   50000
spins      1000   96.700     0.0      31.1      1.00           3         5,000   50000   50000
maxh       2000   96.700     0.0      31.2      1.00           2         2,500   50000   50000
swarm       100   96.700     0.2      26.9      1.00         692        50,000   50000   50000
super       300   96.700     0.0      25.7      1.00          23        16,667   50000   50000
mystery     500   96.700     0.0      22.8      1.00           5         9,804   50000   50000
PASS
```
