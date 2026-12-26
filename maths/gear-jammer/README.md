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

**Style (25 Dec 2026, his picks):** the reels are the trailer; a big burly loudmouth trucker leans out of the cab looking back at them; the road rolls by. Reference for the moving screen only: Ghost Moto (Ignite Play).

**Layout (25 Dec 2026, after his Ghost Moto recording):** the truck drives at the viewer, trailer on top as the board, cab below, trucker on the right looking up at the reels. The road never stops, only the low part of the screen moves much, and it speeds up with every gear. Night Haul turns it to night: headlights, flames from the stacks. Art in `games/gear-jammer/source/art/`; `preview.py` there makes the moving phone preview.

The release maths is the Python here (run_all.sh, about 10 minutes): four modes at 96.70%, Engine's risk checks 6 of 6, up to $1,000 a spin. CONVOY is 30x and NIGHT HAUL 65x, what they are worth on their own. Odds of the last run:

```
base rtp 0.9670 win 1 in 3.22 profit 11.3% {10: 68, 50: 211, 100: 1353, 500: 7937, 1000: 41389, 5000: 932903, 10000: 1000000}
boost rtp 0.9670 win 1 in 2.11 profit 14.9% {10: 29, 50: 72, 100: 258, 500: 2973, 1000: 32516, 5000: 163696, 10000: 333333}
attack rtp 0.9670 win 1 in 1.00 profit 37.8% {10: 1, 50: 5, 100: 47, 500: 51144, 1000: 66667, 5000: 66667, 10000: 66667}
swarm rtp 0.9670 win 1 in 1.00 profit 15.8% {10: 1, 50: 6, 100: 7, 500: 79, 1000: 938, 5000: 14023, 10000: 15385}
```

`proto.c` is the fast model the rules were tuned with:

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

## The rules now: hitching wilds (25 Dec 2026, "Yea")

The gear ladder above is gone. After his Ghost Moto recording ("can we copy the same type of wild mechanic that moto was"): **loaded wilds** (W, tow hooks, x2 to x100) and the **Big Rig** (R, starts on x2 to x5), which chains up every loaded wild and adds its number; they stay as plain wilds (P). The rig is never cleared by a win. Its number multiplies the win and speeds up the road. NIGHT HAUL has it from the first spin, keeps its number, moves it each spin, 2x2 from x20 (counts as two wilds; as four the drops never ended). NITRO brings the rig and doubles it, TOW HOOK drags in 1 or 2 loads of up to x10.

Prices: CB RADIO 3x, CONVOY 100x, NIGHT HAUL 85x. `proto2.c` is the fast model, the Python the release build (`run_all.sh`), `replay_check.py` plays the published rounds as the shell does (120,000 rounds, 690,083 wins, 0 wrong). Engine's risk checks 6 of 6, up to $1,000 a spin. Odds (`odds.py`):

```
base rtp 0.9670 win 1 in 2.73 profit 9.0% {10: 56, 50: 307, 100: 1661, 500: 7961, 1000: 29065, 5000: 1000000, 10000: 1000000}
boost rtp 0.9670 win 1 in 1.88 profit 10.9% {10: 22, 50: 89, 100: 397, 500: 2914, 1000: 9683, 5000: 333333, 10000: 333333}
attack rtp 0.9670 win 1 in 1.00 profit 19.9% {10: 1, 50: 4, 100: 5, 500: 23, 1000: 245, 5000: 19126, 10000: 20000}
swarm rtp 0.9670 win 1 in 1.00 profit 19.0% {10: 1, 50: 5, 100: 6, 500: 36, 1000: 317, 5000: 11642, 10000: 11765}
```

## Ghost Moto's six options and the truck that grows on the spot (25 Dec 2026, later)

Dylan: "copy the same bonuses and such from moto. Same thing with the bigger wilds too. Dont make a screen for the special spins".

| option | mode | price | what it is |
|---|---|---|---|
| CB Radio | boost | 3x | bonuses about 3 times as often, 2 in 5 spins special |
| Loaded Up | attack | 100x | one spin, at least 3 loaded wilds |
| Pedal Down | spins | 1,000x | one spin, only loaded wilds, Big Rigs and blanks (X); 8 wilds pay as H1; always wins |
| Night Haul | swarm | 100x | 8 free spins, more loaded wilds; a rig that comes in stays |
| Long Haul | super | 300x | starts with one Big Rig |
| King of the Road | ultra | 500x | starts with two; each hooks the loads nearest to it, their numbers add up |

4, 5 or 6 bonus symbols start the three bonuses. A rig is one wild at any size and never falls: the others drop past behind it. At x20 it takes up 2x2 at once, over its neighbours, before the win is counted. No bonus symbols in a bonus. 6 of 6 risk checks, up to $500 a spin; 0 wrong in the replay. Each bonus has strips of its own (FR4 to FR6). Odds:

