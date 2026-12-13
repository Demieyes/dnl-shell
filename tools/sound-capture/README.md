# Sound capture (study tool)

Learns how top slots use sound. Nothing captured goes into our games: it feeds the studio sound
standard and the prompts we generate our own sounds from.

1. Open the game on Stake in **Fun Play** and check it says Fun Play / demo before anything else.
2. Move the tab to the game's own address (the iframe's src), then to the final game page it lands on.
   Save that address in `window.name` as `dnl:<address>` and open one of the game's own `.js` files.
3. Run `hook.js` there (it reads the address from `window.__dnlTarget`, set from `window.name`).
   The game loads with the hooks in place.
4. Play a set routine, calling `__dnlMark('spin')` and so on before each action: intro, 4 or more spins, a bonus buy, the
   bonus to the end, total win, back to the game.
5. `await __dnlExport('game-name')` saves one `game-name-capture.dnlcap` to Downloads.
6. Here: `python3 -I unpack.py <file> <dir>` then `python3 -I analyze.py <dir>` writes
   `analysis.json`, `summary.md` and `sheet.png`.
