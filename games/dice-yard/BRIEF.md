# Dice Yard: brief (Dice Studios' first game; choices by DiceDad and Dylan, 28 Dec 2026)

**Decided**
1. **Name:** Dice Yard. Studio: Dice Studios.
2. **Character:** Farm Dad (option C): dice head, orange jacket, cream vest, dad belly, cargo shorts, socks and orange sandals, a grumpy
   brown hen under one arm, a golden egg held up in the other hand. Layer file `da2a5081-1863-4866-8fbe-3a6c4d67fbc3`.
   His dice head is the studio's: it stays in every game, the rest of him changes.
3. **Bonus:** eggs, hold and win. Every egg doubles its tile. Then coins roll, each paid times its tile.
4. **Wheel:** a wagon wheel or tractor wheel.
5. **Pay symbols:** dice in different colours.
6. **Volatility:** lower ("id rather lower volatility but whatever works").

**Ours to settle, unless he says otherwise**
- Farmyard at sunrise; the inside of the hen house at night in the bonus. Orange and cream.
- Nine dice, each with its own face and attitude, not nine recolours (Engine calls recolours and plain sets "low quality assets").
  Highs: golden, chrome, wooden, hay. Lows: red, blue, green, purple, brown. Wild: a dice with WILD on it. Bonus: a cracked egg with BONUS on it.
- Max win 10,000x. Options (Dylan, 29 Dec 2026): Extra Eggs 3x, Egg Bonus 100x, Super Egg Bonus 300x, Hen Stampede 50x a spin (always wins; stays on until the player turns it off, Dylan 29 Dec 2026; it took the place of Max or Nothing).
- Star symbol: the egg. Entrance: he skids in on a wheelbarrow. Into the bonus: a stampede of hens crosses the screen.

**Maths:** built and passing, see `maths/dice-yard/README.md`.
**29 Dec 2026, Dylan:** a third arm showed in one clip (the sneeze): recut. His clips now cut straight from one to the next (`character.cut`), so two of him
are never drawn at once. Max or Nothing out, Hen Stampede in. Nothing goes to Engine until he says so.
**Teases (Dylan, 29 Dec 2026: "Game needs teases"):** the reels slow from 4 eggs down (it was 5: 1 spin in 145, nobody saw it), the eggs jump, a sign
counts what is missing; LAST SPIN in the bonus, eggs one by one; the last coin rolls on alone; the golden hen looks in on every stampede and sometimes comes.
None of it changes what a round pays.
**DiceDad, 29 Dec 2026** (after watching it played: "it's so fire"): one more feature spin, "the whole board is 64x and it's full screen coins", "a degen spin", max win 20x the
spin's price, "like Duck Hunters mixed with Razor Returns". Built as Bumper Crop, 500x. He also wrote "like duck hunters 128x": we kept the 64 he asked for first.
**DiceDad, 29 Dec 2026:** coins are bronze, silver or gold by what they are worth, in every coin roll (source/tools/make_coins.py; shell/Yard.svelte metal()).
**Dylan, 29 Dec 2026, evening:** clips recut with their in-betweens back and lined up (tools/check-joins.py), he straightens up out of a tease, an idle act and a landing for every dice (0.5.0).
**DiceDad, voice note, 29 Dec 2026:** "x64" over "$32.00" read as 32 times 64. A paid nest shows its number and what its coin was worth; the pay jumps out as "+$32.00" (0.6.0).
**Dylan, 29 Dec 2026, night:** he stands further in, his arm over the board frame, hand and egg never off the edge (`shift`, `gapFit`, `portraitIn`). Every dice has a big movement of its own all the time and a hop runs over the board every 6.5 s (game/idle.svelte.ts BigIdle, `idleWave`). The yard moves (shell/FarmLife.svelte, source/tools/make_farm.py): scarecrow in full view, his dice head spins, clouds, sun rays, chimney smoke, hen and chick; lantern and wheel in the bonus (0.7.0).
