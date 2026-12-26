# Hot Mess maths

6 columns x 5 rows. 8 or more of a symbol anywhere pays; winners tumble. Pepper bombs (M, x2 to x2,500) land only in free
spins and in Bomb Bite. They never pay or tumble: when a winning sequence ends, every bomb on the board is added up and
multiplies its win. In Extra Hot and Ghost Pepper the bombs add to a total that never resets. No retriggers.

Built 26 December 2026: every mode 96.700%, max win 25,000x, Stake's risk checks 6 of 6, `tools/check-maths.py` PASS.

| mode | cost | name | profit % | 1,000x 1 in | max win 1 in |
|---|---|---|---|---|---|
| base | 1x | main game (a win 1 in 2.32) | 16.5 | 37,005 | 6,250,001 |
| boost | 3x | Extra Spicy | 6.5 | 14,663 | 2,083,334 |
| attack | 30x | Bomb Bite: one spin, 3 to 6 bombs | 40.2 | 41,107 | 83,333 |
| swarm | 100x | Medium Heat (4 bonus symbols) | 31.4 | 1,267 | 25,000 |
| super | 250x | Extra Hot (5) | 35.1 | 40 | 8,333 |
| ultra | 500x | Ghost Pepper (6) | 41.5 | 9 | 3,333 |

In the main game: Medium Heat 1 in 330, Extra Hot 1 in 2,200, Ghost Pepper 1 in 12,000. Extra Spicy: 60, 450, 3,500.

Build: `sh games/dnl_hot_mess/run_all.sh` from the math-sdk folder (PY=env/bin/python). `tune.py` tries reel settings.
