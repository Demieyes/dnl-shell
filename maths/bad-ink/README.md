# Bad Ink maths

A Stake Engine Math SDK game. Written for this repo; built on the SDK (MIT), commit `141b4e8`.

- 5 reels x 4 rows, 1,024 ways, 50,000x max win, 96.70% in every mode
- Ten modes: the main game plus the nine DNL ladder features (`manifest/ladder.js`)
- Cover-Up: in the free spins the bottle colours (10, J, Q, K, A) are covered in wild ink one after another; a needle (a wild on reel 3) covers the next, and once all five are covered each needle adds 1 to a win multiplier

| File | What it holds |
| --- | --- |
| `game_config.py` | Pays, wild multiplier tables, bonus tiers (Cover-Up 10 spins and 1 colour, Super Cover-Up 8 and 2, Blackout 12 and 3), the ten modes |
| `gamestate.py` | How a round plays: main spin, feature spins, the Cover-Up free spins |
| `game_executables.py` | Covering rules: which colours are covered, the needle, the win multiplier |
| `game_events.py` | The `coverUp` event the shell reads |
| `game_optimization.py` | How each mode's 96.70% is split, and the lean towards profitable rounds |
| `make_reels.py`, `reels/` | Reel strips (the CSVs are what the game uses) |
| `run.py` | Simulate, optimise, write files |

## Running it

```
git clone https://github.com/StakeEngine/math-sdk && cd math-sdk     # set up as its README says
cp -r <this folder> games/dnl_bad_ink
sh games/dnl_bad_ink/run_all.sh
```

`run_all.sh` writes the compressed books, optimises one mode at a time (retrying a mode
that fails to converge), then runs the SDK's upload checks. The upload files land in
`games/dnl_bad_ink/library/publish_files` (about 390 MB; not kept in this repo).
On two cores it takes about 45 minutes. `run.py` has options for doing one part or one mode.

Then, from this repo:

```
python3 tools/check-maths.py <math-sdk>/games/dnl_bad_ink/library
python3 tools/export-dev-books.py <math-sdk>/games/dnl_bad_ink/library games/bad-ink
```

Rounds are seeded: the same code gives the same books every time. 100,000 rounds for the
main game and each chance feature, 50,000 for each buy.

## Last full run (29 December 2026)

The SDK's upload checks pass. One Stake risk check fails, on Max Ink alone, as on Max Husband in the two Husband games: it is a
chance at the max win (1 in 33), so it pays 10,000x or more on over 1% of rounds. Failing a risk check lowers the bet limits the
mode is given (docs/MATHS-RULES.md); it was Dylan's choice for the Husband line ("a chance to Max win") and is kept here.
`tools/check-maths.py` on the optimised tables (`zero %` is rounds paying nothing, `profit %` is rounds paying more than the mode costs):

```
mode       cost    rtp %  zero %  profit %  hit 1 in  1000x 1 in  max win 1 in   top x   books
base          1   96.700    66.1      13.9      2.95      39,685    25,000,015   50000  100000
boost         3   96.700    66.1       8.9      2.95       5,500     7,246,381   50000  100000
blood         6   96.700    68.5       4.5      3.17       1,081     2,252,252   50000  100000
crown        20   96.700    49.2       2.3      1.97         125       357,143   50000  100000
attack      250   96.700     0.0      29.7      1.00          33        20,000   50000   50000
spins      1000   96.700     0.0      32.9      1.00           3         5,000   50000   50000
maxh       2000   96.700     0.0       3.2      1.00           8            33   50000   50000  (the risk check above)
swarm       100   96.700     0.1      22.1      1.00         348        50,000   50000   50000
super       300   96.700     0.0      36.4      1.00          25        16,667   50000   50000
mystery     500   96.700     0.0      24.2      1.00           6         9,804   50000   50000
```
