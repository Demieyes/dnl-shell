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
sh games/dnl_vampire_husband/run_all.sh
```

`run_all.sh` writes the compressed books, optimises one mode at a time (retrying a mode
that fails to converge), then runs the SDK's upload checks. The upload files land in
`games/dnl_vampire_husband/library/publish_files` (about 390 MB; not kept in this repo).
On two cores it takes about 45 minutes. `run.py` has options for doing one part or one mode.

Then, from this repo:

```
python3 tools/check-maths.py <math-sdk>/games/dnl_vampire_husband/library
python3 tools/export-dev-books.py <math-sdk>/games/dnl_vampire_husband/library games/vampire-husband
```

Rounds are seeded: the same code gives the same books every time. 100,000 rounds for the
main game and each chance feature, 50,000 for each buy.

## Last full run (11 December 2026)

The SDK's upload checks pass and Stake's risk checks pass 6 of 6 (max base bet up to $250).
`tools/check-maths.py` on the optimised tables (`zero %` is rounds paying nothing,
`profit %` is rounds paying more than the mode costs):

```
mode       cost    rtp %  zero %  profit %  hit 1 in  1000x 1 in  max win 1 in   top x   books
base          1   96.700    66.1      14.7      2.95      79,594    25,000,015   50000  100000  
boost         3   96.700    66.2       8.8      2.96      10,052     7,246,381   50000  100000  
blood         6   96.700    68.4       4.6      3.16       4,843     2,252,252   50000  100000  
crown        20   96.700    68.5       2.6      3.18         110       357,143   50000  100000  
attack      250   96.700     0.0      30.2      1.00          20        20,000   50000   50000  
spins      1000   96.700     0.0      41.1      1.00           2         5,000   50000   50000  
maxh       2000   96.700     0.0      33.4      1.00           2         2,500   50000   50000  
swarm       100   96.700     0.2      28.6      1.00         953        50,000   50000   50000  
super       300   96.700     0.0      38.1      1.00          26        16,667   50000   50000  
mystery     500   96.700     0.0      23.0      1.00           7         9,804   50000   50000  
PASS
```

Any Bat Swarm: 1 in 290 spins in the main game, 1 in 58 with Bonus Boost, 1 in 76 with
Blood Moon (Super or Royal only), about 1 in 48 with Royal Hunt (Royal only).

## How it is shaped

- Pays are multiples of 0.1x because Stake Engine only accepts payouts in 0.1x steps.
- Plain spins that pay more than the mode costs are marked in the books and have their own
  optimiser group ("profit"), which sets the profit share of the main game, Bonus Boost
  and Blood Moon. Royal Hunt has none and is left as the high-risk feature.
- Max Husband spins paying 5,000x or more have their own group ("big"), held at 1 in 30.
- If the optimiser stops with "failed to converge", read the notes in `game_optimization.py`.
  `run.py` hides that message; run `cargo run --release` in `optimization_program` to see it.
