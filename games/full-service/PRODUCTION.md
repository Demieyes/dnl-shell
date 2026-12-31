# Full Service: production checklist and log

Done means checked, with the check named. Update this at the end of every session.

## Checklist

- [x] 1 Audit: shell, studio rules, earlier internal prototype
- [x] 2a Art direction and picture list (ART-SHEET.md, made from source/prompts.json)
- [x] 2b All pictures made in ChatGPT (Dylan's Plus account, through his Chrome) on 31 Dec 2026 and in source/art; the first sports car looked like a real make, so it was redrawn as an invented hot rod
- [ ] 3 Playable scene: art, her 11 clips (breathing, blinks, glances, spray, laugh, cheer, tease, let-down), 11 moving symbols, foam sweep, menu cards and buy coin are in and filmed. Left: painted win numbers, title films, board and her size on a phone
- [ ] 4 Compare side by side with the reference games
- [x] 5 Maths: check-maths PASS, check-wins PASS, check-teases PASS (1 spin in 21)
- [ ] 6 Bonus: mechanic and gauge play on stand-in art (filmed on phone and computer); scene, transition and end card not made
- [ ] 7 Sound: only the studio's shared effects are in; no music; no water or foam sound
- [ ] 7 Five different win shows
- [ ] 8 All 10 sizes in the brief; a real phone
- [ ] 9 The 52-point list and the harsh review, 90 or more
- [ ] 10 Packages; Engine test version (never submit without his yes)

## How pictures are made

In ChatGPT through Dylan's Chrome, at his request, one prompt at a time in the chat "Character Image Request"; saved to D:\Slot\Downloads as fs-N.png.

## Lessons taken from the earlier prototype

- Its art level is the bar; its stillness is what to avoid: the board did not change at all between spins, and she held one pose through a win.
- Its largest win was under 5,000x: this one reaches 25,000x.

## Log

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