```
base rtp 0.9670 win 1 in 2.63 profit 8.3% {10: 85, 50: 267, 100: 671, 500: 7985, 1000: 29126, 5000: 542143, 10000: 1000000}
boost rtp 0.9670 win 1 in 1.90 profit 10.6% {10: 30, 50: 86, 100: 187, 500: 2572, 1000: 9709, 5000: 311868, 10000: 333333}
attack rtp 0.9670 win 1 in 1.00 profit 20.2% {10: 1, 50: 4, 100: 5, 500: 25, 1000: 239, 5000: 18517, 10000: 20000}
spins rtp 0.9670 win 1 in 1.00 profit 23.7% {10: 1, 50: 1, 100: 1, 500: 3, 1000: 4, 5000: 30, 10000: 500}
swarm rtp 0.9670 win 1 in 1.00 profit 19.7% {10: 1, 50: 5, 100: 5, 500: 28, 1000: 296, 5000: 9965, 10000: 10000}
super rtp 0.9670 win 1 in 1.00 profit 17.3% {10: 1, 50: 1, 100: 1, 500: 6, 1000: 15, 5000: 2402, 10000: 3333}
ultra rtp 0.9670 win 1 in 1.00 profit 34.4% {10: 1, 50: 1, 100: 1, 500: 3, 1000: 6, 5000: 1644, 10000: 2000}
```

**Still to do in the game:** a top symbol of its own (H1 is the air horn as a stand-in), clips for the trucker and the symbols, sounds and music (his audition first), intro films, full guideline check, Engine name check. Private demo page: claude.ai artifact 3224325f-3d27-4a14-b4d3-52bbbc1dd0bf.

## A big truck pays big (25 Dec 2026, evening)

Dylan: "2 huge wilds and it still paid less than the bonus cost. A big multi should be around 30-50x and pay big. Especially 2 of them on the same board." Before this, trucks went 2x2 in most bonuses and two thirds of those paid under the price. This replaces the numbers above:

- A rig grows at **x30** (Pedal Down x100), so it is rarer, and counts as **2 wilds** at 2x2.
- It never stands on a dead board: if it grows and nothing wins it drops a load (`dump()`, the fullLoad event), and each later spin starts with a win. In Pedal Down it brings the wilds up to 10 (`pile()`).
- High symbols pay more, loads are mostly x2 to x5 with a real chance of x25 to x100 (`FAT`). Loaded Up has at least 2 loads.
- `big_check.py` measures it by the published weights; run it after any change. Simulate `ultra` on its own (`only=ultra`), it runs out of memory beside the others.

Risk checks 6 of 6, up to $500 a spin, 0 wrong in the replay.

```
base rtp 0.9670 win 1 in 2.52 profit 5.6% {10: 73, 50: 312, 100: 1756, 500: 5497, 1000: 17641, 5000: 278143, 10000: 1000000}
boost rtp 0.9670 win 1 in 1.59 profit 7.9% {10: 42, 50: 102, 100: 251, 500: 1819, 1000: 6968, 5000: 112155, 10000: 333333}
attack rtp 0.9670 win 1 in 1.00 profit 21.2% {10: 1, 50: 4, 100: 5, 500: 30, 1000: 399, 5000: 18131, 10000: 20000}
spins rtp 0.9670 win 1 in 1.00 profit 27.3% {10: 1, 50: 1, 100: 1, 500: 2, 1000: 4, 5000: 86, 10000: 500}
swarm rtp 0.9670 win 1 in 1.00 profit 15.5% {10: 1, 50: 6, 100: 6, 500: 20, 1000: 111, 5000: 7690, 10000: 10000}
super rtp 0.9670 win 1 in 1.00 profit 25.9% {10: 1, 50: 1, 100: 2, 500: 6, 1000: 11, 5000: 2522, 10000: 3333}
ultra rtp 0.9670 win 1 in 1.00 profit 19.5% {10: 1, 50: 1, 100: 1, 500: 5, 1000: 6, 5000: 237, 10000: 2000}

base    none 1 in 1.0: median 0x, pays the price back 8% | one big 1 in 1797.9: median 78x, pays the price back 100% | two big 1 in 3892857.5: median 10000x, pays the price back 100% | its number, median 44
boost   none 1 in 1.0: median 0x, pays the price back 8% | one big 1 in 450.3: median 149x, pays the price back 100% | two big 1 in 1213940.6: median 10000x, pays the price back 100% | its number, median 38
attack  none 1 in 1.2: median 30x, pays the price back 12% | one big 1 in 6.2: median 282x, pays the price back 70% | its number, median 42
spins   none 1 in 1.2: median 357x, pays the price back 12% | one big 1 in 5.7: median 2226x, pays the price back 100% | two big 1 in 5541.7: median 10000x, pays the price back 100% | its number, median 146
swarm   none 1 in 1.1: median 33x, pays the price back 5% | one big 1 in 8.0: median 419x, pays the price back 90% | two big 1 in 1080000.0: median 10000x, pays the price back 100% | its number, median 40
super   none 1 in 1.5: median 71x, pays the price back 3% | one big 1 in 3.0: median 508x, pays the price back 71% | two big 1 in 82666.7: median 10000x, pays the price back 100% | its number, median 42
ultra   none 1 in 1.2: median 141x, pays the price back 5% | one big 1 in 6.3: median 1788x, pays the price back 97% | two big 1 in 435.8: median 2409x, pays the price back 100% | its number, median 41
```
