# Studio rules

Every choice Dylan made while Vampire Husband was built, 11 December 2026. They hold for every
DNL game unless he says otherwise for one game. The shell already does everything under
"Built in"; a new game gets it without work. "Per game" is what has to be made again each time.

## The bar

- A game must play like Vampire Bride and Voodoo Doll, his published games. A build that does
  not match their quality is not shown to him.
- Code is written fresh. Nothing is copied from the published builds' code. The first Vampire
  Husband build made with Claude is the one allowed source to port from.
- He cannot hear or see a build through Claude, so anything judged by ear or by motion is said
  to be unverified until he has played it.

## Play flow (built in)

- Features: choose, confirm, then press spin. Nothing starts or is bought at once.
- A chosen feature stays chosen until it is switched off, so it can be repeated.
- No pop-up at the top of the screen when a mode is switched on or off.
- A bonus that is won does not start on its own, and the game does not return on its own
  after a bonus. The player presses to move on.
- Autoplay stops when a bonus is spun in.
- Turbo has two speeds, each a different colour. Turbo switches off on the way into every
  bonus, spun in or bought.
- Special pop-ups (bonus start, special spins) are not sped up by turbo and hold long enough
  to be read.
- A press on the spin button, the space bar or anywhere on the scene during a round stops the
  reels at once, teasing or not, and hurries the rest of that spin. Spam-clicking works, in
  the main game and in a bonus. It never changes the result.
- A press only ever hurries the one spin it was made in. The next spin (the next free spin in
  a bonus, or the next autoplay spin) starts at its normal pace, never at turbo, until the
  player presses again. A press never starts a spin.
- Skip bonus: a button in the gap between the board and the bar. It asks first, and warns
  when a big win is still to come.
- Big win, for that warning: at least 2x the price of a bought bonus, or 200x the bet for one
  that was spun in.
- Win banners: only when a win reaches the Nice Win size or more, in every mode. A single
  bought spin is only celebrated from twice its price.
- No blue highlight when a button is tapped.

## Look (built in)

- The control bar is the Bride's, exactly, in every game. Only its main colour changes.
- On wide screens the board is as large as the Bride's: the frame runs from just under the
  top of the screen to just above the bar, about half the screen wide.
- The character stands on the floor beside the reels, feet below the screen edge behind
  foreground plants. Never floating. Opposite side from the logo.
- Phones show the board without the character.
- The character faces the board (`character.flip` mirrors him), never covers a symbol, and
  what he holds stays whole on screen (`character.scale` shrinks him to fit; feet stay below the edge).
- The game opens with the animated DNL Studios intro at the Bride's size, then a start screen
  that shows the logo, the max win, the volatility and two features.
- Bonus start card and total-win card use the Bride's layout: the scene blurred and dimmed
  behind, lettering, the trigger symbols, the number of free spins, "Press to continue".
- Entering and leaving a bonus plays a themed wipe (bats for the Husband, roses for the Bride, a ship on a rising sea for the
  parrot: `wipe.tide`). Something of the game moves on screen the whole way: never a plain fade, and never a moment of one flat
  colour (Dylan, 28 Dec 2026: "it just goes kind of blank"). Film it on a phone screen and look at every step.
- The wild says WILD and the bonus symbol says what it gives (FS), in raised lettering with a bevel, a thick side and a dark outline
  in flat steps, never a plain flat word (Dylan, 28 Dec 2026). `tools/letters.py` draws it.
- The symbol that carries the game's feature is the star: bigger than its neighbours, filmed, bursting out over the frame when it acts.
- An effect comes from something drawn in the scene, on every screen shape: no cannon in the phone picture, no cannon blast.
- No amounts of money in intro clips (`NO_MONEY=1`): players use other currencies.
- Win and bonus sounds take turns (`audio.lane`), over a lowered song (`audio.duck`): `node tools/check-sound-overlap.mjs` on the
  main game and every bonus. The bonus has its own song, with its own tune and instruments, not the main one with a layer added.
- The camera pushes in on the reels while a bonus triggers. A teasing reel glows.
- A win darkens the board, lights the winning symbols and shows the amount in the middle.
- Each symbol has its own small idle movement. No board-wide wave.
- Something drifts down the scene (petals for the Husband) and the scene has life: candle
  glow, light rays, creatures crossing the sky.
