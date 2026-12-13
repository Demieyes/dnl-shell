# Dumpster Fire maths

A Stake Engine Math SDK game. Written for this repo; built on the SDK (MIT).

- 7 reels x 5 rows, pay anywhere (8 or more of a symbol), tumbling, 50,000x max win, 96.70% in every mode
- The fire multiplier: up one with every tumble, reset each main-game spin, never reset in free spins; petrol cans add their value to it
- Bonus tiers: 4 bonus symbols Dumpster Fire (10 spins, fire from x1), 5 Grease Fire (12, x10), 6+ Inferno (15, x25, never under 1,000x); no bonus pays under 1x
- Ten modes: the main game and the nine DNL ladder features

| File | What it holds |
| --- | --- |
| `game_config.py` | Pays, bonus tiers, petrol-can values, feature fires, the ten modes |
| `gamestate.py` | How a round plays; the Inferno floor; feature spins never pay nothing; tags for the optimiser |
| `game_executables.py`, `game_calculations.py`, `game_override.py` | Tumbles, the fire multiplier, petrol cans |
| `game_events.py` | The `fireBoost` event the shell reads |
| `game_optimization.py` | How each mode's 96.70% is split, and why (raw averages it was sized to) |
| `make_reels.py`, `reels/` | Reel strips: one set for the main game and one per bonus tier (the CSVs are what the game uses) |
| `measure.py`, `exp.py` | Quick raw averages of any mode, and trying settings in memory before a full run |
| `run.py`, `run_all.sh` | Simulate, optimise, write and check the upload files |

## Running it

```
git clone https://github.com/StakeEngine/math-sdk && cd math-sdk     # set up as its README says
cp -r <this folder> games/dnl_dumpster_fire
PYTHONPATH=$PWD PY=env/bin/python sh games/dnl_dumpster_fire/run_all.sh
```

About 75 minutes on two cores. Upload files land in `games/dnl_dumpster_fire/library/publish_files` (about 850 MB; not kept in this repo).
Then from this repo: `python3 tools/check-maths.py <lib>` and `tools/export-dev-books.py <lib> games/dumpster-fire` (needs `zstandard`; the SDK's Python has it).

## Last full run (12 December 2026)

The SDK's upload checks pass and Stake's risk checks pass 6 of 6 (max base bet up to $250).

```
mode       cost    rtp %  zero %  profit %  hit 1 in  1000x 1 in  max win 1 in   top x   books
base          1   96.700    66.5      12.8      2.99      43,690    25,000,003   50000  100000  
boost         3   96.700    64.3       7.2      2.80       5,320     7,246,380   50000  100000  
blood         6   96.700    65.4       3.2      2.89         787     2,252,252   50000  100000  
crown        20   96.700    65.4       2.9      2.89          84       357,143   50000  100000  
attack      250   96.700     0.0      26.9      1.00          20        20,000   50000   50000  
spins      1000   96.700     0.0      43.6      1.00           2         5,000   50000   50000  
maxh       2000   96.700     0.0      39.9      1.00           2         2,500   50000   50000  
swarm       100   96.700     0.0      31.2      1.00      15,979        50,000   50000   50000  
super       300   96.700     0.0      27.9      1.00          32        16,667   50000   50000  
mystery     500   96.700     0.0      27.0      1.00           4         9,804   50000   50000  
PASS
```
