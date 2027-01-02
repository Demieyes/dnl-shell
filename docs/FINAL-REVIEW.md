# Final review (harsh)

Every game goes through this before Dylan sees a build and again before it is submitted.
It is judged against the 10 most-played Engine games on Stake (`tools/review/benchmark.json`,
played in Fun Play on 14 Dec 2026: numbers and notes only, nothing copied).

```
DNL_GAME=<id> pnpm dev                        (running)
node tools/review/capture.mjs <id>            intro, idle, spin, tease into a bonus, big win, phone
python3 tools/review/score.py <id>            measured scores + release/<id>/review-contact.jpg
```

Then Claude grades the looked-at categories in `release/<id>/REVIEW.md` from the contact sheet,
next to the benchmark notes, bluntly. Any category under 7 is a fail; the game passes only with
no fail and an average of 8 or more. A fail lists the fixes in order of impact.

Re-capture the benchmark every month or so (the top 10 changes), and grow it to 50 games.

## Hard checks (Dylan's notes, Dec 2026)

Run on every game we make or change, before the harsh review. Any FAIL is fixed first.

```
python3 tools/check-art.py <id>       FIRST. Engine's "low quality assets": few flat tones, thick outline, painted win numbers,
                                      no emoji, no fades, menu in the board's frame, phone copies up to date.
                                      package-release will not pack a game that fails it.
node tools/check-layout.mjs <id>      spin button clear of bar decoration (snow caps, trims) at 6 sizes;
                                      mascot at least 70% above the bar's buttons on phones (390x844, 375x667)
                                      title films never over the character's face on phones (390x844, 375x667, 390x664);
                                      gold plates fill at most 86% of a cell, so they stay off the frame;
                                      bonus menu: no card under the close button or the bar, none off screen;
                                      the DNL Studios intro and logo are the current brand files
python3 tools/check-loops.py <id>     every looping film (intro cards, idle, backgrounds) wraps with no visible cut;
                                      no character clip cut off by its picture's edge (cape, arm or prop sliced)
node tools/check-character.mjs <id>   the character is the same size at rest and in every clip, never gone while a clip loads;
                                      every picture game.js names is there (the Buy coin was a plain disc for want of its file)
node tools/check-tap.mjs                a finger anywhere on the board reaches the reels, on three phone shapes
node tools/check-roll.mjs               turning reels stop on the round's own symbols at any frame rate (board.roll games)
node tools/check-banner.mjs "<bonus>" <max win book>   the big-win signs stay on the board and off the spin button, every screen size
node tools/check-skip.mjs <id>        one tap stops a bonus spin at once (walking wilds included)
python3 tools/review/style.py <id>    drawn like the games that passed (thick dark outlines), not like the rejected ones; then look at
                                      release/<id>/style-contact.jpg, and at the character beside Trash Alley's and Goat's
python3 tools/check-wins.py <id> <maths folder>
                                      wins match the paytable; the mystery buy shows its odds in % and they match the maths
```

- Nothing may lie over the spin button (Snowball's snow cap did).
- The mascot faces the board on every screen shape, in his rest clip and in every move.
- The mascot must be well seen on phones, small phones included; he may shrink or tip onto the frame's edge, never onto the reels.
- A looping film whose last frame doesn't meet its first gets a 1-second crossfade at the wrap.
- Vampire Husband (Dec 2026): the title films sat over his face on phones; three clips had his cape sliced by the
  picture's edge; the gold plates met the frame; a tap during the bats' walk was lost; the mystery buy had no %.
  Each is now a hard check above.

- Front decor (rose bushes) stays in front of the character while his clips cross-fade (check-layout row "rose bushes in front of the character").
- After a bonus (played or skipped) every cell shows its symbol in full: nothing covers it (check-layout row "symbol plates always mounted"; bench: buy, skip, look).
- A round left in a bonus resumes where it stopped: same spin, same total, bats where they stood (bench: vhresume.mjs, dev_resume_event).
- A max-win chance shown on a feature card matches the maths (check-wins: "max-win chance shown").

`node tools/check-weight.mjs <id>` (after a build): how much a phone fetches before the first spin, the bonus scene's own
picture, a win move for every symbol, and the replay card at every size. Any FAIL stops the release.

## What Engine means by "Low quality assets" (their tooltip, seen 27 Dec 2026)

"Heavy reliance on generic or AI art, standard fonts, emoji icons or gradient fills". Any one of these is a FAIL here too:

- **Generic or AI look:** symbols, character and scene must look drawn by one hand. Lay the symbols beside the character at the same size. Shiny, faceted or realistic symbols next to a flat cartoon character fail. So does art that turns to mush at 60 px.
- **Standard fonts:** win amounts are painted (`ui/digits.png` + `digits` in game.js), never a font. The three games that passed on this shell all have them; Hot Mess, Squawk, Wicker and Gear Jammer did not.
- **Emoji:** no star eyes, hearts, white ghosts, smileys, or anything a phone keyboard has.
- **Gradient fills:** panels, buttons and lettering in flat tones with hard edges. The menu wears the game board's own frame (`ui/deck-frame.webp`).

Our own score does not predict theirs: Hot Mess got 8.8 on this sheet and failed.

## The builder's own grades do not predict Engine's reviewers (1 Jan 2027)

Full Service was graded 9.0 by the session that built it and failed the same night: Low quality assets x2, Poor animations x2.
- The looked-at grades are a list of faults to fix, never a reason to submit. Never quote them to Dylan as a sign that a game will pass.
- Measured against the games that passed (Goat, Trash Alley, Vampire Husband), its symbols' travel (12% of their height), shape change (45%)
  and fine detail were all inside the passing range. Those measures do not tell a pass from a fail either.
- Before a submit, someone who did not build it looks first (Engine points studios to its Discord community for this).
