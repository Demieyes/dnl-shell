# Full Service maths

A Stake Engine Math SDK game. Written for this repo; built on the SDK (MIT), commit `141b4e8`.

- 5 reels x 4 rows, 1,024 ways, 25,000x max win, 96.70% in every mode. Modes: base 1x, boost 3x, swarm 100x (Midnight Wash), super 300x
- Pressure Wash: a washer (W, reels 2 to 5) turns its whole reel wild with a multiplier, 2x to 100x. The multipliers of the washed reels a win runs through are ADDED, then multiply it
- Midnight Wash: no wash gives less than the gauge (2, 3, 5, 10, 20x); every third wash raises it. Starts at 2x, 5x or 10x for 3, 4 or 5 tickets. Five tickets never pay under 1,000x. No tickets land in the free spins

Measured on 31 Dec 2026 from the published weight tables (100,000 rounds base and boost, 50,000 each buy):

| Mode | Return | Pays something | Pays back its cost | 1,000x or more | Max win | SD (in costs) |
| --- | --- | --- | --- | --- | --- | --- |
| base | 96.700% | 1 in 3.5 | 8.5% | 1 in 11,198 | 1 in 3.7 million | about 31 |
| boost | 96.700% | 1 in 3.2 | 5.2% | 1 in 2,719 | 1 in 1.7 million | about 22 |
| swarm | 96.700% | nearly always | 25.3% | 1 in 112 | 1 in 26,864 | about 3 |
| super | 96.700% | nearly always | 23.9% | 1 in 17 | 1 in 4,910 | about 2.6 |

Any bonus 1 in 289 in the main game, 1 in 70 with Extra Suds. Stake's risk checks 6 of 6.

`weigh.py` sets the weights, not the SDK's optimiser: that one flattened the bonus (a regular bonus paid 1,000x once in 5,000).
`game_optimization.py` is kept because `run.py` loads it; its numbers are not used by `run_all.sh`.

Running it: copy this folder to `games/dnl_full_service` in the SDK, then `sh games/dnl_full_service/run_all.sh` (about 3 minutes on two cores).
Upload files land in `library/publish_files` (about 170 MB, not kept in this repo).