- The info page is full-screen and animated, in the Bride's layout, and its pictures are
  shown whole.
- The bonus menu needs no scrolling; every card is the same size and every name fits.
- The character reacts: idle, win, big win, bonus trigger, and a let-down (hand to the bridge
  of the nose, shakes head) after five dead spins in a row and after a bonus under 30x.
- Tested at every size Stake Engine's preview offers: Desktop 1200x675, Laptop 1024x576,
  Popout S 400x225, Popout L 800x450, Mobile L 425x812, Mobile M 375x667, Mobile S 320x568.

## Sound (shared files are built in; music is per game)

- Reel and symbol landing sounds match the Bride's and Voodoo Doll's: more thud, less twang.
- Win sound: a soft thud with a mellow note.
- Bonus symbols landing rise in pitch one after another, then a celebration for getting in.
- No sound when a spin starts. No continuous spinning sound.
- The win count-up plays rising taps of the win sound, with no sound at the end.
- The wipe sound starts with the wipe.
- A wild (hammer, bat) already held on the board lands silently on later spins; only a new
  one plays the wild sound, once. Special one-spin buys play it once per new wild.
- Music is instrumental only, simple, on theme, a chill bed. The bonus music is the main
  music played faster unless he asks for something else.
- He dislikes AI-made sound effects. Sounds built from ones he has already approved are the
  safe route. Music and any new sound are picked by him by ear before they go in.

## Maths (per game, to these rules; see also MATHS-RULES.md)

- 96.70% RTP in every mode. Max win 50,000x, reachable in every mode.
- Not harsh: wins and bonuses at a fairly steady rate with big wins now and then. The
  benchmark is an "S tier" rating on bonushunt.gg's Engine rankings.
- The same nine features at the same prices in every game (`manifest/ladder.js`): chance 3x,
  6x, 20x; single spins 250x, 1,000x, 2,000x; bonus buys 100x and 300x; mystery 500x. A game
  names them in its theme and adds its own special mechanic.
- The top bonus (5 bonus symbols) pays at least 1,000x the bet and at least 2x the price
  paid.
- Low symbols are 10, J, Q, K, A, redrawn in the theme.
- Each game's bonus is different from the other DNL games'.

## Art (per game)

- Layer at its highest quality setting. Spending Layer units needs his yes each time, with
  the exact amount.
- Symbols at the Bride's level, made by the fixed process in `SYMBOL-STANDARD.md`. Symbols
  must be easy to see against the reel glass.
- The character keeps the same outfit everywhere, including the tile.
- Painted lightning, fire or energy on the logo and the win banners is never still: it plays
  over the art as a live layer (`tools/make-bolts.py` cuts lightning out of the art; `game.bolts`).
- One design per object across the whole game: the wild (a hammer, a bat) looks the same on
  the reels, in the intro, in every card clip, the bonus menu and the banners.
- Every game has its own win-number style for the money counting up on the board (and the
  banners): themed, easy to read on a phone, catchy, in polished gold with a dark bronze edge.
  Dylan picks the face from options like the rest of the art; it is set as `winFont` in the
  game's game.js and bundled in shell/theme.css (Goat of Valhalla: Germania One).
- Intro video cards have no panel behind them: title on one line, both titles level, the clip
  at the same size on both, a clear gap before the line of text.
- Character clips are video with a see-through background. A new clip starts and ends on the
  idle clip's first frame so it blends.

## Submitting to Stake Engine

- Front end zip: `index.html` at the top of the zip, not inside a folder.
- Maths zip: `index.json`, the lookup tables and the compressed books at the top.
- Tile pictures: two shapes, Tile 3:4 and Wide 16:9. For each, a background (the world, no
  character, no words) and a foreground (the character alone). No game name on any of them:
  he adds the name on Engine. Bright colours: Engine refuses a background under 40%
  brightness.
- The description is the "game details" text in the Bride's layout, pasted as Markdown.

## Life on screen

- Every logo is always moving: it breathes, a shine crosses it now and then (shell/LogoArt.svelte), and a game
  can add its own life behind it (game.logoLife: a fire strip, sparks). Never a logo that only floats.
