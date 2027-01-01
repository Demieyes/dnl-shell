# Full Service: production checklist and log

Done means checked, with the check named. Update this at the end of every session.

## Checklist

- [x] 1 Audit: shell, studio rules, earlier internal prototype
- [x] 2a Art direction and picture list (ART-SHEET.md, made from source/prompts.json)
- [x] 2b All pictures made in ChatGPT (Dylan's Plus account, through his Chrome) on 31 Dec 2026 and in source/art; the first sports car looked like a real make, so it was redrawn as an invented hot rod
- [x] 3 Playable scene, with painted metal win numbers, title signs, two title films, her size on every phone
- [ ] 4 Compare side by side with the reference games
- [x] 5 Maths: check-maths PASS, check-wins PASS, check-teases PASS (1 spin in 21)
- [x] 6 Bonus: three-colour foam between the scenes, gauge, start card and total card with her acting on both
- [x] 7a Sound: ElevenLabs through Layer (255 credits, Dylan's OK up to 270); songs A and A wired; Dylan has not chosen yet
- [x] 7b Five win shows and the max win (shell/washShow.ts), looked at on 1280x720 and 390x844 (tools/check-tiers.mjs)
- [x] 8a Sizes looked at: 1280x720, 1024x768, 844x390, 768x1024, 430x932, 390x844, 375x667, 360x800, 320x568. check-layout also ran its own list
- [ ] 8b A real phone
- [x] 9a Engine's list: 31 of 31 checks (check-guidelines). Timings measured: 1,383 / 583 / 383 ms for a losing spin (check-timing)
- [x] 9b The harsh review: 9.0 of 10 on average, lowest 8 (release/full-service/REVIEW.md; graded by the builder from screenshots)
- [x] 10a Package gate passed: 47.5 MB
- [x] 10b On Engine as test version 1, tiles saved, not submitted (never submit without his yes)

## How pictures are made

In ChatGPT through Dylan's Chrome, at his request, one prompt at a time in the chat "Character Image Request"; saved to D:\Slot\Downloads as fs-N.png.

## Lessons taken from the earlier prototype

- Its art level is the bar; its stillness is what to avoid: the board did not change at all between spins, and she held one pose through a win.
- Its largest win was under 5,000x: this one reaches 25,000x.

## Log

- 31 Dec 2026, night: his songs are chosen: main A, bonus B (b2). Test version 4 is version 3 with that one song changed.

- 31 Dec 2026, third version (front only), after Dylan's look at test version 2:
  - The reels' tease never drew: its two pictures were never made and the check only asked for a name. Made (`make_suds.py`), and the check asks for them now.
  - She crosses her fingers in a tease (one more Kling take, 19.8 credits: 196.8 of the 200 he approved).
  - She starts to spray as the first washer lands and the water waits for her own clip, so she is on time in turbo and super turbo.
  - No spraying on a spin that lands or buys a bonus: there the foam comes by itself.
  - Her clips play on one canvas (`character.film`); the numbers and pictures of a wash are ready beforehand (with three reels the game stood still for 220 and 179 ms).
  - The blur over the scene is gone. One win sound a spin. The bet and the picked feature stay until the player changes them (every game, studio rule 11).
  - Not done: harsh review, a real phone, side by side with top games, his choice of songs, the name check on Stake.

- 31 Dec 2026, second version, after Dylan's look at test version 1 ("the animations are still just not good on the character ... arent fluid",
  "limit those to only a few triggers", "2 full reel and 3 full reel spins", "spray multiple spots at a time", "optimize it to pay"):
  - Her clips are filmed now (Kling 4.5 on Layer, on his approval of up to 200 credits; 177 spent): rest, nod, spray, celebration. All four
    start and end on one picture. `source/tools/make_films.py` cuts them out of the green; the painted in-between clips and their tool are gone.
  - `character.calm`: a nod for a line win, the spray for a wash, one celebration for a bonus and the great wins. None starts until she is
    passing her standing pose; the tease, let-down and spin beats are gone.
  - Every washed reel gets its own jet, all at once.
  - Double Wash (250x) and Triple Wash (1,000x). Maths weighed again: 1,000x+ about 2 to 2.5 times as often, return still 96.70%.
  - Found on the way: the clip loader waited 6 s for each clip that does not exist; the max win show used a clip that was gone.
  - Not done: harsh review, a real phone, side by side with top games, his choice of songs, the name check on Stake.

- 31 Dec 2026, afternoon: sounds, win shows, numbers, signs, films, cards. Caught by the studio's own checks and fixed: the white foam read
  as grey (now pink, turquoise, yellow), the frame's bolts were shaved by the picture's edge, she stood too still at rest (she now wipes
  her brow), she stood over the first reel on 1024x768, a losing spin took 3.2 s.
- 31 Dec 2026, after Dylan's first look ("fix the water from the hose its off by a lot", "animations are very fast and look fake"):
  the jet was measured from the wrong box; it now leaves the nozzle's tip each frame (`game.nozzle`, written by make_clips.py) and arcs
  under gravity. Her reactions use painted in-between figures (source/art 20-24) held 3 to 8 frames each, no shake; a wash lasts 1.9 s
  (was 1.15), symbol moves 2.0 s (was 1.4). Looked at in films at 1280x720 and 390x844; Dylan has not yet judged this version.
- 31 Dec 2026, later: real art in. make_assets.py, heads.py, make_clips.py, sprite_moves.py, make_cards.py; shell gained game.foam (FoamFlood.svelte), character.portraitRise, wash.nozzle, the 'spray' clip.
- 31 Dec 2026: maths built and weighed; `pressureWash` event, wash effect (`game/washFx.ts`), gauge (`shell/GaugeMeter.svelte`); game
  runs on stand-in art. Fixed while filming: small wilds showed over the washed reel in a win; on a phone the water came from off the
  screen and went thin pointing up. The win checker now adds up the washes itself.
- Open: spin and win timings against the brief have not been measured. Skip and reload during a wash are written but not tested.
  Name: a web search on 31 Dec 2026 showed no slot called Full Service; Stake's own list could not be searched.
- 31 Dec 2026, harsh review (front end 5). Found and fixed: the board and the bonus cards faded through each other (now a squeegee pushes
  foam across and the card comes in behind it, shell/Squeegee.svelte); the scene behind the cards was blurred; every sign on the station was
  empty (source/tools/make_signage.py); foam clumps tumbled as hard triangles in the win show; the foam on a washed reel hung over its
  neighbours; the start card said "10 free spins" twice; the info page was plain black, its amounts tiny on a phone. Package gate PASS,
  check-guidelines 31 of 31, check-character PASS, check-keeps PASS. Still open: a real phone, side by side with the reference games.
- Launch pictures: source/tools/make_launch.py (own art only).
- 31 Dec 2026, front end 6. Playing and filming front end 5 showed two more: the gauge stayed over the normal board after the bonus until the
  next spin, and the daylight board flashed for 0.4 s between the start card and the foam. Both fixed, both now in tools/check-keeps.mjs.
- 31 Dec 2026, 22:45: SUBMITTED for approval on Dylan's yes (front v6, maths v2, Stake only, 7.5% Guaranteed; he accepted the terms).
  Engine's AI review checklist worked through first, nothing to fix. Not played on a real phone before it went in.
- 31 Dec 2026, 23:32: FAILED review (front v6, maths v2). Reviewer feedback: Low quality assets x2, Poor animations x2. No guideline or
  issue was raised. Resubmission opens 3 Jan 2027, 23:32, with new reviewers. The builder's own 9.0 did not predict this.
