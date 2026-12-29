# Playbook: making the next game

The steps Vampire Husband took to reach its Stake Engine submission, put in the order to
follow next time, with the wrong turns taken out. Each step says what Dylan decides, what gets
built, and how it is checked. The standing choices are in `STUDIO-RULES.md`.

## How Vampire Husband got here (11 December 2026)

1. A reusable shell was built on Stake Engine's Web SDK and Math SDK, with the first Husband
   build as the only source ported from.
2. The control bar, bonus menu and feature ladder were fixed for every game.
3. Husband's maths was built: 5x4, 1,024 ways, walking-wild bats, ten modes at 96.70%, 50,000x.
4. The shell was matched to Bride and Voodoo Doll from two phone recordings: wins, landing
   sounds, start card, total-win card, wipe, tease, camera push, scene life.
5. Art was redone at Layer's top quality: 11 symbols, bonus scene, banners, petals, lettering.
6. Music and sounds were picked by ear over several rounds.
7. Feedback rounds: symbols easier to see, instant stop, Royal bonus pays at least 1,000x,
   tested at Stake's seven sizes, character standing on the floor, new count-up sound.
8. Packed and uploaded: front end, maths, tile pictures, description. Then a larger board,
   the DNL intro film, the let-down clip and the last play-flow fixes.

## The steps for a new game

### 1. Brief (Dylan, 10 minutes)

`node tools/new-game.mjs <id> "<Title>"` makes the game folder, running on stand-in maths and
placeholder art. Dylan fills in `games/<id>/BRIEF.md`. Nothing else is asked.

### 2. Maths first

- Rewrite `maths/<id>` for this game's mechanic. Keep the ladder, the prices, 96.70%, 50,000x
  in every mode, the top-bonus floor and the round criteria names (`freegame`, `super`,
  `royal`, `wincap`, `basegame`, `0`).
- Run it in the Math SDK one mode at a time (`run_all.sh`), then
  `python3 tools/check-maths.py <library dir>`. All modes must pass, and the SDK's own
  `run.py publish` must report Stake's risk checks 6 of 6.
