# Studios

One folder per studio whose games are built on this shell. `game.js` names it (`studio: 'dice-studios'`); no name means DNL.

| File | What |
| --- | --- |
| `studio.js` | id and the name shown in the game |
| `assets/titles/studio-intro.mp4`, `studio.png`, `assets/ui/dnl-mark.png` | intro film, logo, menu mark: copied into each new game |

New game for a studio: `node tools/new-game.mjs <id> "<Title>" --studio dice-studios`

Dice Studios (DiceDad): everything is made from his own animated logo by `python3 tools/make-dice-studios-intro.py`. His file is
small (498 x 281), so swap in a bigger one when he sends it, run the tool, and copy the three files into his games
(`tools/check-layout.mjs` fails until they match).
