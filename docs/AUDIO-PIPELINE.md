# DNL audio pipeline

How a DNL game gets its sound, from the first list to files the shell plays. Two parts:

- **DNL Audio Workstation** (a private claude.ai app, Dylan's): soundboards per game, library search and AI
  generation through the Soundza connector, a sound-list assistant, a browser editor, licence tracking, export.
- **tools/audio-lab** (this repo): the event catalogue and standard (`events.json`) and `lab.py`, which
  measures, processes, encodes, checks and installs sounds. ffmpeg + numpy only, no outside service.

## The flow for a new game

1. **Sound list.** Describe the game on the workstation's Sound list tab (or run
   `python3 -I tools/audio-lab/lab.py requirements <game>` for an existing one: it writes
   `games/<game>/source/SOUND-SHEET.md/.json`). Every event that can carry sound, with its role, length,
   variants, rising steps and the shell hook that plays it. `wired: false` means no shell code plays it yet.
2. **Find.** Soundboard → Find searches Soundza (real recordings first; AI hidden by default). Other libraries
   open in a new tab with the same words. Add options to the slot; each keeps its source and licence.
3. **Make.** Generate: AI effects (1-3 takes), variations of a library sound, music loops (Stable) or full
   tracks (Lyria), all through Soundza, free, marked AI. ElevenLabs, Mirelo, Sonilo and other Layer models: ask
   Claude (they use Layer credits and need Dylan's OK each time).
4. **Choose.** One option per slot on the soundboard.
5. **Edit** (optional). Workstation editor: trim, silence removal, loudness to the slot's role, fades,
   pitch/speed, bass, brightness, layering, loop crossfade, batch. Saves WAVs or keeps them for the export.
6. **Process and install.** Export → "Queue these picks for Claude", then say "run the audio jobs for <game>".
   Claude reads the job from the workstation's database, writes `games/<game>/source/audio-picks.json` and runs
   `lab.py export <game>`: download, trim, level to the role, variants, .webm + .mp3, check, manifest, credits,
   zip. With `--apply` the files go into the game; Dylan auditions before anything ships.

## lab.py

```
python3 -I tools/audio-lab/lab.py requirements <game> [--out PATH]
python3 -I tools/audio-lab/lab.py check <file|dir> [--role R] [--json]
python3 -I tools/audio-lab/lab.py process <in> <out.wav> --role R [--pitch ST] [--speed X] [--loop] [--fade MS] [--gain DB]
python3 -I tools/audio-lab/lab.py vary <in> <outdir> --role R [--count N] [--spread S]
python3 -I tools/audio-lab/lab.py layer <out.wav> <a.wav> <b.wav@80:-6> ... --role R
python3 -I tools/audio-lab/lab.py sheet <file|dir> <out.png>
python3 -I tools/audio-lab/lab.py export <game> [--picks FILE] [--apply]
```

`audio-picks.json`: `{"<event id>": {"file": path or https link, "variants": [...], "title", "source", "license",
"url", "author", "ai": bool, "pitch": semitones, "speed": x, "gain": dB, "steps": semitones per rising step}}`.
A pick with no licence is never exported. The export writes `out/<game>-audio/` (files, `audio-manifest.json`
with the `audio.fx` mapping to paste into game.js, `SOUND-CREDITS.md`) and `out/<game>-audio.zip`.

## The standard (events.json roles)

File levels, before the game's own `audio.volumes`; calibrated on the approved Goat of Valhalla and Captain
Squawk files. One-shots are measured by their loudest 400 ms (EBU R128 momentary max), music and stingers by
integrated loudness. True peak at most -1 dB everywhere.

| role | target | for |
|---|---|---|
| music | -16 LUFS integrated, loops cleanly | base and bonus loops, levels |
| ambience | -40 LUFS integrated | place sound under the music |
| stinger | -15 LUFS integrated | big win, max win, bonus in/out |
| impact | -12 LUFS max | multiplier hit, wild, bonus trigger, symbol clear |
| bonus | -12 LUFS max | bonus symbol landing (rises in steps, one cuts the last) |
| land | -14.5 LUFS max | reel/column landing (then turned right down in the game) |
| win | -14 LUFS max | connect, win end low/over |
| build | -13 LUFS max | anticipation |
| whoosh | -14 LUFS max | transitions, board drop |
| tick | -14 LUFS max | count-up |
| ui | -19 LUFS max | click, confirm |

Rules that sit on top (docs/SOUND-STANDARD.md and the studio rules): solid sounds, no chimes or twangs, no
voices, game sounds not money sounds, landings very quiet with 3-5 variants, scatter landings short and rising,
wins scale with the count-up (not by getting longer), big wins layered and escalating, bonus music its own
piece, transitions that feel like an event, at most about 12 core sounds plus variants, every file passes
`lab.py check`, never fix a sound by loosening a check.

## Where sound may come from

Checked December 2026 against each provider's own terms (re-check before relying on a new one; not legal advice):

| source | for DNL games | notes |
|---|---|---|
| Soundza (connector) | yes | royalty-free in commercial games, no gambling restriction, no attribution; not exclusive; no AI training |
| LLMdB renders | yes | our own, CC0 samples; DNL games only; LLMdB stays out of this repo |
| Freesound | CC0 yes, CC-BY with credit | never NC or Sampling+; API commercial use is agreed case by case with UPF, so use the website |
| Sonniss GDC bundles | yes | royalty-free in games, no attribution, no AI training |
| Pixabay | yes | Content License, no attribution; no standalone redistribution |
| ElevenLabs SFX | yes on a paid plan (or via Layer) | combined with other material only; Eleven Music self-serve excludes commercial multi-platform games |
| ZapSplat | with credit, or Premium | games allowed; free tier needs "zapsplat.com" credit |
| Adobe Stock audio | check | games need the Audio Extended License; gambling terms not confirmed |
| Mixkit | effects check, music no | Mixkit music is barred from video games |
| Epidemic Sound, Artlist | no | creator licences; Artlist bars real-money gambling; games need Enterprise deals |

## Stake Engine

Verified in the Engine approval guidelines: the UI must include an option to disable sounds; audio and visual
assets must be unique (web-sdk sample assets are not approved); the build is static files. Engine sets no audio
format: our shell (Howler) loads a `.webm` (Opus, gapless loops) and an `.mp3` (44.1 kHz) for each sound.
Approved games can be offered across the Engine network, so licences must cover a game on several sites.
