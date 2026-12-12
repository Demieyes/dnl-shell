# Dumpster Fire: source art (12 Dec 2026)

Made on Layer (session "Dumpster Fire style test"). Style: flat cartoon, thick dark outline, one colour per symbol.

- `art/`      pictures as generated: whole symbols, parts sheets, the raccoon on green
- `parts/`    each parts sheet cut into separate pieces
- `layers/`   per symbol: the pieces fitted back onto a 1024 x 1024 canvas, bottom to top, with `layers.json`
              (hidden layers pop in on a win). Made by `register.py`.
- `symbols/`  flat 512 px symbols
- `keys/`     the raccoon's start frames for the video model (green, small green, small blue)
- `clips.json`, `clips_bigwin.json`  how the five raccoon clips are cut from the videos

Raccoon videos (minimax-h3-max, 1080x1920, 6 s, about 8.9 CU each): idle, win, bigwin (blue screen), letdown, tease.
The video files are not in the repo (about 10 MB each); they are in the Layer session.

Known rough spots: one donut sprinkle sits off its place; the scatter's flames and lid are a little smaller than in the
whole picture; the petrol can's flame swings too far in the template win clip.
