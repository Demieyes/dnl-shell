# Vampire Husband maths

A Stake Engine Math SDK game. Written for this repo; built on the SDK (MIT), commit `141b4e8`.

- 5 reels x 4 rows, 1,024 ways, 50,000x max win, 96.70% in every mode
- Ten modes: the main game plus the nine DNL ladder features (`manifest/ladder.js`)
- Bat Swarm: wild bats with multipliers walk one reel left before each free spin

| File | What it holds |
| --- | --- |
| `game_config.py` | Pays, bat multiplier tables, bonus tiers, the ten modes |
| `gamestate.py` | How a round plays: main spin, feature spins, Bat Swarm |
| `game_executables.py` | Bat rules: landing, walking, merging |
| `game_events.py` | The `batSwarm` event the shell reads |
| `game_optimization.py` | How each mode's 96.70% is split, and the lean towards profitable rounds |
| `make_reels.py`, `reels/` | Reel strips (the CSVs are what the game uses) |
| `run.py` | Simulate, optimise, write files |

## Running it

```
git clone https://github.com/StakeEngine/math-sdk && cd math-sdk     # set up as its README says
cp -r <this folder> games/dnl_vampire_husband
python games/dnl_vampire_husband/run.py            # readable books, for the shell's dev server
python games/dnl_vampire_husband/run.py publish    # compressed books, for upload
```

Then, from this repo:

```
python3 tools/check-maths.py <math-sdk>/games/dnl_vampire_husband/library
python3 tools/export-dev-books.py <math-sdk>/games/dnl_vampire_husband/library games/vampire-husband
```

A full run is 100,000 rounds for the main game and each chance feature and 50,000 for each
buy. On two cores the simulation takes about 7 minutes and the optimiser about 5 minutes a mode.
The readable books come to about 4.6 GB and are not kept in this repo.

## Last full run (11 December 2026)

`tools/check-maths.py` on the optimised lookup tables. `zero %` is rounds paying nothing,
`profit %` is rounds paying more than the mode costs.

```
mode       cost    rtp %  zero %  profit %  hit 1 in  1000x 1 in  max win 1 in   top x   books
base          1   96.700    66.8      15.0      3.01      34,019    25,000,015   50000  100000  
boost         3   96.700    69.1       8.7      3.23       5,477     7,246,381   50000  100000  
blood         6   96.700    70.0       5.0      3.34       1,487     2,252,252   50000  100000  
crown        20   96.700    66.9       2.2      3.02         127       357,143   50000  100000  
attack      250   96.700     0.0      38.6      1.00          52        20,000   50000   50000  
spins      1000   96.700     0.0      36.0      1.00           3         5,000   50000   50000  
maxh       2000   96.700     0.0      37.7      1.00           3         2,500   50000   50000  
swarm       100   96.700     0.0      33.9      1.00       1,589        50,000   50000   50000  
super       300   96.700     0.0      30.4      1.00          35        16,667   50000   50000  
mystery     500   96.700     0.0      33.1      1.00           6         9,804   50000   50000  
PASS
```

Bonus frequency: any Bat Swarm 1 in 314 spins in the main game, 1 in 63 with Bonus Boost,
1 in 61 with Blood Moon (Super or Royal only), 1 in 54 with Royal Hunt (Royal only).

Not done yet: the compressed `publish` run for upload and Stake Engine's own upload checks.

Profit share: plain spins that pay more than the mode costs are marked in the books and
given their own optimiser group ("profit" in `game_optimization.py`). That took the main
game from 5% to 15%, Bonus Boost from 6% to 9% and Blood Moon from 4% to 5%. Royal Hunt
stays at 2%: at 20x a spin, almost only a Royal Bat Swarm pays it back.

If the optimiser stops with "failed to converge", read the note in `game_optimization.py`.
`run.py` hides that message; run `cargo run --release` in `optimization_program` to see it.