- `python3 tools/export-dev-books.py <library dir> games/<id>` gives the shell its rounds. Then `tools/check-teases.py <id> <library dir>` (the SDK's python).
- New events the mechanic needs are added to `apps/shell/src/game/bookEventHandlerMap.ts`.
- Dylan decides: nothing, unless a number in the brief cannot be met.

Lesson: a floor or guarantee added late (the 1,000x Royal) can fail Stake's tail check. Put
every guarantee in before the first full run.

### 3. `game.js`

Rewrite every themed line: features, rules, bonus names, tier lines, palette, idle moves,
what drifts down the scene. The rules text must describe what the maths does, nothing more.

### 4. Art, in this order (Layer, top quality, his yes before each spend)

**Symbols, since 27 December 2026** (Hot Mess, Captain Squawk; 5.1 units for the whole set, was 20.4):
1. Character first, on white, as a file on Layer.
2. One run: GPT Image 2.6 Sunburst, 2048 x 1536, quality high, the character as `reference_image`: a grid of 4 x 3 cells, one symbol each.
   Ask for: "drawn by the same artist, hand-inked 2D cartoon, flat solid colours, ONE hard-edged darker shadow shape, an even very thick
   near-black outline, big simple chunky silhouette, recognisable at 60 pixels". Forbid: gradients, gloss, glow, 3D, facets, texture, small
   details, badges, drop shadows. Give each low symbol its own shape, prop and expression.
3. `python3 tools/cut-symbols.py <id> <sheet> 4 H1,H2,...` then `node tools/make-mobile.mjs <id>`.
4. `python3 tools/check-art.py <id>`, and look at `release/<id>/art-contact.jpg`. Show Dylan before anything else is built on them.
5. Win moves are the shell's own (`react` in game.js), so new art needs no new clips.
6. `source/deck.json`, then `tools/make-deck.py`, `tools/make-digits.py`, `tools/make-buy-coin.py`, a `ui/deck-frame.webp` nine-slice of the
   board's frame, and `tools/make-intro-film.py` (filmed from the game).

| What | Slots |
|---|---|
| Character: one full-figure picture, then clips | `character/*` |
| Main scene, wide and upright; bonus scene from it | `backgrounds/*` |
| 4 high symbols, wild, bonus, 5 lows | `symbols/*` |
| Reel frame | `frame/reels.png` |
| Logo, feature lettering, tier lettering, total win | `titles/*` |
| Six win banners | `banners/*` |
| Nine feature cards, two callouts | `cards/*` |
| Wipe creature, drifting pieces, bushes, garland, card frame | `decor/*` |

Layer prices seen on 11 December 2026 (GPT Image 2.6 Sunburst at top quality): 6.8 units for a
1024 x 1024 picture, 10.2 for 1536 x 1024, 9.4 for 2016 x 720, 23.9 for 2560 x 1440. A 5-second
character clip (Seedance 2.5 at 720p) was 39.9. Sound effects were 0.3 a second. Always get
Layer's own estimate before asking for his yes.

- The character comes first because everything else is drawn to match them.
- Clips: idle, win, big win, bonus, let-down. Each is made on a flat green background from
  the idle clip's first frame, used as both first and last frame, then cut out and saved as
  WebM with a see-through background at the idle clip's size.
- Living symbols (as Goat): `python3 tools/make-live-symbols.py frames <id>` makes each symbol's first frame on
  green; one short clip per symbol on Layer (MiniMax H3 Max, 720 x 720, 5 s, first and last frame the same);
  `python3 tools/make-live-symbols.py sheets <id>` cuts the sheets and prints the liveSymbols entry for game.js.
- Low symbols: one object, five pay levels (Dylan, 15 Dec 2026: no 10-J-Q-K-A). Make ONE picture of a
  themed object with a coloured centre in a gold setting (a gem, a rune stone...), cut it out, then
  `python3 tools/make-tier-symbols.py <picture.png> games/<id>/assets/symbols` makes L1-L5: own colour
  per level, gold, gold, silver, silver, bronze setting, 100 to 84 % size. Goat used runes, Captain
  Squawk gems. The symbol check will call them the same shape; that is the point, colour and setting
  tell them apart.
- `node tools/validate-assets.mjs <id> --ship` lists what is still empty or the wrong size;
  `node tools/check-symbols.mjs <id>` checks the symbol set; `node tools/make-mobile.mjs <id>`
  makes the phone copies.

Lessons: paint cards from the character picture, not from a written description, or the
character drifts. Lettering is easiest on a green background, then cut out.

Scene life that stays in the painted sky or sea (game.ambient.clouds, game.ambient.glints): run
`python3 tools/make-scene-masks.py <id> <horizon-wide> <horizon-tall>` to cut the open-sky and open-sea masks
(decor/sky*.png, sea*.png) from the base scene, so masts, sails, palms and rails stay in front. Look at the masks.

### 3c. Parity with Goat (before Engine)

`node tools/check-parity.mjs <id>` checks the game against everything Goat of Valhalla shipped with: title screen
and entrance, a painted and living logo, intro films, all six character clips with their iPhone pictures and the
right clip length (game.character.clipMs), living symbols, resting moves, plates, frame, scene life, banners, win
font, themed tease and bonus opening, control bar, sound. Each game keeps its own theme; the check is that each
kind of life is there. Goat itself scores 29 of 29. Fix every MISSING; decide every CHECK with Dylan.

### 3b. The opening (every game, as Goat of Valhalla)

New games start with `titleScreen: {}` and an `entrance` (tools/new-game.mjs writes both): one full-scene title
screen (animated logo, the character, loading bar, tap to continue), then the entrance. Pick it by theme:
`storm` (the board drops out of a lightning sky, the logo slams, the character is struck in) or `rise` (the board
comes up out of the sea with spray, a cannon fires, the logo swings down on its ropes, the character slides in;
Captain Squawk). The logo itself needs real art (Layer) to look right; the shell animates it.

### 4a. Media, straight after the character and the main scene (before the rest of the game)

As soon as the character picture (with headroom, see-through) and the main scene exist, make the
game's Engine media, before any symbols, frame or code:

```
python3 tools/make-media.py <id>                              tile pictures in Engine's two shapes, bright enough
```

Then on Engine (create the game there first if it has no page yet), Media > Create tile:
- Tile 3:4: background and foreground, the game's name typed in Game Title (2 lines, the widest
  font that stays inside the title guides), Save. It becomes the game cover.
- Wide 16:9: background and foreground (Engine allows no text here), Save.

This settles the game's look and name early and gives Dylan a cover to judge before the build.
Re-run it only if the character or scene changes.

### 5. Sound

- The shared effects are already in the game folder. Only the music is new.
- Make two or three takes of the main music, put them on a picker page, and let Dylan choose
  by ear. Cut the choice to an exact number of bars so it loops. The bonus music is the same
  track about 20% faster at the same pitch.

