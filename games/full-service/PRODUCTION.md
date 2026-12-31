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
- [ ] 9b The harsh review, 90 or more
- [x] 10a Package gate passed: 47.5 MB
- [x] 10b On Engine as test version 1, tiles saved, not submitted (never submit without his yes)

## How pictures are made

In ChatGPT through Dylan's Chrome, at his request, one prompt at a time in the chat "Character Image Request"; saved to D:\Slot\Downloads as fs-N.png.

## Lessons taken from the earlier prototype

- Its art level is the bar; its stillness is what to avoid: the board did not change at all between spins, and she held one pose through a win.
- Its largest win was under 5,000x: this one reaches 25,000x.

## Log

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
  Name not yet checked on Engine.
