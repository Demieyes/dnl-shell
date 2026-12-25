# Captain Squawk maths

A Stake Engine Math SDK game. Written for this repo; built on the SDK (MIT), commit `141b4e8`.

- 5 reels x 4 rows, 1,024 ways, 25,000x max win (50,000x until 24 Dec 2026), 96.70% in every mode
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

## Last full run (24 December 2026, max win 25,000x)

The SDK's upload checks pass. One Stake risk check fails, on Max Squawk alone: it is a chance at the max win (1 in 16.5), so it
pays 5,000x or more far oftener than the check likes (the version before did too, at 1 in 33).
Mystery Chest gives Treasure Spins 51.5%, Golden Haul 30.0%, Squawk's Fortune 18.4% (weighted by its lookup table).

```
mode       cost    rtp %  zero %  profit %  hit 1 in  1000x 1 in  max win 1 in   top x   books
base          1   96.700    67.3      11.3      3.06       8,506     2,000,000   25000  100000  
boost         3   96.700    65.2       6.2      2.87       2,610       750,751   25000  100000  
blood         6   96.700    54.9       4.1      2.22         882     1,126,126   25000  100000  
crown        20   96.700    56.3       2.9      2.29         105       178,571   25000  100000  
attack      250   96.700     0.0      19.4      1.00          65        10,000   25000   50000  
spins      1000   96.700     0.0      30.0      1.00           3         2,500   25000   50000  
maxh       2000   96.700     0.0       6.1      1.00           9            16   25000   50000  pays 5,000x+ on over 5% or 10,000x+ on over 1% of rounds (Stake risk check)
swarm       100   96.700     0.1      28.4      1.00       1,083        25,000   25000   50000  
super       300   96.700     0.0      32.9      1.00          22         8,333   25000   50000  
mystery     500   96.700     0.0      22.5      1.00           5         4,902   25000   50000  
FAIL
```