Lesson: several rounds of AI music and effects were rejected. Offer few, short takes, and
build new effects from sounds he has already approved.

### 6. Check

```
DNL_GAME=<id> pnpm dev                                        (leave running)
DNL_GAME=<id> node tools/check-screens.mjs desktop            every screen, a bought bonus, every feature
DNL_GAME=<id> node tools/check-screens.mjs portrait
DNL_GAME=<id> node tools/check-sizes.mjs                      Stake's seven preview sizes
DNL_GAME=<id> node tools/check-bonus-play.mjs                 skip button, turbo off, click to hurry, let-down clip
pnpm check                                                    only the known SDK type errors may remain
DNL_GAME=<id> node tools/check-guidelines.mjs                 Engine's 52-item checklist, every browser-testable line
node tools/check-parity.mjs <id>                              everything Goat shipped with (living symbols, clips, intro, scene life)
python3 tools/check-wins.py <id> <library dir>                5 wins per mode vs the rules; mystery odds vs the maths
```

All of these must pass before step 7. `docs/ENGINE-GUIDELINES.md` lists the 52 items and how each is met.
Then the harsh final review (`docs/FINAL-REVIEW.md`), then Engine's own AI review prompt
(Start Approval -> Readiness -> AI review). How Goat of Valhalla passed: `docs/GOAT-OF-VALHALLA-FINAL.md`.

Look at the screenshots in `tools/shots` before showing anything. A private demo page
(`node tools/build-demo.mjs`) lets Dylan play on his phone before upload.

### 7. Pack and submit

```
node tools/package-release.mjs <id> <library dir>             front end zip and maths zip, packed for Engine
python3 tools/make-game-details.py <id> <library dir>         the description, with replay IDs
```

Everything lands in `release/<id>/`. The two zips go up and the description is pasted in. The
media is already on Engine from step 4a; check it still matches the finished game.

Lessons from the first submission, now handled by the tools:

- Engine refused a zip with `index.html` inside a folder.
- Covers with the character baked in measured 32% brightness against a 40% minimum, and were
  the wrong shapes.
- Engine says "up to date" when the files uploaded match what it already has.

### 8. After upload

The front end has never been run against Stake's real server from here. Expect the first
Engine test to find things. Each fix ends with a new front end zip from step 7.

## What is still open in the shell

- Safari does not play the see-through character clips; it shows the still picture.
- Only lines, ways and the Husband's bat events are handled. A new mechanic needs its events.
- English only.
- No replay-mode check, and autoplay has no loss or single-win limits.
- The volatility selector in the bonus menu is not built.

## Templates (15 Dec 2026)

`node tools/new-game.mjs <id> "<Title>"` starts a 5x4, 1,024-ways game (from Vampire Husband).
`node tools/new-game.mjs <id> "<Title>" --template scatter` starts a 6x5 pay-anywhere tumbling game from Sample Scatter
(games/sample-scatter, maths/sample-scatter): multiplier bombs that add up at the end of a tumble sequence, a total
multiplier in free spins, super bonus symbols that pay 100x / 500x / 5,000x / 50,000x when a bonus starts, the full
ladder, title screen and entrance. The shell turns it on with `board: { kind: 'tumble', bombs: { superSymbol: 'Z' } }`.
Its maths passes as it stands (96.70% every mode); a new game rewrites names, art and sound, and re-runs the maths only
if it changes pays, reels or bombs.

## The last step of every build (Dylan, Dec 23 2026)
Finish the media, put the game on Engine as an unsubmitted test version, and stop. Never press Start Approval without his yes.
1. In-game media: `source/tools/make_titles.py` (lettering) and `make_cards.py` (cards, intro films) in games/wicker-husband are the free way: the game's own art, no credits.
2. `make-media.py`, `package-release.mjs`, `make-game-details.py`. Tile art carries no words (see `plain_cap.py`).
3. Split into parts; one Join bat unpacks and starts three helpers (front end, maths, media). Engine's own pages take the files from them, tile pictures included.
4. Wide tile: slide the character down and enlarge him so his legs reach the bottom edge.
5. Publish in Files makes test version 1. Check the Math page says Ready, then Play Game and spin once.
A full-screen game running as administrator (League of Legends) seemed to block clicks on his PC.

### Weight (every game)

`package-release.mjs` shrinks the art and runs `tools/check-weight.mjs`; see STUDIO-RULES, "Loading, bonus scene, symbols".
Pick each symbol's `react` move once the symbols are drawn, and paint the bonus scene before the bonus is judged.
