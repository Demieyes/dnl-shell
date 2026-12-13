# Raccoon on LLM2D's FlipStage player (12 Dec 2026)

All five clips (idle, win, bigwin, letdown, tease) cut, encoded, packed and made into BlockStream files.
The binary files are not in the repo (330 MB with every format); they are in the work folder `/home/claude/df/cmp/assets/raccoon_video`
and can be rebuilt from the videos with `clips_all.json`.

- Encode: 926 frames, all with a KTX2 that passes the gate; 24 big-win frames kept as near misses (`--keep-best`, six of them `--near 1.25`).
- Joins: from every idle frame into every reaction a morph of 3 to 8 frames, none refused; each reaction's end morphs back in 3.
- Download, BlockStream: desktop (BC7) 74.5 MB at tier 1, 19.1 MB at tier 0.5; ASTC 76.2 / 20.4 MB. Big win alone is about 28 MB at tier 1.
  The same clips as VP9 alpha video: 10.7 MB.
- Test page (`main.ts`, `index.html`): headless Chromium with software GL, tier 1: 0 cuts, 0 late frames, GPU about 50 to 58 MB.
  A reaction is refused while another plays unless the graph lists it under `over`.
- BlockStream for bigwin tier 1 runs out of memory here with two packs at once: run it alone with `--parallel 1 --jobs 1`, one format at a time.

## Shipped files (12 Dec 2026)

The game ships the BlockStream files only (`bs7_*` BC7 for desktops, `bs_*` ASTC for phones, at tiers 1 and 0.5) plus `morphs.bin`.
The plain KTX2 packs (`<clip>_1.bin`, `<clip>_05.bin`, 145 MB) are left out: a graphics chip with neither BC7 nor ASTC
falls back to the video clips (checked with both formats blocked in the browser). They are kept in the work folder
`/home/claude/df/packs_aside`.
