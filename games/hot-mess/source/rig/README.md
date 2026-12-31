# Hot Mess symbols as layers (30 Dec 2026)

- `../layers.py`: the parts of each symbol (read by `tools/layerize.py`).
- `../layers/<SYMBOL>/`: the layers it wrote, whole canvas (512 px), bottom to top, with `layers.json` and the fit numbers.
- `build.ts`: the rig of each symbol: every part's joint and widest turn, the blink, the flicker, three clips beside `static`:
  `idle` (2.8 s, closes on itself), `land`, `calm` (a small win: loose ends only). Big wins are the game's drawn sheets.
- `set.json`: the set file for the rigging tool.

They run inside a local LLM2D install (licensed to Dylan only, not in this repo): copy this folder to `subjects/hot-mess`,
`../layers` to `subjects/hot-mess/layers`, `set.json` to `subjects/sets/hot_mess.json`, then `npx tsx subjects/hot-mess/build.ts`,
`pnpm l2d batch set subjects/sets/hot_mess.json`, the describe-backs, and
`pnpm l2d export --target apps/shell --set subjects/sets/hot_mess.json --assets l2d-assets --base ./l2d`.

State: all ten built, no blocking lint finding, thirty clips read blind by fresh readers and passed (seven rounds), exported into
`../../assets/l2d/hot_mess` (the PNG twins of the WebP pages are left out). The pepper bomb (M) keeps its filmed blast.
