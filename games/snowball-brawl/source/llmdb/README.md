# Snowball Brawl: sound pack

Made by LLMdB. Style winter, key G major, 116 BPM, 4/4. Every note was rendered by your copy of LLMdB from code and public-domain (CC0) recordings: you own it. Sources are listed at the end.

## How to use it

- Music plays at -16.0 LUFS; every other cue is already balanced against it, so play them at unity (0 dB) unless the table says otherwise. Every file peaks at or below -1.5 dBTP, so web encoders (AAC, MP3) will not clip it.
- **pick**: `random` = choose any file each time (no two plays alike); `index` = the game chooses (reel number, scatter count, streak step); `sequence` = files in order (on/off, rising steps).
- **loop**: seamless at the sample level. Loops marked *music sync* start on the next beat of the music.
- **duck**: lower the music by this many dB while the cue plays, then bring it back over the release time.
- `music_base` has two layers of the same length (base, bonus): play both together and cross-fade on the bar.
- The web export (`tools/export_pack.py`) turns this folder into sprites, `sounds.json` and `cues.json` for the player in `runtime/`.

## Reels

| cue | when it plays | files | pick | loop | level | duck |
|---|---|---|---|---|---|---|
| `spin_start` | spin button pressed; reels start | spin_start_1.wav, spin_start_2.wav, spin_start_3.wav | random |  | -14.5 LUFS max |  |
| `spin_loop` | while the reels spin; one bar at the music tempo; stop it on the last reel stop | spin_loop_1.wav | random | yes, music sync, 1 bar | -15.0 LUFS max |  |
| `reel_stop` | each reel stopping, index = reel 1..N (left to right, a semitone up each) | reel_stop_1.wav, reel_stop_2.wav, reel_stop_3.wav, reel_stop_4.wav, reel_stop_5.wav, reel_stop_6.wav | index |  | -14.3 LUFS max |  |
| `quick_stop` | slam stop: all reels at once | quick_stop_1.wav, quick_stop_2.wav | random |  | -12.2 LUFS max |  |

## Symbols

| cue | when it plays | files | pick | loop | level | duck |
|---|---|---|---|---|---|---|
| `symbol_land` | a plain symbol landing (optional; tumble games) | symbol_land_1.wav, symbol_land_2.wav, symbol_land_3.wav | random |  | -13.4 LUFS max |  |
| `special_land` | a high-pay or feature symbol landing | special_land_1.wav, special_land_2.wav, special_land_3.wav | random |  | -12.5 LUFS max |  |
| `scatter_land` | scatter landing, index = how many scatters so far (1..5), rising | scatter_land_1.wav, scatter_land_2.wav, scatter_land_3.wav, scatter_land_4.wav, scatter_land_5.wav | index |  | -12.3 LUFS max | -2.0 dB / 0.4 s |
| `wild_land` | a wild landing | wild_land_1.wav, wild_land_2.wav, wild_land_3.wav | random |  | -12.8 LUFS max |  |
| `win_highlight` | a winning line or cluster lights up | win_highlight_1.wav, win_highlight_2.wav, win_highlight_3.wav | random |  | -14.0 LUFS max |  |

## Wins

| cue | when it plays | files | pick | loop | level | duck |
|---|---|---|---|---|---|---|
| `win_tier_1` | small win | win_tier_1_1.wav | random |  | -14.0 LUFS max | -3.0 dB / 0.6 s |
| `win_tier_2` | medium win | win_tier_2_1.wav | random |  | -12.4 LUFS max | -4.0 dB / 0.8 s |
| `win_tier_3` | big win | win_tier_3_1.wav | random |  | -10.8 LUFS max | -6.0 dB / 1.0 s |
| `win_tier_4` | mega win (half-bar build, starts on the beat) | win_tier_4_1.wav | random |  | -9.3 LUFS max | -8.0 dB / 1.2 s |
| `win_tier_5` | epic win (one-bar build, starts on the beat) | win_tier_5_1.wav | random |  | -7.5 LUFS max | -9.0 dB / 1.5 s |
| `countup_loop` | while the win amount counts up; one bar, in key and tempo | countup_loop_1.wav | random | yes, music sync, 1 bar | -15.2 LUFS max | -6.0 dB / 0.5 s |
| `countup_end` | the count-up lands (stop countup_loop) | countup_end_1.wav | random |  | -12.9 LUFS max | -4.0 dB / 0.8 s |
| `coin` | a coin (collect meters, small awards) | coin_1.wav, coin_2.wav, coin_3.wav | random |  | -13.0 LUFS max |  |

## Features

