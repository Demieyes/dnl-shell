# Dumpster Fire: game brief (draft, 12 Dec 2026)

**Theme:** a scrappy raccoon and a burning dumpster. Comedy, flat cartoon art.
**Mascot:** the raccoon (video clips: idle, win, bigwin, letdown, tease). Stands right of the board on desktop; not shown on mobile.

## Board and pays
- 7 columns x 5 rows, pay anywhere: 8 or more of the same symbol anywhere on the board pays.
- Winners burst, symbols above fall, new ones drop in (a tumble). Repeats until no win.
- Symbols, high to low: golden bin, donut, fish skeleton, pizza, caps A K Q J 10. Scatter: burning dumpster. Multiplier: petrol can.

## The fire multiplier
- Base game: the multiplier starts at 1x each spin and grows with every tumble; it applies to that tumble's win.
- Free spins: the multiplier never resets for the whole bonus.
- Petrol cans land with a value and add it to the multiplier when a win happens.

## Bonuses (same nine-feature ladder as the studio template)
- 4, 5, 6+ scatters: three tiers of free spins. Top tier pays at least 1,000x and at least 2x its buy price.
- Max win 50,000x, reachable in every mode. RTP 96.70%. "Not harsh" maths.

## Carried over from Vampire Husband (docs/STUDIO-RULES.md)
Every play-flow rule applies unchanged: choose, confirm, press spin; bought feature stays selected; turbo two speeds and
off into every bonus; click anywhere to hurry; skip button in the gap with big-win warning; banners from 10x only;
no spin-start sound; count-up taps; seven preview sizes; mobile without character.

## Quality gate
docs/TOP-GAMES-STUDY.md, "Quality gate": run at every art and animation step.

## Still to build
- Tumble / pay-anywhere board in the shell (new: the shell only has spinning reels).
- Maths in the Math SDK (scatter-pay tumble game) and optimiser run to 96.70%.
- Board motion: staggered drop, dim, swell, burst, flying multiplier.
- Special clips for the scatter and the petrol can that leave the cell.
- Background, frame, logo, menu cards, intro cards, big-win scenes, bonus scene and raccoon bonus outfit (Layer spend, not yet quoted).
- Sounds.

## Status, 12 Dec 2026 (afternoon)
- Symbols: six picture symbols layered by Layer (Seedream 5 Pro Layerize); all eleven animated with the LLM2D symbol template.
- Scatter and petrol can have their own clips (`source/anim/specials.ts`): idle, win, and one that leaves the cell
  (scatter `trigger`, 2.5 s, event `roar`; can `boost`, 2.0 s, event `fire`). Lint: no blocking findings.
  The blind describe-back check has not been run on any clip yet.
- Maths first draft in `maths/dumpster-fire` (runs in the Math SDK; not tuned, no optimiser run yet):
  tiers 4/5/6 scatters = 10/12/15 spins starting the fire multiplier on 1x/3x/10x; fire +1 per tumble; cans add their value
  when they land; base game resets the fire each spin, free spins never do. New event `fireBoost`.
  Raw readings (6,000 rounds, forced shares, not RTP): base game about 0.6x a spin; 4-scatter bonus about 70x; 5-scatter about 108x.
- Raccoon clips: idle and win compressed; letdown, tease, bigwin still to do.
