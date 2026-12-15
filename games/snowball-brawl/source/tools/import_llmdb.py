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
FILES = {  # pack file -> game file (without extension)
    # the shell's own slots
    'music_base_base': 'music-base', 'music_base_bonus': 'music-bonus',
    'reel_stop_3': 'sfx-reelstop', 'win_highlight_1': 'sfx-win', 'scatter_land_1': 'sfx-bonusland',
    'wild_land_1': 'sfx-wildland', 'bonus_trigger_1': 'sfx-bonustrigger', 'transition_1': 'sfx-transition',
    'button_1': 'sfx-click', 'toggle_1': 'sfx-confirm', 'stinger_bigwin': 'stinger-bigwin', 'stinger_maxwin': 'stinger-maxwin',
    # the tumble board's effects (game.audio.fx)
    'symbol_land_1': 'land-1', 'symbol_land_2': 'land-2', 'symbol_land_3': 'land-3',
    'tumble_1': 'pop-1', 'tumble_2': 'pop-2', 'tumble_3': 'pop-3',
    'quick_stop_1': 'smash-1', 'quick_stop_2': 'smash-2',  # a snowball bomb bursts: a solid thud
    'multiplier_up_1': 'multup-1', 'multiplier_up_2': 'multup-2', 'multiplier_up_3': 'multup-3',
    'scatter_land_2': 'scatter-2', 'scatter_land_3': 'scatter-3', 'scatter_land_4': 'scatter-4', 'scatter_land_5': 'scatter-5',
    'anticipation_1': 'anticipation', 'transition_2': 'transition-out',
    'win_tier_1_1': 'winlow', 'win_tier_2_1': 'winover', 'countup_loop_1': 'countup', 'countup_end_1': 'countup-end',
}
os.makedirs(OUT, exist_ok=True)
for src, name in FILES.items():
    wav = os.path.join(PACK, 'audio', src + '.wav')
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
