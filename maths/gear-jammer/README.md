# Gear Jammer (working title): brief and maths model, 25 December 2026

A slot for people who spin. Dylan: "less bonus options more random special spins". Assumed (he skipped the questions): trucker theme
(gym was the first pick, but Swoll and Gym Rat already hold it on Stake), 10,000x max win. The name still needs Engine's own check.

- **Board:** 6x5, 8 or more of a kind anywhere. Wins fall away, new symbols drop in.
- **Gears:** every winning drop shifts up: x1, x2, x3, x5, x8, x15, x30, x60, x100. Back to first at the next spin.
- **Special spins:** any spin, about 1 in 8, shown before the reels land. Nothing carries over between spins (Engine rounds stand alone).
  - AIR HORN blows two or three kinds of low symbol off the board, up to three times
  - NITRO starts in x2, x3 or x5, with a win on the board
  - TOW HOOK drags in 2 to 4 wilds
  - FULL LOAD dumps 8 to 11 of one symbol
  - CONVOY is all four at once
- **One bonus:** NIGHT HAUL, 4 or more bonus symbols, 8 free spins, the gear never drops back.
- **Short menu, three cards:** CB RADIO (3x a spin, special spins far more often), CONVOY (one spin, about 40x), NIGHT HAUL (100x).
- **Trucker:** stands on the right, faces the board, pulls the horn, shifts, throws the hook.

`proto.c` is a fast model of these rules, not the release maths: the Math SDK build comes next and brings each mode to exactly 96.70%.

```
rtp 1.0040  plain 0.179 special 0.425 bonus 0.400  sd 15.0
hit 1 in 3.09  profit 11.0%  bonus 1 in 156 avg 62.2x  spins with 10+ nothing before 1.6%
>=10x 1 in 70  >=50x 1 in 419  >=100x 1 in 820  >=500x 1 in 8608  >=1000x 1 in 46838  >=10000x 1 in 0  
horn: 1 in 24, wins 76%, avg 1.06x
nitro: 1 in 30, wins 94%, avg 5.69x
hook: 1 in 32, wins 90%, avg 1.48x
load: 1 in 62, wins 96%, avg 4.06x
convoy: 1 in 399, wins 100%, avg 31.05x
drops: 0:67.96% 1:23.14% 2:6.29% 3:1.88% 4:0.55% 5:0.14% 6:0.03% 7:0.01% 
```