| cue | when it plays | files | pick | loop | level | duck |
|---|---|---|---|---|---|---|
| `anticipation` | while the last reels spin with a bonus possible; two bars on the dominant | anticipation_1.wav | random | yes, music sync, 2 bars | -13.0 LUFS max | -6.0 dB / 0.4 s |
| `near_miss` | the bonus just missed (stop anticipation) | near_miss_1.wav | random |  | -14.0 LUFS max |  |
| `bonus_trigger` | enough scatters landed: the bonus is won | bonus_trigger_1.wav | random |  | -9.3 LUFS max | -10.0 dB / 1.5 s |
| `bonus_intro` | the transition into the bonus (with stinger_bonus_intro) | bonus_intro_1.wav | random |  | -10.9 LUFS max | -8.0 dB / 1.0 s |
| `bonus_outro` | the transition back to the base game (with stinger_bonus_outro) | bonus_outro_1.wav | random |  | -12.5 LUFS max |  |
| `freespin_start` | each free spin starting | freespin_start_1.wav, freespin_start_2.wav, freespin_start_3.wav | random |  | -13.4 LUFS max |  |
| `retrigger` | more free spins won | retrigger_1.wav | random |  | -10.5 LUFS max | -6.0 dB / 0.8 s |
| `multiplier_up` | a multiplier going up (3 steps, rising) | multiplier_up_1.wav, multiplier_up_2.wav, multiplier_up_3.wav | sequence |  | -12.4 LUFS max | -3.0 dB / 0.4 s |
| `tumble` | symbols tumbling down (cascade) | tumble_1.wav, tumble_2.wav, tumble_3.wav | random |  | -13.1 LUFS max |  |
| `streak_up` | tumble or glaze streak step, index = step 1..8 (each higher and brighter) | streak_up_1.wav, streak_up_2.wav, streak_up_3.wav, streak_up_4.wav, streak_up_5.wav, streak_up_6.wav, streak_up_7.wav, streak_up_8.wav | index |  | -14.0 LUFS max | -2.0 dB / 0.4 s |
| `collect` | coins or values collected into a meter | collect_1.wav, collect_2.wav, collect_3.wav | random |  | -12.8 LUFS max |  |
| `transition` | scene change: file 1 into a feature screen (rising), file 2 back out (falling) | transition_1.wav, transition_2.wav | sequence |  | -13.0 LUFS max |  |

## Music

| cue | when it plays | files | pick | loop | level | duck |
|---|---|---|---|---|---|---|
| `music_base` | base game music; switch to the bonus layer for free spins (on the bar) | music_base_base.wav, music_base_bonus.wav | random | yes, 24 bars | -16.0 LUFS |  |
| `music_idle` | attract / idle screen: a sparse, quieter version of the base (fewer or no drums, the hook kept), seamless loop | music_idle.wav | random | yes, 24 bars | -17.0 LUFS |  |
| `stinger_bigwin` | over a big, mega or epic win (the music drops out under it) | stinger_bigwin.wav | random |  | -12.6 LUFS max | -30.0 dB / 2.0 s |
| `stinger_bonus_intro` | the bonus starts; then music_base on the bonus layer | stinger_bonus_intro.wav | random |  | -11.1 LUFS max | -30.0 dB / 1.0 s |
| `stinger_bonus_outro` | the bonus ends (total shown); then music_base on the base layer | stinger_bonus_outro.wav | random |  | -13.0 LUFS max | -30.0 dB / 1.0 s |
| `stinger_maxwin` | the maximum win is reached | stinger_maxwin.wav | random |  | -12.4 LUFS max | -30.0 dB / 2.0 s |

## UI

| cue | when it plays | files | pick | loop | level | duck |
|---|---|---|---|---|---|---|
| `button` | any button | button_1.wav, button_2.wav, button_3.wav | random |  | -19.1 LUFS max |  |
| `toggle` | switch on (1) / off (2) | toggle_1.wav, toggle_2.wav | sequence |  | -19.0 LUFS max |  |
| `bet_up` | bet raised | bet_up_1.wav, bet_up_2.wav, bet_up_3.wav | sequence |  | -18.0 LUFS max |  |
| `bet_down` | bet lowered | bet_down_1.wav, bet_down_2.wav, bet_down_3.wav | sequence |  | -18.6 LUFS max |  |
| `error` | not allowed | error_1.wav | random |  | -19.1 LUFS max |  |
| `autoplay` | autoplay on (1) / off (2) | autoplay_1.wav, autoplay_2.wav | sequence |  | -18.1 LUFS max |  |

## Sources

- VCSL: Versilian Community Sample Library (Versilian Studios): CC0 1.0 (https://github.com/sgossner/VCSL)
- VSCO 2 Community Edition (Versilian Studios): CC0 1.0 (https://github.com/sgossner/VSCO-2-CE)
- Karoryfer Samples open-source libraries (incl. Virtuosity Drums with Versilian Studios): CC0 1.0 (https://github.com/sfzinstruments)
