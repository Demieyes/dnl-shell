# Status, 11 December 2026

## Latest (end of 11 December)

- Vampire Husband was submitted to Stake Engine: front end, maths (ten modes, 96.70%, 50,000x, Royal Bat Swarm pays at least 1,000x), tile pictures and the game details text. It loads and plays on Engine's preview. What Engine's review says is not known yet.
- Since the notes below were written the shell gained: the Bride-size board, the animated DNL intro, Bride-layout start and total-win cards, the bat wipe, tease glow and camera push, scene life, per-symbol idle moves, the animated info page, instant stop and click-to-hurry, the skip button in the gap above the bar, turbo off into every bonus, banners only from Nice Win size, and the let-down clip. Art, audio and character clips are real, not placeholder. Where a line below disagrees with this, this is right.
- The studio is set up for a second game: `docs/STUDIO-RULES.md`, `docs/PLAYBOOK.md`, `docs/NEW-GAME-BRIEF.md`, and the tools `new-game`, `package-release`, `make-media`, `make-game-details`. A scaffolded test game loaded at all seven Stake sizes with no errors and was then removed.

## Checked

- The Web SDK `lines` sample runs against books simulated from the Math SDK `0_0_lines` sample (2,000 rounds per mode, no optimisation step).
- The shell plays the same maths: main game, ante mode, bought bonus, title card, bonus scene, win banner, summary card, return to main game. Walked in a headless browser at 1440 x 810 and 430 x 932 with no console errors and no requests to outside hosts.
- `pnpm build` produces a static folder with relative paths. No dev code is in it.

## Vampire Husband on its own maths

- `maths/vampire-husband` is the first full DNL maths game: 5x4, 1,024 ways, walking-wild bats, all nine ladder features, pays in 0.1x steps. Every mode is 96.700% from the optimised tables and reaches 50,000x. The Math SDK's upload checks pass on the compressed books and Stake's risk checks pass 6 of 6. Table in `maths/vampire-husband/README.md`; the rules it was built to are in `docs/MATHS-RULES.md`.
- The shell plays it. `tools/check-screens.mjs` now buys the slot-7 bonus, then plays one round of every other bought feature and one chance-feature spin. Vampire Husband passes at 1440 x 810 and 430 x 932 with no console errors and no outside requests.
- Bats lift off, fly one reel left (or away from reel 2) before each free spin and hold their cell over the spinning reel. Wilds and bonus symbols bump when they land, and symbols outside a win dim while it plays. Three or more wins on a spin are shown together.
- Skip bonus: a button under the reels during free spins settles the rest of the bonus and goes to the summary card. The screen walk presses it on two features.
- Win banners on a bought round now only show from twice the price paid.
- Profit share (rounds paying more than they cost): main game 15%, Bonus Boost 9%, Blood Moon 5%, Royal Hunt 3% (kept as the high-risk feature), buys 23 to 41%. Not uploaded to Stake Engine: the upload files are built but have not been through Stake's own site.
- Feature cards 2 to 6, 8 and 9 are new paintings (Layer). They were made from a written description, so the groom looks slightly older than on cards 1 and 7.

## Matched to the live games

From a phone recording of Vampire Bride and Voodoo Doll (main game only):

- A win darkens the whole board, lights the winning symbols with a soft halo and shows the amount in the middle, as the Bride does. No boxes round symbols.
- The bonus start card is the first Husband build's: the bonus's picture in a gold frame, its title lettering across the bottom, one line on what is coming, "tap to start".
- Reel stop sound lifted from the same recording.
- Not compared, because the recording does not show them: the bonus round, big-win banners, the bonus menu, the info page, normal-speed spins.

## Demo build

- `DNL_GAME=<id> node tools/build-demo.mjs` makes a demo of a game: the real shell and maths, played from the 150 sample rounds per mode in `dev-books`, with pretend money and no server. It carries a "Demo" tag on screen. A normal build contains none of this.
- The Vampire Husband demo is published as a private page for play-testing on a phone. In the page viewer it was only seen to start and reach the loading screen; the check could not draw the reels, so play there is unverified until someone plays it.

## Control bar

- The bar is the Vampire Husband bar (measured from Vampire Bride): same positions, sizes, icons, Titan One and Rubik faces, bet, autoplay and menu pop-ups. Its red follows each game's primary colour.
- It has not been compared side by side with the live Bride or Voodoo Doll in this repository. The rules page and the bonus title, banner and summary cards still use the first-pass look.

## Bonus menu

- `manifest/ladder.js` fixes nine feature slots and their prices for every game: chance 3x, 6x, 20x; feature spins 250x, 1000x, 2000x; bonus buys 100x and 300x; mystery spin 500x.
- The menu shows each feature's art, volatility bolts, name, odds, price and an Activate or Buy button, then a confirm card. A dock under the cards carries base-spin odds, balance and bet.
- Odds on the cards come from `games/<id>/math/mode_stats.json`, written by `tools/export-dev-books.py`. For sample-lines they come from 2,000 unoptimised rounds per mode and are not real odds.
- The sample maths fills two of the nine slots, and its ante costs 2x, not the ladder's 3x. The other seven show as empty cards on the dev server only. Vampire Husband fills all nine.
- Not built: the volatility selector (very low to extreme) and separate odds for each bonus tier.

## Not done or not verified

- Not run against Stake Engine's RGS. Local play uses a stand-in (`apps/shell/src/dev/localRgs.ts`).
- All art is placeholder. There is no audio and no character clip, so sound and clip switching are untested.
- Timing is not tuned against the live games. Screen recordings are needed.
- Symbols animate with a layered swell, not the depth-mesh tilt of the existing build.
- Character clips use WebM with alpha, which Safari does not play; it shows the poster instead.
- Lines and ways events are handled, plus Vampire Husband's `batSwarm`. Each other model in the maths library needs its events added.
- English only. Social-casino wording covers the control bar and feature cards only and is not checked against Stake Engine's rules.
- No replay mode check, no loss or single-win limits in autoplay.
- `pnpm check` reports 7 type errors, all inside the copied SDK packages.
- The SDK's default bet-mode data leaves unused URL strings in the bundle. Nothing requests them.
- Stake Engine's AI review prompt and logged-in approval checklist have not been run or read.