- Painted fire, smoke or water is never warped in place (skewing a cut-out reads as a bad warp). Fire is a looping
  sprite strip drawn by tools/fx/flames.py over the painting; painted smoke is lifted out of the background, the
  wall filled in behind it, and drifted in slices (games/<id>/source/tools/make_smoke.py).
- A spin moves the moment it is pressed: the wind-up (or a tumbling board's drop-out) runs while the result is
  on its way, and a win's end-round request runs during play, not before it.

## Working with Dylan

- He cannot code. Replies are short, answer first, in plain language.
- He shares tester feedback from his Discord and wants it fixed.
- After each change he gets a fresh front end zip he can upload.

- Character clips are made on a 900 x 1600 canvas with the character at 85% and room above his head, so a raised prop never leaves the frame; every clip starts and ends on the same start frame, and each clip is checked frame by frame for the prop staying the same and staying inside the picture.
- The slow-spin tease (a reel spinning on with the bonus one symbol away) has its own themed animation, never a plain tint: `game.tease` (Goat: 'storm', lightning down the waiting reel, arcs from the bonus symbols already down, the stopped reels in shadow). The character leans in on his tease clip (`character/tease.webm`, looped), and when it lands he goes straight into the bonus reaction; when it misses he is let down.
- Character reactions never cut each other badly: a bigger moment takes over a smaller one (big win over win), a smaller one never cuts a bigger one short, and every change is a short cross-fade.
- Media comes right after the character and main scene are made, before the rest of the game is built (playbook step 4a): make the pictures with `tools/make-media.py`, then in Engine's Media Editor put them on the 3:4 tile with the game's name typed in Game Title (2 lines, widest font inside the guides) and on the 16:9 cover (no text allowed there); save both.
- Every build passes the harsh final review (docs/FINAL-REVIEW.md) before Dylan sees it and before it is submitted: judged against the top 10 Engine games on Stake, any category under 7 fails.
- Opening: a full-scene title screen (logo, character, themed loading bar, tap to continue), then an entrance: the board, logo, character and controls arrive one after another in a themed way (Goat: storm, board drops, logo slams, goat struck in by lightning). Never just appear.
- A number earned by an effect shows when the effect lands, never before (the zapped hammer's multiplier appears as the bolt hits).
- Safari and every iPhone browser drop the see-through background of WebM clips: each character clip also ships as an animated WebP (character/<clip>.webp, 360x640, 12 fps, made from the clip's own keyed frames), and WebKit plays those instead.
- On a phone held upright the character is sized to the open space between the frame and the control bar on that screen; where that is small he keeps at least 160 px and stands behind the bar (legs hidden by it), never on the reels.

## Frozen games

- **Goat of Valhalla is frozen** at front v20 (commit `f3e514a`) and maths v1, as submitted and passed.
  Never rebuild, repackage, re-upload or republish it, and never edit `games/goat-of-valhalla/`, unless
  Dylan asks for a change to Goat itself. Shell changes after `f3e514a` are for the games after it.
  See `docs/GOAT-OF-VALHALLA-FINAL.md`.

- The character always faces the board, in every game, unless Dylan says otherwise for one (23 Dec 2026): a clip that looks right stands on the left (`character.side: 'left'`), one that looks left stands on the right.
- Layout and loops (Dylan, Dec 2026): nothing over the spin button; the mascot well seen on every phone size; every looping film loops with no cut. Checked by `tools/check-layout.mjs` and `tools/check-loops.py` (docs/FINAL-REVIEW.md).
- Vampire Husband fixes (Dylan, Dec 2026), checked on every game: the title-screen films never cover the character's face on a phone; no character clip is cut off by its own picture's edge (generate with the whole cape and arms inside the frame); high-symbol plates leave a gap inside their cells so they never meet the frame; one tap stops a bonus spin at once, walking wilds included; a mystery buy always shows each bonus's chance in %. Checked by `tools/check-layout.mjs`, `tools/check-loops.py`, `tools/check-skip.mjs` and `tools/check-wins.py` (docs/FINAL-REVIEW.md).
- Title films show the features working, not a pose: Vampire Husband's are drawn in code from the game's own art (games/vampire-husband/source/tools/make_mechanic_films.py: a wild bat hopping through spinning reels; the max win spinning in under the MAX WIN banner), zoomed in so they read at phone size, and ending where they began. Every symbol sits on a plate (highs gold, lows their own), as on Goat and Trash Alley (Dylan, Dec 2026).

- Decor drawn in front of the character stays in front of him at every moment, bonus entry included.
- Title films show the mechanic as it plays: sticky wilds hold still while every reel spins under them.
- The board after a bonus looks like any other board: no faint or empty cells.
- A player who leaves in a bonus comes back to the same spin of it.
- A Max feature (Max Husband, like the Bride's Max Bride) is a chance at max win at its ladder price, the odds shown in %; every other round still pays.

## Moves and big effects (Dylan, Dec 23 2026)
- No camera zoom at all on a spin with one of the character's moves or special effects.
- Effects must never stall the game: a shader is compiled behind the title screen (moveFx.ts `prepare`), and noise comes from a baked picture. Check the first move of a session on his PC's real graphics card, not only here.
- His moves show a fair amount, not a lot: about 1 main-game spin in 12 (maths `spread_moves.py`, which leaves every payout's odds unchanged).
- Music stays chill in the main game and the free spins, so the effects stand out; it dips under each move.
- Engine refuses video from a blob address (its media-src). The dev server now sends Engine's own content rules, so this fails here too. After each upload, watch the character's clip play on Engine itself, not only the effect.
- A character's whole move stays on the screen: he is sized to the room beside the board (game.character.cropped).
- No camera push at all in a game with a big live scene (`polish.stillCamera`): the tease and the bonus trigger used to scale the whole stage by 16%, which looked like far too much and made the game stutter (Dylan, Dec 2026).
- A character's clips all start and end in his rest pose, and each plays to its end before the next one starts (`character.handOver`). A move waits for him; an effect never lands before he does it.
- The main game teases the bonus rarely: slowed reels on about 1 spin in 40, about 1 in 4 of them a real bonus (maths `calm_tease.py`, no change to what the game pays).
- That rate is measured, not assumed: `tools/check-teases.py <id> <maths library>` after every maths build (1 spin in 20 to 1 in 60). check-polish, and so the
  release, fails a game never measured or measured on older maths. Dice Yard had a tease nobody saw, 1 spin in 145, because the check only asked if one existed
  (Dylan, 29 Dec 2026: "are you even keeping these things in the studio?").
  Too rare: hold the reels one bonus symbol earlier when one reel can still bring the rest (`game.tease.teaseAt.base`). Too often: `calm_tease.py`. Neither changes what a game pays.
- Every part of a game has its own build-up, not only the reels: the last bonus spin, the biggest prize, the special spin. What is teased can always really
  happen, and he leans in (his tease clip) through each. No check sees this one: look for it.
- No bonus symbols on the board once the bonus scene opens, or rolling past in a one-spin feature, in a game where they cannot land there.
- He opens the game with one of his own moves (`entrance.style: 'move'`), never with another game's smoke, spray or cannon.
- The wild landing sound is quiet (`audio.volumes['sfx.wildland']` about 0.18).
- The maths sends `wincap` INSTEAD of `setWin` on a max win. The game must celebrate it there (`bookEventHandlerMap.wincap`); until Dec 2026 it did not, so no max win was ever shown. Before release, replay a max win round of every mode that has one and watch it.
- Every win tier has its own show and the max win its own scene, in the game's theme (`game.winShow`, WinShow.svelte): fire, fireworks and the game's symbols flying; the mascot in the middle for the max win.
- One lettering for every win amount: the small wins on the board, the win titles, the total win card (no number sheet; leave `digits` out of game.js).
- On turbo, or after a tap, only the reels go faster. The board settles and is seen, then the special move plays at its own speed, then its win.
- A lit button fills its whole white section.
- Backgrounds: at least 2560 px of real detail (`sharpen_yard.py` shows how to redraw a small one for free), drawn at the screen's own sharpness, no blur unless asked.
- The logo is whole on every screen, short phones included (check-layout "logo whole on the screen").
- No lettering from another game: `labelFont` sets the title screen's lines and the buy coin (the default is Goat of Valhalla's).
- The slow-spin tease is themed in every game, never the plain tint (`tease.style`); the bonus symbols already down stay lit.

## Loading, bonus scene, symbols (Dylan, Dec 23 2026)
Wicker Husband was submitted at 90 MB with one picture for both scenes, symbols that only swelled on a win and a replay
card wider than a phone, because no check looked. Now the shell does the first two and `tools/check-weight.mjs` fails a
game on any of them; `package-release.mjs` will not pack a game that fails.
- A phone fetches at most 10 MB before "tap to continue", a desktop 15, and the whole build stays under 60. Art stays at
  full quality in `games/<id>/assets`; every build makes its own small copies (`tools/shrink-assets.mjs`: WebP, lighter
  clips, smaller phone copies).
- Before the title screen only what it and the first spin show is loaded (`game/assets.ts` FIRST). Bonus scene, banners,
  cards and lettering come behind the title screen, his clips one after another once he is on the board, the opening one first.
- The bonus has a scene of its own: its own picture, at another time of day or place, never the main one under a tint.
  It can be painted from the main scene for free (`games/wicker-husband/source/tools/dusk_yard.py`).
- Every symbol that pays has a move of its own when it wins: a clip (`liveSymbols`) or one drawn in code (`game.react`).
- The replay card fits every one of Engine's sizes.
- After any clean-up of a clip's cut-out, look at every second frame: the burp clip lost part of his mouth for a few frames.


- **Small wins stay calm** (Dylan, Dec 26 2026, after Sweet Bonanza): on a tumbling game set `board.calmWin`. Wins under about 3x the bet bounce in their own cell and pop; filmed effects are kept for bigger wins and bonuses.

- **The board has depth** (Dylan, Dec 26 2026, "like on goat"): round-edged frame with metal bands, reels in shallow wells under the frame's shadow, plates under the high symbols (`board.tiles`), a soft shadow under every symbol (`board.shadows`). Hot Mess: `source/tools/make_board.py`.

## Art that passes (Dylan, Dec 27 2026: "add this into the studio checks and build so it's always done right")

Engine's "low quality assets" is "heavy reliance on generic or AI art, standard fonts, emoji icons or gradient fills". So, in every game:

- **One hand.** The character is drawn first. Every symbol is then drawn in ONE sheet with the character as the style reference: flat solid
  colours, one hard-edged shadow, a thick dark outline, simple chunky shapes. Never shiny, faceted, grainy or realistic. The frame matches.
- **No generic sets.** Low symbols are never plain gems, card letters or a glowing icon stuck on an object. They are a family with attitude:
  five mean peppers, five cursed skulls, five crushed cans.
- **Painted win numbers** in the game's own lettering, on the reels and on the big win cards (`tools/make-digits.py`).
- **The bonus symbol says what it does:** FS or BONUS in big letters on it, readable at 55 px (Dylan, Dec 27 2026).
- **The character is never short of moves:** besides win, big win, bonus, tease and let-down he has a small win, a look-up one symbol short of
  the bonus, a max win, and at least four things he does while waiting. Check `source/character` for filmed clips that are not in the game.
- **No emoji shapes:** star eyes, hearts, white ghosts, smileys.
- **No fades:** two flat tones with a hard edge, in panels, buttons and lettering. The menu wears the board's own frame.
- **New art goes everywhere:** phone copies, menu cards, buy coin, intro films, store pictures.
- `tools/check-art.py` measures it, and packaging stops when it fails. Its limits come from the reviewed games; when a new result comes
  in, add that game to its notes and move the limits if they were wrong. Never move them just to let a game through.

## The Captain Squawk standard (Dylan, Dec 28 2026: "make note for all these changes to apply to all games we are working on and going forward")

Every game, new or reworked, has all of these before it goes on Engine. `tools/check-art.py` stops packaging when 4, 5, 6 or 7 is
missing; the others are looked at. The state of each game is in `docs/UPGRADE-LIST.md`.

1. **Symbols**: shaded the same way as the game's character and scenery (flat with flat, painted with painted), a theme of their own. Flat colour alone
   does not pass: Captain Squawk had it beside a painted ship and still got "Low quality assets" and "Poor animations" x2 (28 Dec 2026). Every one moves at rest and has its own win move.
2. **WILD and FS**: the wild says WILD, the bonus symbol says what it gives, in raised lettering (bevel, thick side, dark outline), never a flat word.
3. **A star symbol**: the symbol that carries the feature is filmed, bigger than its neighbours, sits in a piece of the theme (Squawk's brass
   porthole) and bursts out over the board and frame when it acts. The amount it wins never covers its face.
4. **A cinematic entrance**: wide-screen bars, a big move close to the camera, a landing the scene feels, then a flourish
   (`game.entrance.hero`, HeroSwing.svelte, or a filmed `move`). Never just a slide or a fade in.
5. **A transition into and out of the bonus** that is a moving scene of the theme from start to end, never a fade, never one flat colour.
6. **It never lags**: a transition is made of ready-made pictures that only slide, turn, scale or fade. No live SVG, filters, or colours that
   change while it runs. The reels rest under it (WipeRest.svelte). Measure it slowed down, phone shape: at least as smooth as the game at rest.
7. **Sound**: one win or bonus sound at a time (`audio.lane`) over a lowered song (`audio.duck`), and a bonus song with its own tune.
8. **Every effect comes from something drawn in the scene**, on phone and wide screen.
9. **Speed**: `node tools/check-speed.mjs`, nothing else running, at most 160 ms a frame on the build machine at rest and spinning. The games that
   passed review measure 75 to 157 there; Cauldron Queen measured 334 to 362 when it got "Poor animations" x3 (28 Dec 2026).
10. **The character acts on every card**: the Free Spins and Total Win cards play one of her filmed clips (`game.cardScene.clips`), never a still that
   sways (Dylan, 28 Dec 2026). Pick clips where the face stays clean in every frame, and look at them on a phone: nothing runs behind the words.
11. **One buy, one round**: a bought bonus or special spin is let go when its round ends, so the next press of Spin costs the normal bet (Dice Studios asked for the other way for special spins, Dec 2026: `polish.keepSpins` keeps one chosen, at its price in the bar, until the X is pressed; a bought bonus is still one round)
   (game/utils.ts, playBet). Only an enhancer stays on.
12. **A multiplier badge is small**: at most 0.42 of a symbol, in its corner, and WILD can be read in full (`WILD_BADGE`, game/constants.ts).
13. **Films are shot large**: she fills the picture (source/character/card-first.png), so no screen draws her bigger than she was filmed.
14. **Nothing is sent to Dylan before `node tools/check-polish.mjs <id>` passes and every picture in release/<id>/polish.jpg has been looked at.**
   Packing a build runs it and stops if it fails. When he points out something new, it goes into that check the same day, and the check is shown to
   fail on the old fault before it is trusted.
15. **No generic labels**: words on the title screen are painted on things from the game's world (a sign, a potion label, a crate), never in an outlined
   pill. An outlined pill reads as AI-made (Dylan, 28 Dec 2026).
16. **Crisp and alive (Engine's Discord on Captain Squawk, 29 Dec 2026; `python3 tools/check-crisp.py <id>`, run by packing).**
   bush: "the character's animation looks pretty blurry, and the transitions aren't very smooth"; "the symbols on the reels also feel a bit
   static... try using sprite sheets"; a frame corner badge cut flat; "on the bonus screen, an extra frame appears outside the reels. The top
   section should change too". REKT: "music/sound is a straight mute", "reel animation is cheap", "no real hierarchy for the symbols", "idle
   animation is pretty basic", "board is cut off", "the parrot symbol animation is cut off and janky", "win animation is pretty basic".
   The check measures: character clips keep at least 88% of the still's fine detail; no frame ornament cut by the picture edge; every symbol has
   its own animation sheet; no sheet frame cut at its edge; no dyed band round the board in the bonus. First run: Squawk fails 4 of 5, Cauldron
   Queen 3, Gear Jammer 3, Wicker Husband 2, Hot Mess 1 (clips 79%, 75%, 45%, 99%, 98%). Not measurable, so looked at by a person every time:
   reel and win animation (shared by every game), sound, which symbols read as high or low, and the board at odd screen sizes.
   Fixed in the shell the same day, for every game: a painted frame (frameDye: false) gets no lit box in the bonus, the frame picture itself
   takes a wash of the bonus's colour (BoardFrame); the whole frame picture stays on a phone's screen (stateGame frameFit; a published game
   keeps its approved size with frameArt.bleed). Captain Squawk's frame was redrawn with whole corner plates. Still open per game: sharp
   character animation (the softness is in the AI videos, measured against the originals), an animation for every symbol, clear high and
   low symbols in Wicker Husband, Gear Jammer and Captain Squawk. All three published games have every symbol animated.
17. **Look at every clip frame by frame, not only for arms** (Dice Yard's second harsh review, 29 Dec 2026): video models smear, double a hand or an egg, or let
   things hang in the air for a few frames. Cut those frames out (`games/dice-yard/source/tools/recut_smears.py`); it costs nothing. All checks had passed with them in.
18. **Look at a phone full size, twice** (tall and short): what the board leaves free is part of the scene, never an empty plain. After changing a background run
   `tools/make-mobile.mjs`, or phones keep showing the old one.
19. **Nothing drawn runs behind words:** plank lines, a hen, a rope. The Total Win hangs on something from the game's world (`cardScene.sign`).
   The free way to animate every symbol (Dylan, 29 Dec 2026: "the non fancy version for now"): tools/spritekit.py moves the symbol's own
   picture in code (parts turned about their joints, flames swayed from their roots, a hop and a squash) and adds small effects in the game's
   own style; a game's moves are in games/<id>/source/tools/sprite_moves.py. Sheets of 24 frames at 256 px. Hot Mess (10 symbols) and Wicker
   Husband (16) were done this way first. The three published games used filmed clips (about 7 Layer credits a symbol) or a rig, so how
   reviewers take the free version is not yet known.

20. **His clips run into each other** (Dylan, 29 Dec 2026, Dice Yard: "Animation breaks a bit in the celebration make sure it doesnt for any of the others too on transitions
   of animation"): `python3 tools/check-joins.py <id>`, run by packing for a game that cuts straight between clips. Every clip stands at the same size and place as his rest
   clip in its first and last frame, and no clip has a cut in the middle of a movement. A smeared frame is an in-between: taken out, he jumps. Only a frame with a real
   fault goes (an extra arm, a thing in his face), and what is left on each side has to match. He straightens up out of a tease; he never snaps out of it.
21. **Every symbol has an idle act and a landing** (Dylan, the same day: "None of the dice have idle animations and all of the spin landing animations are dull or non
   existent"): a small sway of 1 to 4% is not seen by anybody. An act is a second clip of its own (`<ID>2`, `game.liveIdle`; free, from its picture:
   `games/dice-yard/source/tools/idle_moves.py`), a landing is weight plus something only that symbol would do (`game.landing`, game/land.ts).
22. **A multiplier and a paid amount never share a cell** (DiceDad, 29 Dec 2026, on "x64" over "$32.00": "wait, is that 32 times 64?"). The cell keeps the sum, the multiplier
   and what it multiplies ("x64" and "$0.50"); what that pays is shown apart, on its way to the total.
23. **Idle movement is seen at a glance, and the scene behind the board moves too** (Dylan, 29 Dec 2026, Dice Yard, second time of asking: "the dice still have little to no idle
   animation … Have some background movement too"): at least 10% squash or 9 degrees of lean at rest, in the symbol's own manner; look at two screenshots half a second
   apart and every symbol must differ. The scene has at least three moving things. The mascot's hands and props stay on the screen; he may overlap the board's frame, never a symbol.


## Free art that matches (Dice Yard, 30 Dec 2026, after "Low quality assets", with no Layer credits)

- **Symbols as real figures**: build them in Blender's Python module (`pip install bpy`), render only the plain passes (colour, light, normal) and colour them
  with three hard tones, one highlight and a black shell for ink (`games/dice-yard/source/tools/dice3d`: rig.py and play.py write dice_anim.py; toon.py; install.py).
  Every part turns on its joint, so each symbol gets its own idle and win in 36 frames. About 90 s a sheet, nothing to pay. Glossy 3D measured 70 tones; this 34.
- **Flat scenery and a filmed character get the same tones** with `cel.py` (every inked area is lit as if it were round, in hard steps; sky and hills in bands).
- **Look at every clip for smears and green specks** at full size: `cel_dad.py` re-inks soft frames and holds a clean pose where one is mush. Never jump a pose: check-joins.
- **Never smear a film's border** (ffmpeg fillborders): falling things turn into streaks. Never change the game's files while tools/film-game.mjs is filming.
- A resting symbol moves its whole body, 25 % of its shape or more; when the films do that, `game.idleGain` keeps the coded hops from adding up and leaving the frame.
