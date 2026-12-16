"""Brings the LLMdB sound pack for Snowball Brawl into the game: each rendered WAV becomes a .webm (Opus) and an .mp3
under assets/audio/, under the names the shell and game.js use. LLMdB itself stays outside this repository (our own
games only, never shared); only the sound it rendered, the profile and scores we wrote for it and its rights note live
here (source/llmdb/).

Dylan, 15 Dec 2026: no twang and no chimes, ever; solid sounds like Goat and Captain Squawk. The pack's profile
(source/llmdb/profile.json) keeps every chime, bell, harp and pluck out of the effects and the music.

The pack is made in an LLMdB folder (scores/snowball_brawl_pack) with:
  python tools/llmdb.py pack --game snowball_brawl --sheets
Usage (from games/snowball-brawl): python3 source/tools/import_llmdb.py <llmdb folder>"""
import os, shutil, subprocess, sys

LLMDB = sys.argv[1]
PACK = os.path.join(LLMDB, 'out', 'packs', 'snowball_brawl')
SCORES = os.path.join(LLMDB, 'scores', 'snowball_brawl_pack')
OUT = 'assets/audio'
FILES = {  # pack file -> game file (without extension): the shell's twelve sounds, as Goat has, and nothing more
    'music_base_base': 'music-base', 'music_base_bonus': 'music-bonus',
    'stinger_bigwin': 'stinger-bigwin', 'stinger_maxwin': 'stinger-maxwin',
    'reel_stop_3': 'sfx-reelstop',       # each column of the board lands
    'win_highlight_1': 'sfx-win',        # symbols connect
    'scatter_land_1': 'sfx-bonusland',   # a present or snow globe lands
    'quick_stop_1': 'sfx-wildland',      # a snowball smash: a bomb bursts, the entrance's snowballs hit
    'bonus_trigger_1': 'sfx-bonustrigger', 'transition_1': 'sfx-transition',
    'button_1': 'sfx-click', 'toggle_1': 'sfx-confirm',
}
# Dylan, 15 Dec 2026: the bonus sounds were too twangy and rang on into the next sound. These go in lower (pitched
# down by `rate`) and cut short with a fade (`seconds`), so a landing, the trigger and the scene change never pile up.
SHAPE = {'sfx-bonusland': (0.8, 0.9), 'sfx-bonustrigger': (0.84, 2.4), 'sfx-transition': (0.9, 1.8), 'sfx-win': (0.9, 0.8)}
os.makedirs(OUT, exist_ok=True)
os.makedirs('/tmp/snowball_shaped', exist_ok=True)
for src, name in FILES.items():
    wav = os.path.join(PACK, 'audio', src + '.wav')
    if name in SHAPE:
        rate, seconds = SHAPE[name]
        sr = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=sample_rate', '-of',
                                 'csv=p=0', wav], capture_output=True, text=True, check=True).stdout.strip())
        shaped = f'/tmp/snowball_shaped/{name}.wav'
        fade = min(0.35, seconds / 3)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af',
                        f'asetrate={int(sr * rate)},aresample={sr},atrim=0:{seconds},afade=t=out:st={seconds - fade}:d={fade}',
                        shaped], check=True)
        wav = shaped
    # Opus in WebM (gapless, so loops close cleanly) and an MP3 for anything without Opus
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libopus', '-b:a', '112k', os.path.join(OUT, name + '.webm')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libmp3lame', '-q:a', '3', os.path.join(OUT, name + '.mp3')], check=True)
    print(src, '->', name)
os.makedirs('source/llmdb', exist_ok=True)
for f in ('RIGHTS.txt', 'README.md'):
    if os.path.exists(os.path.join(PACK, f)):
        shutil.copy(os.path.join(PACK, f), 'source/llmdb/' + f)
for f in ('profile.json', 'brief_base.json', 'compose.py', 'stingers.py', 'idle.py'):
    shutil.copy(os.path.join(SCORES, f), 'source/llmdb/' + f)
