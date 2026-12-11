# Status, 11 December 2026

## Checked

- The Web SDK `lines` sample runs against books simulated from the Math SDK `0_0_lines` sample (2,000 rounds per mode, no optimisation step).
- The shell plays the same maths: main game, ante mode, bought bonus, title card, bonus scene, win banner, summary card, return to main game. Walked in a headless browser at 1440 x 810 and 430 x 932 with no console errors and no requests to outside hosts.
- `pnpm build` produces a static folder with relative paths. No dev code is in it.

## Control bar

- The bar is the Vampire Husband bar (measured from Vampire Bride): same positions, sizes, icons, Titan One and Rubik faces, bet, autoplay and menu pop-ups. Its red follows each game's primary colour.
- It has not been compared side by side with the live Bride or Voodoo Doll in this repository. The rest of the shell (features menu, rules page, cards) still uses the first-pass look.

## Not done or not verified

- Not run against Stake Engine's RGS. Local play uses a stand-in (`apps/shell/src/dev/localRgs.ts`).
- All art is placeholder. There is no audio and no character clip, so sound and clip switching are untested.
- Timing is not tuned against the live games. Screen recordings are needed.
- Symbols animate with a layered swell, not the depth-mesh tilt of the existing build.
- Character clips use WebM with alpha, which Safari does not play; it shows the poster instead.
- The sample maths has two features, so the six-card menu has only been seen with two cards.
- Only the lines maths events are handled. Each other model in the maths library needs its events added.
- English only. Social-casino wording covers the control bar and feature cards only and is not checked against Stake Engine's rules.
- No replay mode check, no skip-bonus option, no loss or single-win limits in autoplay.
- `pnpm check` reports 7 type errors, all inside the copied SDK packages.
- The SDK's default bet-mode data leaves unused URL strings in the bundle. Nothing requests them.
- Stake Engine's AI review prompt and logged-in approval checklist have not been run or read.
