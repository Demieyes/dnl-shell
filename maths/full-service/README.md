# Full Service maths

A Stake Engine Math SDK game. Written for this repo; built on the SDK (MIT), commit `141b4e8`.

- 5 reels x 4 rows, 1,024 ways, 25,000x max win, 96.70% in every mode. Modes: base 1x, boost 3x, swarm 100x (Midnight Wash), super 300x,
  double 250x (Double Wash: 2 washed reels, each x3 or more), triple 1,000x (Triple Wash: 3 washed reels, each x2 or more)
- Pressure Wash: a washer (W, reels 2 to 5) turns its whole reel wild with a multiplier, 2x to 100x. The multipliers of the washed reels a win runs through are ADDED, then multiply it
- Midnight Wash: no wash gives less than the gauge (2, 3, 5, 10, 20x); every third wash raises it. Starts at 2x, 5x or 10x for 3, 4 or 5 tickets. Five tickets never pay under 1,000x. No tickets land in the free spins

Measured on 31 Dec 2026 from the published weight tables (100,000 rounds base and boost, 50,000 each buy):

| Mode | Return | Pays something | Pays back its cost | 1,000x or more | Max win | SD (in costs) |
| --- | --- | --- | --- | --- | --- | --- |
| base | 96.700% | 1 in 3.5 | 8.0% | 1 in 5,209 | 1 in 2.0 million | - |
| boost | 96.700% | 1 in 3.2 | 4.8% | 1 in 1,281 | 1 in 694,444 | - |
| swarm | 96.700% | nearly always | 19.1% | 1 in 45 | 1 in 12,057 | - |
| super | 96.700% | nearly always | 17.4% | 1 in 9 | 1 in 2,748 | - |
| double | 96.700% | 81% | 25.8% | 1 in 22 | 1 in 5,000 | - |
| triple | 96.700% | 96% | 26.8% | 1 in 4 | 1 in 752 | - |

Second version, 31 Dec 2026 (Dylan: "massive wins for players"): 1,000x or more comes up about 2 to 2.5 times as often as in the first (base 11,198,
boost 2,719, swarm 112, super 17). The return did not move: it is at Engine's ceiling, so the small and middle bonuses pay less for it. SD was not measured again.
Any bonus 1 in 287 in the main game, 1 in 71 with Extra Suds. Stake's risk checks 6 of 6.

`weigh.py` sets the weights, not the SDK's optimiser: that one flattened the bonus (a regular bonus paid 1,000x once in 5,000).
`game_optimization.py` is kept because `run.py` loads it; its numbers are not used by `run_all.sh`.

Running it: copy this folder to `games/dnl_full_service` in the SDK, then `sh games/dnl_full_service/run_all.sh` (about 3 minutes on two cores).
Upload files land in `library/publish_files` (about 170 MB, not kept in this repo).
