# DNL sound standard (v1)

Built from 8 games captured in Fun Play with `tools/sound-capture` (study only; nothing captured goes
into our games): Le Bandit, Le Zeus, Le Pharaoh, Le Darkchaun, Le King (Hacksaw, cartoon raccoon),
Pizza Pizza Pizza, Sweet Bonanza 1000, Man vs Ape. Hacksaw names its files, which shows the system
plainly; the others match it.

## 0. Where the sound comes from

Effects and stingers are rendered with LLMdB (Dylan's licence: our own games only; the tool is kept out of this
repository). Each game keeps its LLMdB profile and the pack's RIGHTS.txt in `source/llmdb/` and imports the
rendered files with `source/tools/import_llmdb.py`. Game sounds, not money sounds: no coins, no cash registers.
Materials come from the theme (Dumpster Fire: metal, wood, glass).

## 1. Music: levels, not one track
- Each mode has **4 levels of the same piece** (`level_0` to `level_3`), same length (21-46 s), same
  tempo, getting louder and fuller (about -23 dB at level 0 up to -11 dB at level 3). The game moves
  up a level as the round heats up.
- Main game, each bonus and the top bonus each get their **own piece**, usually faster or in a new key.
  Typical tempos 89-152 BPM.
- A short **intro sting** (1-7 s) starts the game; **total-win stings** (4-7 s) close a bonus.
- Instrumental only (our rule too).

## 2. Ambience bed under the music
- Every raccoon game runs a **quiet place sound** under the music: city ambience, street ambience,
  forest, jungle. Level -35 to -48 dB, 20-100 s loop. Night versions for the bonus.

## 3. Land sounds: themed material, 3-5 variants
- Each column or symbol landing plays one of **3-5 variants** of a short hit, 0.14-0.4 s, about
  -20 dB, so a full board never sounds like one sample repeated.
- The material **matches the theme**: `thump` (street), `stone` (Greek temple), `reel_stop`
  (forest), `button` (Vegas arcade). Sweet Bonanza gives each symbol group its own 0.2 s hit.
- A soft **board whoosh** (`dropgrid_in/out`, `dropswoosh_in`) at -44 to -51 dB when the board drops.

## 4. Wins
- Tumble/clear: `pop`, `tiny_pop`, `pop_glitter` (0.1-1.2 s, tonal, high).
- Count-up: a tiny **tick** (`count_blip`, 0.05 s) repeated, plus `coins_pour` / `coin_swoosh`.
- Win end: **two versions** - `win_end_bet_low` (paid under the bet) and `win_end_bet_over`.
- Big win: brass or full-band sting (`brass_mega`, about 2 s) over the music.

## 5. Bonus build-up
- `bonus_landed` for each bonus symbol, rising as more land; a long anticipation sound while the
  last reels or symbols fall.
- Theme flavour for specials: `light_flicker` (neon), `magic_reveal`, `arabic_impact`, `concrete`.

## 6. Character
- Voice lines in the character's accent for wins and letdowns (Le Bandit's "C'est des conneries!").
  Optional for us; music stays instrumental.

## Dumpster Fire: sound list from this standard
| event | what | notes |
|---|---|---|
| base music | 4 levels, about 30-40 s, gritty funk/garage, 100-110 BPM | level rises with the fire multiplier |
| bonus music | 4 levels, faster (125-135 BPM), new key, more fire | |
| ambience | night alley: distant traffic, buzzing lamp, dripping, a cat | under everything, -40 dB |
| land | 4 variants: metal bin-lid clank, cardboard thud, can rattle, bag thump | 0.15-0.3 s |
| board drop | soft whoosh | -45 dB |
| tumble clear | 3 pops with a little fire crackle | tonal, in the music key |
| fire multiplier up | whoosh-ignite, pitch up each step | sits on the plaque pop |
| petrol can | glug + flare | |
| count tick | tiny metal tick | 0.05 s |
| win end | low and over versions | |
| bonus symbol land | 4 steps rising (dumpster bang + flame) | already wired for pitch steps |
| anticipation | rising burn while the last symbols fall | |
| big win | brass + fire roar sting | |
| intro / total win | short stings | |
| UI | click, confirm | |

## 7. Production pipeline (v2, December 2026)
Sounds now come from the DNL Audio Workstation and `tools/audio-lab` (see docs/AUDIO-PIPELINE.md): the event
catalogue and loudness roles live in `tools/audio-lab/events.json`; every file is measured with
`lab.py check` before it ships. LLMdB stays a source alongside licensed libraries (Soundza first) and AI takes.
