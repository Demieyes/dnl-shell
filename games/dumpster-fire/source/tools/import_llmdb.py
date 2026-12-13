"""Brings the LLMdB sound pack for Dumpster Fire into the game: each rendered WAV becomes a .webm (Opus) and an .mp3
under assets/audio/, under the names game.js uses. LLMdB itself stays outside this repository (its licence: our own
games only, never shared); only the sound it rendered, the profile we wrote for it and its rights note live here.

The pack is made in an LLMdB folder with:
  python tools/llmdb.py pack --game dumpster_fire --only <cues> --sheets   (profile: source/llmdb/profile.json)
Usage: python3 source/tools/import_llmdb.py <llmdb folder>/out/packs/dumpster_fire   (from games/dumpster-fire)"""
import os
import shutil
import subprocess
import sys

PACK = sys.argv[1]
OUT = 'assets/audio'
MAP = {  # pack file -> game file (without extension)
    'symbol_land_1': 'land-1', 'symbol_land_2': 'land-2', 'symbol_land_3': 'land-3',
    'scatter_land_1': 'scatter-1', 'scatter_land_2': 'scatter-2', 'scatter_land_3': 'scatter-3',
    'scatter_land_4': 'scatter-4', 'scatter_land_5': 'scatter-5',
    'anticipation_1': 'anticipation', 'bonus_trigger_1': 'sfx-bonustrigger',
    'transition_1': 'sfx-transition', 'transition_2': 'transition-out',
    'win_tier_1_1': 'winlow', 'win_tier_2_1': 'winover',
    'win_tier_3_1': 'stinger-bigwin', 'win_tier_5_1': 'stinger-maxwin',
    'countup_loop_1': 'countup', 'countup_end_1': 'countup-end',
    'button_1': 'sfx-click', 'toggle_1': 'sfx-confirm',
}
for src, name in MAP.items():
    wav = os.path.join(PACK, 'audio', src + '.wav')
    loop = name == 'countup'
    # Opus in WebM (gapless, so the count-up loops cleanly) and an MP3 for anything without Opus
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libopus', '-b:a', '128k', os.path.join(OUT, name + '.webm')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libmp3lame', '-q:a', '2', os.path.join(OUT, name + '.mp3')], check=True)
    print(src, '->', name, '(loop)' if loop else '')
os.makedirs('source/llmdb', exist_ok=True)
shutil.copy(os.path.join(PACK, 'RIGHTS.txt'), 'source/llmdb/RIGHTS.txt')
