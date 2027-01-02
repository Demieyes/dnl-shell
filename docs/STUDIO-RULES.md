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
11. **What was picked stays picked, in every game** (Dylan, 31 Dec 2026: "the bet resets to the base bet after I select a special spin or do
   a bonus buy. Don't do that and keep that in the studio for all games"; it takes the place of "one buy, one round" of 28 Dec). The bet and the
   feature stay until the player changes them; the bar always names the feature with its price, and the coin beside it switches it off
   (`tools/check-keeps.mjs`).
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
   The free way to animate every symbol (Dylan, 29 Dec 2026: "the non fancy version for now"): tools/spritekit.py moves the symbol's own
   picture in code (parts turned about their joints, flames swayed from their roots, a hop and a squash) and adds small effects in the game's
   own style; a game's moves are in games/<id>/source/tools/sprite_moves.py. Sheets of 24 frames at 256 px. Hot Mess (10 symbols) and Wicker
   Husband (16) were done this way first. The three published games used filmed clips (about 7 Layer credits a symbol) or a rig, so how
   reviewers take the free version is not yet known.
17. **Never standing still, never stiff (Dylan on Wicker Husband, 29 Dec 2026: "the husband has 0 animation while spinning", "symbols also
   feel stiff"; measures 6 and 7 of `python3 tools/check-crisp.py <id>`, run by packing).**
   What was wrong: his rest clip was the still end of a take, played there and back, so he stood frozen through every spin and only moved
   for a win (he travelled 1.5% of his height at rest; the games that passed review travel 4.9% to 7.9%). The symbols played their sheets
   only on a win, or after 5 s or more untouched, which a player who keeps spinning never reaches; they landed as rigid tiles; and the top
   symbols' sheets only nudged the picture (8% to 24% of the shape moved; the games that passed are 26% and up).
   The rule, for every game:
   - **The character moves at rest**: at least 3.5% of his height (check-crisp 6). With no film of it, the rest frames are made to breathe
     and shift their weight in code (games/wicker-husband/source/tools/key_moves.py `breathe`, free).
   - **He does something as a spin starts**: `game.character.spinBeats`, two or more short clips (1.4 to 1.8 s) named in `extras`.
     (As first built, 29 Dec 2026, these were cut from his films and faded into the rest pose: that is what rule 18 forbids. A beat is
     a continuous piece of film that starts and ends on the rest pose, or there is no beat.) The
     shell plays one each spin in turn, not in turbo or the bonus, and a win, a tease or a move hurries him out of it. They also play as
     his pastimes when he is left alone. A beat that leans towards the board steps aside as it leans, so he never covers the first reel.
   - **Symbols give when they land**: every reel symbol squashes as its reel hits the stop and stretches as it bounces back (ReelSymbol,
     on unless `game.polish.landSquash: false`; a tumbling board already squashed its drops).
   - **The board answers every spin**: on a spin with nothing won, one symbol in five plays its sheet as it comes to rest
     (`stateGame.settled`), and symbols left alone play theirs every 3.5 to 14 s (was 5 to 22).
   - **A win swells**: a symbol with a sheet also grows 10% as it wins.
   - **A sheet moves the whole symbol**: a crouch, a hop with a stretch, a hard landing and a springy settle (`bounce()` in
     tools/spritekit.py), with the part moves on top. Under 25% of the shape moved fails (check-crisp 7); a symbol meant to stay inside
     its outline says `still: true` on its clip.
   Hot Mess's gator already moved at rest (5.4%); five of its symbols were stiff and were redone the same day.
18. **Moving is not enough: it must move cleanly (Dylan on Wicker Husband, 29 Dec 2026, after it failed review again with rule 17's
   changes in it: "its animations are choppy and laggy and have so many after images ... it's really bad, and should never have been
   submitted"; measures 8 and 9 of `python3 tools/check-crisp.py <id>`, run by packing).**
   What was wrong: rule 17 was met by faking motion. The two spin beats were cut from his films and joined to the rest pose by fading
   one picture over the other for three frames at each end, so on every spin he had two hats and two cups; the same fade hid the joins
   inside three older clips (win twice, letdown, the Lawn Mower move): 20 double-image frames in 5 clips. His tease clip begins and ends
   leaned in, 46% away from the rest pose, so the shell's hand-over showed two bodies each time. The checks of the day only asked whether
   he and the symbols moved enough; none asked whether the movement was clean, and stills and numbers were taken for a look at the game.
   The games that passed review have none of this: every clip is one continuous take that starts and ends on the rest pose.
   The rule, for every game:
   - **No picture is ever faded over another to make a frame** (no `mix()` of two poses, no cross-fade at a join, no blend to "meet"
     the rest pose). check-crisp 8 finds every such frame and fails.
   - **A clip is one continuous take.** If a take must be cut, it is cut where the two frames already match, or the part is left out.
   - **Every clip the shell plays over his rest starts and ends on the rest pose**: at most 8% of the outlines apart, as the shell
     places it (check-crisp 9). A clip that waits in another pose (a tease that holds a lean) still begins from rest and returns to it.
   - **A beat or a pastime is real film or it does not ship.** If there is no film of it, he keeps his rest clip and the game waits for
     film: a stand-in made of warped or blended frames is not a stand-in.
   - **Before any submit or resubmit is recommended**: check-crisp passes with 8 and 9, and the reason for the last rejection is
     answered by something that was measured or filmed after the change, not by the change having been made.
   Not measured yet: how smoothly a real phone draws the game. `tools/check-speed.mjs` (rule 9) reads the build machine only; there
   Wicker Husband measured 116 ms a frame at rest and 142 spinning the day it failed, inside the limit, so "laggy" is not something the
   studio can see for itself yet.
   Where the games stood that day: Vampire Husband, Trash Alley, Snowball Brawl and Goat pass 8 and 9; Bad Ink passes; Wicker Husband
   fails both; Hot Mess fails 9 (saybig ends 23% off); Cauldron Queen fails both; Captain Squawk and Gear Jammer fail 9.

19. **A rigged character only makes moves a person could make** (Dylan, Dec 30 2026, on the first rig test of Bad Ink's
   tattoo artist, where the rigger's stock big win flung one arm out flat and folded the other behind his head: "his arms flair
   back in the video and that looks awful and impossible", "review the rigging as if a human can make that motion and it looks
   normal", "Simple actions will be enough").
   - **Simple actions.** A breath, a sway, a tip of the head, a small pump of a fist, a lift of what he holds, a sag. Nothing
     flung, nothing spun, no stock "arms up" move from a template: a template knows nothing of how this character was drawn.
   - **Every joint has a limit, written down before the moves are.** How far it may turn from the drawn pose and still look
     like a body, one-sided where the drawing is: an elbow drawn bent must not open out flat, a fist drawn beside the head
     must not fold in behind it, crossed and planted legs do not slide. The build refuses a move past a limit and prints how
     far each joint went (the pattern: `games/bad-ink/source/rig/clips.ts`, `LIMIT` and `turn()`).
   - **The review question, asked of a large filmstrip of every clip before Dylan sees it:** could a person standing like this
     do that, and would it look normal? If the answer needs explaining, the move is wrong.
   - A hand, a prop or a head never passes behind a part it was drawn in front of, or the other way.
   - This is on top of rule 18: a rig's moves start and end on the rest pose by themselves, but they must still be looked at.

20. **A rig is built the manual's way, and its checks are reported as they came out** (Dylan, Dec 30 2026: "Is there rigging
   tutorial or anything you could watch or study to become better with the rigging tool?" The honest answer was that the first
   two rig tests were made from the tool's quick start after reading a small part of its manual. This is what reading the rest
   changed.)
   - **Read first, every time a new character is rigged:** the tool's `CLAUDE.md`, `docs/FIRST_CHARACTER.md`,
     `docs/CAPABILITIES.md` part 4, `docs/COOKBOOK.md` 2.5 (hosts) and the known failures in part 6 (F1 bend test, F2 rest pose,
     F5 seams, F9 dark outline pixels, F13 fill patches, F24 an idle nobody can see, F28 a gesture that reads wrong, F29 a feeling
     needs a face).
   - **Never the template's stock clips on a new drawing** (F28). They were written for the tool's own example character
     (rule 19 is what happened when they were used).
   - **Check the direction of every joint on the pictures, the trunk and the head too, not only the arms.** In test 2 of Bad
     Ink's artist the chest and the head were keyed backwards: "leans in to watch" leaned away from the reels, "head thrown
     back" ducked his nose toward the machine in his fist, and "sags" tipped him back. Lint cannot see this. Name the
     direction in the code (`IN` in `games/bad-ink/source/rig/clips.ts`) and look at each clip's furthest pose beside the rest
     pose, on a grid, before anything else.
   - **Scale the picture to the rig's size first, then cut it**, so the rest pose rebuilds the picture exactly (the tool's
     `neutral` must be under 4 of 765; the artist's is 0.01). Give `rigcheck` and `charcheck` the build's own origin
     (`template.json`): with the wrong one the rest pose reads as a failure it is not.
   - **A flat picture means small moves.** The manual says so: what a part hides was never drawn. Bigger moves need the hidden
     parts drawn (the body behind an arm), and a feeling needs face drawings as hidden layers (eyes closed for a blink, a happy
     face, a sad face). Without them a rig has one face, and a big win on a rig is weaker than a drawn pose: keep the drawn
     pose for the big win until there are face drawings.
   - **The checks, in this order, before a film goes to Dylan:**
     1. the build: every joint inside its written limit (rule 19);
     2. the tool's `charcheck`: bend test, rest pose against the picture, lint of every clip against its brief. The build must
        write `clips.json` beside the rig, or `charcheck` lints nothing and still prints no complaint;
     3. our `holecheck.ts`, when the bend test flags a lean. The bend test counts any see-through hole that lies where art was
        at rest. A drawing with see-through gaps of its own (between hanging hair, neck and shoulder) trips it whenever the
        whole trunk leans, because the gap travels. `holecheck.ts` pairs every gap of every pose with a gap at rest and names
        only unpaired holes over art as torn;
     4. our `overlap.ts`: no move carries an arm behind a part it was drawn clear of (rule 19's last line, measured on every
        frame);
     5. the large filmstrip of every clip, with rule 19's question, and the trails picture of the idle: can it be seen at all.
   - **The describe-back is part of the tool's loop**: a fresh reader describes each clip from its pictures without knowing what
     it was meant to be. It needs a fresh assistant or Dylan. Until it is done, say that it was not done.
   - **A check that exits 1 is reported as failing**, with what was measured about why. It is never called passed, never
     skipped, and the tool's checks are never edited to suit one character.
   Where Bad Ink's artist stood (test 3, Dec 30): build inside every limit; `charcheck` exits 1 on the bend test's two chest
   poses (43 and 45 px against 30); `holecheck.ts` finds no hole opening in the art in any of the 16 poses (the counted pixels are
   the drawing's own gap beside his neck); rest pose 0.01 of 765; lint 0 blocking and 0 warnings on all five clips; `overlap.ts`
   at most 30 px more hidden than at rest against an allowance of 40; all five filmstrips looked at large; describe-back not done;
   not in the game.

21. **Symbols are layers, not one picture** (Dylan, Dec 30 2026, on Exoframe Labs' thread about their Yokai Lantern scatter:
   "Apply it to ours but without me editing anything", "Apply it to the whole studio if its better looking than our current
   style").
   What the thread shows (Spinner of Exoframe Labs on X, 24 Nov 2026, a post and eight short films; their games are live on
   Engine): pick the picture that can be animated; before cutting anything, list what has to move on its own (body, front hair,
   back hair, eyes, mouth, brows); take the subject off its frame and lettering; ask for one layer at a time with the hidden
   areas rebuilt; put the pieces back over the reference until they fit, with hand touch-ups (his words: the biggest lever for
   making it not feel AI generated); export every layer on the same canvas, untrimmed, clearly named; brief the animation
   exactly (what stays still: frame, torso, hair roots; what moves: bangs, loose ends, face; how far each part may go; beats
   such as breathe, blink, settle; a calm loop of about 4 s that ends on the pose it began with); then tune one thing at a
   time. Three states: idle, land, win.
   This is the route Trash Alley took (Layer's Layerize at 0.73 credits a layer, then the rig; `games/dumpster-fire/source/layers`),
   and Trash Alley passed review. Later games dropped it for cost and moved one flat picture about instead (rule 16's free way).
   The rule, for every game from here on:
   - A symbol with a face or loose parts is split into layers before it is animated. Flat cartoon art is split in code, at no
     cost and with nobody editing by hand: `python3 tools/layerize.py <game>` reads `games/<id>/source/layers.py` (each part
     named by a point inside it; `--map` draws the areas to pick from) and writes `games/<id>/source/layers/<SYMBOL>/`. A part
     that sits on something (an eye, a label print) takes its whole outline and the surface under it is rebuilt in the surface's
     flat colour; a part that sticks out (a claw, a stem, a flame) shares its joint line with its neighbour so no gap opens. Every
     eye gets a closed-eye layer in the symbol's own line, for the blink.
   - The fit check is part of the tool: the stack at rest is laid over the original picture and must give it back (exit 1 if
     not). Nobody fits pieces by eye.
   - The rig is written in `games/<id>/source/rig/build.ts`: every part has its joint and its widest turn in degrees, written
     down. The body holds still; loose ends turn on their joints, out of step with each other; flames flicker unevenly (an even
     flicker is refused by the rigging tool's lint as code-made, rightly); faces blink at rest, squeeze shut on a landing and go
     wide on a win.
   - Checks, in this order, none skipped: the fit check; the rigging tool's lint with no blocking finding (fix the clip, never
     the check; a blink is declared as a snap because it is one); every clip's frames looked at, largest turns enlarged, for
     gaps; the blind describe-back by a fresh reader. The tool refuses to export a set into a game until the describe-backs are
     in, and that refusal is not worked round by rendering the rig some other way. Say plainly when they have not been done.
   - Painted symbols (Cauldron Queen, Wicker Husband) cannot be split by this tool: their hidden areas need an image model
     (Layerize, credits). Ask Dylan with the amount before spending.
   What seven rounds of blind readers taught (30 Dec 2026), on flat art split in code:
   - What holds up: a loose end standing clear of the body (stalk, crown, flames, feelers) cut THROUGH its own material along a
     row and leaning or stretching from exactly that row; a run of sauce or butter stretching from its neck; a blink through a
     drawn half-closed eye with a lash line; the body breathing from its foot. A loose end sways on its own time, wider than
     feels needed: in step with the breath it was not seen at all.
   - What does not, so it stays still: anything lying against the body or turning on a joint inside it (claws beside a head, husk
     leaves, a bone in meat, a tongue in a mouth), and an eye glancing aside. They showed slivers or a second outline.
   - A flame beside a face may only rise; the lines of what a part lies on (kernels) stay on the body, never on the part.
   Where it stands: Hot Mess, ten symbols, stack equal to the original, no blocking lint, thirty clips read blind and passed,
   exported (`board.l2d`, `board.l2dRest`: the rig is the symbol at rest, landing and in a small win; the drawn sheets keep big
   wins). The pepper bomb keeps its filmed blast. Known and left: movements are small, the body leans as one sheet, the shut
   eye's lash line sits close to the outline. Not started: every other game.

## Rule 22: what 57 reviews of another studio's games showed, measured in ours (30 Dec 2026)
REDAGE (redage.dev, their own reviews, one studio, small samples; not Engine's rules) found: animation is the commonest reason for a fail,
then art; symbols of about 100 px on a 1280 x 720 screen; reels that run past their stop and spring back; every symbol moving between
spins; characters who act with their face. They also found that their own measurements did not tell passes from fails, so this is a floor.
- **Symbols about 100 px tall at 1280 x 720.** A board too small for that gets slimmer beams first (hot-mess make_frame_slim.py), then a bigger placement.
- **A landing runs past its place and comes back.** Reels do (reelBounceSizeMulti); a falling board needs `board.landBounce` (0.2).
- **No symbol stands still between spins.** `idleLevel` 1.8 or more (at 1 a swell is about a pixel, which nobody sees) and `liveRest`.
- **The character's face acts at rest:** blinks, looks, a mouth that moves. For a drawn pose, bad-ink face.py does it without touching an arm.
- **A clip is scaled and coded once, from its film.** Captain Squawk's had been through it three times and kept 79% of the still's detail; from the film, 98%.
- **A clip that ends somewhere else gets a real move back** (a duck and a hop: captain-squawk key_soft.py), never a fade.
- **The intro films are filmed again** when the board or its symbols change.
- An older game goes through the whole of package-release before it is shown: Captain Squawk's max-win title lay across his face.

## Rule 23: Full Service, second look (Dylan, 31 Dec 2026)
- **A tease has to be seen to exist.** The game named one whose pictures were never made, so nothing drew and every check passed. check-polish now asks for the files.
- **The character leans in for a tease too**, even where she has only a few reactions (`character.calm`).
- **What she does for the board is on time at every speed**: she starts as the symbol lands, and its effect waits for her own clip, not for a clock.
- **A spin that lands or buys a bonus belongs to the bonus**: no other move of hers on it.
- **One win sound a spin** (`audio.oneWin`): none again as the round closes.
- **Her clips on one canvas** (`character.film`, shell/CharacterFilm.svelte) in a new game: no gap or late start between two clips.
- **Nothing is drawn or loaded for the first time in the middle of a spin** (numbers, pictures): `node tools/profile-spin.mjs` shows the stalls.

## Rule 24: Full Service, harsh review (31 Dec 2026)

- **No see-through fades between two full scenes**: the game's own thing carries the change across the screen (two pictures on top of each other read as a fault). `game.foam` gives the squeegee.
- **Signs, screens and labels in the scene are never empty.**
- **Things with a flat side do not tumble** (foam, clouds, smoke): they float upright.
- **A card says each fact once**, and the info page wears the game's own colours (`game.hud.deck.tones`).
- **The review looks at the free spins and a great win themselves** (`tools/review/capture.mjs` now plays past the start card and calls up a great win).
- **A bonus's card stays up until the change of scene has covered it**, and a free-spins meter leaves with the free spins (`tools/check-keeps.mjs` watches both).
- **One whole bonus is played on Engine and filmed** after the review, not only looked at in stills: stills missed both of these.

## Rule 25: Ribbit Ronin, Goat's recipe again (Dylan, 1 January 2027)

- **Start from a game that passed** and change the character, the world and the one mechanic; keep its layout, pace and calm animations ("remember the same minimal animations goat has").
- **Clean effects.** No fire, glow or shake unless the theme is fire: one white blade line with a dark edge, the symbols fall in two halves, the new ones pop in.
- **What the character does is what the board does:** he swings, and the line he cuts is the line that changes. He never swings for show.
- **Slim frame, big symbols** (about 100 px on a 1280 x 720 screen): a thick frame costs a fifth of every symbol.
- **The running bonus or feature is named on the frame in its own painted lettering** (`game.frameName`, shell/FrameName.svelte).
- **His rest has to be seen**: 3.5% of his height or more (Goat 5%, this game's raw take 2.2% until he was given a breath).
- **Every sound that lasts is in `audio.lane`**, the count-up's end and the wild's landing too: both rang over the next one.

## Rule 26: the background moves, in every new game (Dylan, 1 January 2027: "add some animation to the background, small little movements or lighting effects. Then incorporate that into all the future games")

- **The painting itself moves**, nothing is pasted on it: clouds drift, leaves and grass sway in gusts, water ripples and carries the lights, lanterns hang and swing, windows and lamps breathe with light, and the bonus scene has something alive of its own (fireflies, embers, bubbles, pollen).
- **Small.** A few pixels, slow, each part at its own pace. Houses, stones, mountains, the moon and the board's surroundings stand still. Nothing fades into a second copy of itself, and nothing crosses the board.
- **How:** list what is where in `source/scene-life.json`, run `python3 tools/make-scene-life.py <id>` and look at `release/<id>/scene-life.jpg` (red sky and water, green leaves, blue lights); set `game.sceneLife` (`title: true`, one look for each of the four pictures); then `node tools/film-scene.mjs <out>` films it from the game's own code, and is looked at.
- **Paint for it:** ask for a scene with something to move in it (sky with a few clouds, plants in front, water or lamps), with closed ink lines round each thing.
- **It never costs the reels:** the background draws 25 times a second, coarser on a slow device, and goes back to the still picture if that is not enough.
- `tools/check-art.py` fails a new game whose background stands still.

## Rule 27: Ribbit Ronin's last review (1 January 2027)

- **Falling petals, leaves and snow go behind the board and are as sharp as the rest of the art** (`game.ambient.petalsBehind`, a painted `decor/petals.png`). Soft pink smudges crossed the symbols in a flat-drawn game.
- **He stands on something on every screen**, the upright title and the tile pictures too (`game.titleScreen.stand`): he stood on open water.
- **A bonus's card comes in with the game's own move** (here the cut opens it, shell/Squeegee.svelte) and stays until the doors have shut over it; `tools/check-keeps.mjs` checks every game with doors or foam.
- **Engine's Media page asks for 12 things** (4 needed): thumbnail and cover through its tile editor, then background, character, moving thumbnail, logo, square tile, promo banner, buy art, symbols, trailer, vertical clip. Made from the game's own art and films: `make_launch.py`, `make_trailer.py` in the game's source/tools, `tools/film-game.mjs` with `SOUND`, `tools/film-sound.py`.

## Rule 28: a bonus that builds, and a character without a fault (Dylan, 1 January 2027: "check the animations, do there's fluctuations or blurring, breaking of animation, cut offs")

- **The bonus builds.** Something the player can see grows and stays until the free spins end (a multiplier, a meter); a bonus of equal spins feels flat.
- **The special move is always worth watching:** it comes often (about 1 spin in 14) and never pays less than the bet. A few cents never hold up a bonus that is starting.
- **Never mix two poses of a character.** A fade between them shows him double. From his rest he is bent into the clip's first pose (`film/home.webp`, `home()` in the game's make_films.py); clips end in the pose the next one starts in; anything else is a plain cut.
- **No jump inside a clip.** A filmed take leaves pictures out at its fast moments and holds others twice. `inbetween.py` (RIFE on this computer, free) makes the ones between; each is looked at, and a sword, hand or hat it loses is put back (`lay`) or the picture is left out. Fast clips run at 48 pictures a second.
- **Nothing he holds leaves his picture.** A blade that fades out at the edge of the film gets its point back inside it.
- `python3 tools/check-clips.py <id>` measures all of it; then the swing and the hand-over are filmed at 48 pictures a second and looked at.

## Sounds, 1 January 2027
- **Dylan on our own sound kit's effects: they all sound the same.** Effects are made with ElevenLabs Sound Effects through Layer (price first, his yes for the amount), cut and levelled by the game's `make_sounds.py`; a sound heard often (a sword cut) has several takes, and the same one never plays twice running.

## Rule 29: one game at a time, and not the same game again (2 Jan 2027)
Dylan, after Ribbit Ronin failed: "That ui is worse." (the inked bar: outlines, gold trim, sunk boxes, orange button; taken out again) and "Lets take a
step back". A comparison of every live game followed; he chose its direction.
- The next game looks like Vampire Bride and Voodoo Doll's league: large bare symbols with no plates, 20 to 24 on the board, a plain frame, a calm board,
  one striking full-length lead character, six bonus options chosen for that game. Everything new, nothing copied from them.
- Not the shared ten-mode price list or the nine-card menu.
- The bar is the shell's own black bar, as on Voodoo Doll and Vampire Bride (Dylan, 1 Jan 2027: "No keep it black").
- One game is worked on at a time. Our own checks find faults; they do not say a game is good enough. His eye decides that.
- The lead is animated with LLM2D (same message: "use llm2d, for animation. Lets master that."). What makes a rig good is drawn before the rigging: one
  picture with both arms clear of the body, then the same picture without head and arms (the whole body painted underneath), then each face as an edit of
  the same picture with nothing else moved. All on one canvas, so nothing has to be lined up by guess.
- Maths aims at 96.5%, not at the 96.7% ceiling: Dylan's checker (2 Jan 2027) reads Full Service's three priciest modes a hair over the line.
- Player feedback on Ribbit Ronin (Discord, sent by Dylan 1 Jan 2027): "low fps as shit, claude glow a lot of places, poor assets, poor animations". So, for
  every game from Seven Dead Husbands on:
  - **No soft glow.** No blurred shadows, glowing edges, halos or blurred panels on buttons, cards, symbols or text. Light is painted in the art.
  - **Smooth is measured, on a slowed-down machine, before Dylan sees a build**: the plain spin, the busiest bonus spin and a big win. A moving background that
    costs frames is cut before anything else. Ronin was never measured this way.
