# Full Service: production checklist and log

Done means checked, with the check named. Update this at the end of every session.

## Checklist

- [x] 1 Audit: shell, studio rules, earlier internal prototype
- [x] 2a Art direction and picture list (ART-SHEET.md, made from source/prompts.json)
- [ ] 2b Pictures 1 to 9 from Dylan. 1 is in (31 Dec 2026, source/art/1-mechanic.png, clean cut-out); its lance covers a symbol, so 1b is the resting pose
- [ ] 3 One production-quality playable scene: character acting, symbols moving, frame, sunset, wash, wins
- [ ] 4 Compare side by side with the reference games
- [x] 5 Maths: check-maths PASS, check-wins PASS, check-teases PASS (1 spin in 21)
- [ ] 6 Bonus: mechanic and gauge play on stand-in art (filmed on phone and computer); scene, transition and end card not made
- [ ] 7 Sound: only the studio's shared effects are in; no music; no water or foam sound
- [ ] 7 Five different win shows
- [ ] 8 All 10 sizes in the brief; a real phone
- [ ] 9 The 52-point list and the harsh review, 90 or more
- [ ] 10 Packages; Engine test version (never submit without his yes)

## Not possible here without him

Painting pictures. There is no free picture generator in the workspace, and his Layer balance is 0.16 units. He makes the 17 pictures
from the prompts; everything after that (cutting, moving, faces, effects) is done here.

## Lessons taken from the earlier prototype

- Its art level is the bar; its stillness is what to avoid: the board did not change at all between spins, and she held one pose through a win.
- Its largest win was under 5,000x: this one reaches 25,000x.

## Log

- 31 Dec 2026: maths built and weighed; `pressureWash` event, wash effect (`game/washFx.ts`), gauge (`shell/GaugeMeter.svelte`); game
  runs on stand-in art. Fixed while filming: small wilds showed over the washed reel in a win; on a phone the water came from off the
  screen and went thin pointing up. The win checker now adds up the washes itself.
- Open: spin and win timings against the brief have not been measured. Skip and reload during a wash are written but not tested.
  Name not yet checked on Engine.
