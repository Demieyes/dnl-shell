# Dumpster Fire: source art (12 Dec 2026)

Made on Layer (session "Dumpster Fire style test"). Style: flat cartoon, thick dark outline, one colour per symbol.

- `art/`      pictures as generated: whole symbols, parts sheets, the raccoon on green
- `parts/`    each parts sheet cut into separate pieces
- `layers/`   per symbol: the pieces fitted back onto a 1024 x 1024 canvas, bottom to top, with `layers.json`
              (hidden layers pop in on a win). The six picture symbols were split by Layer's Seedream 5 Pro Layerize (0.73 CU a layer; run records in `layerize/`); the hidden sparkles and embers and the caps come from `register.py` and code.
- `symbols/`  flat 512 px symbols
- `keys/`     the raccoon's start frames for the video model (green, small green, small blue)
- `clips.json`, `clips_bigwin.json`  how the five raccoon clips are cut from the videos

Raccoon videos (minimax-h3-max, 1080x1920, 6 s, about 8.9 CU each): idle, win, bigwin (blue screen), letdown, tease.
The video files are not in the repo (about 10 MB each); they are in the Layer session.

Known rough spots: the scatter's template win clip swings its flames and lid too far; it needs its own clip.
Qwen Image Layered was tried on the scatter and rejected (blurry, mixed layers).
