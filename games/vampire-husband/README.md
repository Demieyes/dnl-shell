# Vampire Husband

Runs in the DNL shell: `DNL_GAME=vampire-husband pnpm dev`.

## Stand-in maths

`math/` and `dev-books/` are copies of the sample lines maths (5x3, 20 lines,
free spins with multiplier wilds, 5,000x). They are there so the art, bar and
bonus menu can be judged in the shell. Vampire Husband's own maths (5x4, the
nine-feature ladder at 96.70%, Bat Swarm walking wilds, 50,000x) is not built.

## Where the assets came from

Imported on 11 December 2026 from the earlier Vampire Husband page
(claude.ai artifact "Vampire Husband", version 1796785978-8c20).

| Slots | Source | Note |
| --- | --- | --- |
| `symbols/L1` to `L5` | `source/low-symbols-concept-B.png` (Layer, GPT Image 2.6 Sunburst) | A, K, Q, J, 10. Enlarged 1.2x. |
| `symbols/H1` to `H4`, `W`, `S` | `art/H1..H4, Wgold, B` | 320 px enlarged to 512. WILD and BONUS are painted in. |
| `backgrounds/base*` | `art/bg-land`, `art/bg-port` | Enlarged. |
| `backgrounds/bonus*` | derived from the base scenes | A red colour grade, not painted art. Stand-in. |
| `frame/reels.png` | `art/frame` | Stretched to the 5x3 window; drawn for a 5x4 board. |
| `character/*.webm`, `poster.png` | `clips/idle, win_big, bonus_trigger, win_epic` | Packed colour-plus-matte MP4 converted to VP9 with alpha, 24 fps. |
| `titles/*`, `banners/*`, `cards/*` | `art/logo`, `art/ui/*` | Enlarged. No "amazing" banner; that tier is skipped in `game.js`. |
| `audio/*` | `snd/*` | stop, win, bell, wild, bonus, bat, click, bigwin, both music tracks. |
| `ui/dnl-mark.png` | `art/dnl-mark.png` | |

Not brought over: the DNL intro video, the loss-streak, bat-attack and max-win
clips, the tease sound, the extra feature cards and titles (no slot or no maths
for them yet).
