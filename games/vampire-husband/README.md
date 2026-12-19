# Vampire Husband

Runs in the DNL shell: `DNL_GAME=vampire-husband pnpm dev`.

## Maths

`math/` and `dev-books/` come from `maths/vampire-husband` (see its README for the run and
the results): 5x4, 1,024 ways, Bat Swarm walking wilds, nine ladder features, 96.70% in
every mode, 50,000x. `dev-books/` holds 150 rounds per mode for the dev server only.

## Where the assets came from

Imported on 11 December 2026 from the earlier Vampire Husband page
(claude.ai artifact "Vampire Husband", version 1796785978-8c20).

| Slots | Source | Note |
| --- | --- | --- |
| `symbols/L1` to `L5` | `source/low-symbols-concept-B.png` (Layer, GPT Image 2.6 Sunburst) | A, K, Q, J, 10. Enlarged 1.2x. |
| `symbols/H1` to `H4`, `W`, `S` | `art/H1..H4, Wgold, B` | 320 px enlarged to 512. WILD and BONUS are painted in. |
| `backgrounds/base*` | `art/bg-land`, `art/bg-port` | Enlarged. |
| `backgrounds/bonus*` | derived from the base scenes | A red colour grade, not painted art. Stand-in. |
| `frame/reels.png` | `art/frame` | Stretched to the shell's frame slot. |
| `character/*.webm`, `poster.png` | `clips/idle, win_big, bonus_trigger, win_epic` | Packed colour-plus-matte MP4 converted to VP9 with alpha, 24 fps. |
| `titles/*`, `banners/*`, `cards/feature-1`, `-7`, callouts | `art/logo`, `art/ui/*` | Enlarged. No "amazing" banner; that tier is skipped in `game.js`. |
| `cards/feature-5`, `-6`, `-8`; `titles/feature-4`, `-5`, `-6`, `-8` | `art/ui/card-spins, card-maxh, card-super` and `art/ui/t-batattack, t-batswarmspins, t-maxhusband, t-superbatswarm` | The first build's own art. The Layer paintings made for cards 5, 6 and 8 are kept in `source/cards` but not used. |
| `cards/feature-2`, `-3`, `-4`, `-9` | `source/cards/*.jpg` (Layer, GPT Image 2.6 Sunburst, 11 December 2026) | Painted from a written description of cards 1 and 7, not from the images themselves, so the groom is drawn a little older and more detailed than on those two. Cropped to 1.6:1. |
| `audio/*` | `snd/*` | win, bell, wild, bonus, bat, click, bigwin. |
| `audio/sfx-spin`, `sfx-countup`, `sfx-countend`, `stinger-maxwin` | Layer, ElevenLabs Sound Effects v3, 11 December 2026 | Picked by ear on the sound picker page (spin take B, count-up finish take B). Trimmed and levelled. |
| `audio/music-base.mp3` | Layer, ElevenLabs Music, 11 December 2026 | Slow wedding waltz for string quartet, 96 BPM, cut to exactly 16 bars (30 s). Picked by ear. The first build's track is kept in `source/audio`. |
| `audio/music-bonus.mp3` | made from `audio/music-base.mp3` | The main-game waltz 20% faster at the same pitch (115 BPM), 16 bars, 25 s. Picked by ear. The first build's track is kept in `source/audio`. |
| `audio/sfx-bonustrigger.mp3` | `source/audio/sfx-bonustrigger-first-build.mp3` | The first build's bonus sound with the drum hits at its end (from 1.34 s) cut off and the swell left to ring out. |
| `audio/sfx-reelstop.mp3` | `source/audio/reelstop-lifted-from-vampire-bride.wav` | The Vampire Bride reel stop, lifted from a screen recording of the live game by averaging 116 stops so the music under them cancels. The Voodoo Doll one and the first build's stop are kept beside it. |
| `ui/dnl-mark.png` | `art/dnl-mark.png` | |

Not brought over: the DNL intro video, the loss-streak, bat-attack and max-win
clips, the tease sound, the extra feature cards and titles (no slot or no maths
for them yet).


## Sound (Dec 2026)

Six effects are ElevenLabs Sound Effects v3 takes made through Layer, picked by Claude at Dylan's ask (originals in
source/audio/elevenlabs; trimmed and levelled when copied in): reel stop = muted wood knock (reelstop C), bonus land =
deep drum thump on a coffin (coffin C; the shell raises it a step for each later coffin), wild land = wing whoosh into a
thump (batwild B), win = soft thud with a low cello note (win A), bonus trigger = coffin bursts open and bats fly out
(bonus A), transition = big cape swirl (whoosh A). Music, stingers, click and confirm are unchanged.
