# Bad Ink: music

## Decided (29 Dec 2026): two rock songs made with the studio's own sound toolkit

Dylan asked to try the toolkit instead ("Maybe use ... for this one?") and approved these two by ear ("Sure that works"):
- Main game: a garage-rock strut, E dorian, 140 bpm, 41.1 s loop (`assets/audio/music-base`).
- Cover-Up free spins: a second rock song of its own, A minor, 150 bpm, 51.2 s loop (`assets/audio/music-bonus`).

What he turned down on the way: the bonus as the main tune with more instruments ("The bonus song should just be different")
and a swing song with saxes ("no it's bad. Go back to another rock song"). So for this game: the bonus is its own song, and it
stays rock.

The scores live with the toolkit, outside this repo (`scores/bad_ink_pack`: `compose.py`, `compose_bonus.py`). Both recordings
passed its checks; `source/tools/make_music.py` sets the level and writes the game files. `audio` in game.js has the studio's lanes
and ducking; `tools/check-sound-overlap.mjs` passes in the main game and in a Cover-Up bonus.

## Earlier: the free Soundza options sent to him the same day (none picked)

Soundza's weekly free budget ran out while making these (other sessions used it): 1 loop made, 3 refused.
Loops (Stable, 15 a week) are back about 30 Dec 2026 3:30 PM Eastern; full songs (Lyria, 5 a week) about 1 Jan 2027 5:40 PM.

## Main game
- NEW, made for Bad Ink: rockabilly surf loop, 150 bpm, 38.4 s, seamless. Soundza music id `g3w3ej4ifbzv5889fxed3iao`,
  WAV https://soundza.com/g/cmy97bm6x004f07lc4vcnwxp8 (MP3 preview `?format=mp3`, intro `?format=intro`). AI-made.
- Catalog: Blues Shuffle 1 (`ry682xq5uuloy4hzjk3fz5ay`, 93 s), Funk-Rock Action Montage 2 (`xjjlr7mtg6png2pk2l7dqz3e`, 117 s). AI-made.

## Bonus
- Catalog: Energetic Sports Rock Intro 7 (`eqa17s7p4ja647x5ogxnm7ni`, 179 s), Energetic Sports Rock Intro 5
  (`ham5xkplf9g2v7rcz4a3thhm`, 76 s). AI-made. No true fast rockabilly in the catalog: the three bonus loops asked for
  (psychobilly punk 184 bpm, hard garage rock 152 bpm, and a second main-game groove at 116 bpm) were refused for budget
  and are still to make if he wants them.
