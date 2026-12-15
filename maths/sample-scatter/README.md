# Sample Scatter: the DNL scatter template maths

6 columns x 5 rows. 8 or more of a symbol anywhere pays; winners tumble. Multiplier bombs (M) never pay or tumble:
when a winning sequence ends, every bomb on the board is added up and multiplies its win. In free spins the bombs
add to a total that never resets, and the total multiplies. Super bonus symbols (Z) count as bonus symbols and,
when a bonus starts, pay at once: 1 = 100x, 2 = 500x, 3 = 5,000x, 4 = 50,000x. The nine-feature DNL ladder.

Built 15 December 2026: every mode 96.700%, max win 50,000x in every mode, Stake's risk checks 6 of 6,
`tools/check-maths.py` PASS.

| mode | cost | what it is | hit 1 in | profit % |
|---|---|---|---|---|
| base | 1x | main game | 2.70 | 10.9 |
| boost | 3x | free spins about 7x as often | 2.81 | 6.6 |
| blood | 6x | every bonus is Super or Top Free Spins | 3.23 | 3.5 |
| crown | 20x | every bonus is Top Free Spins; spins start with 2-3 double bombs | 6.65 | 4.0 |
| attack | 250x | one spin, 6-8 bombs (x25-x500) | 1 | 29.7 |
| spins | 1,000x | one spin, 9-11 bombs (x100-x500) | 1 | 36.5 |
| maxh | 2,000x | one spin, high symbols, 9-11 big bombs | 1 | 37.2 |
| swarm | 100x | buy Free Spins (4 bonus symbols, total starts at 0) | 1 | 29.1 |
| super | 300x | buy Super Free Spins (5, total starts at x35) | 1 | 41.4 |
| mystery | 500x | always a bonus | 1 | 29.9 |

Top Free Spins (6 bonus symbols, total starts at x60) always pays at least 1,000x.

Build: `sh games/dnl_<id>/run_all.sh` from the math-sdk folder (PY=env/bin/python). Re-measure with `quick.py` and
update the averages in `game_optimization.py` after any change to reels (`make_reels.py`), pays or bombs.
