"""Brings Ribbit Ronin's sounds into the game: every rendered WAV becomes a .webm (Opus) and an .mp3 in assets/audio. They are made with
our own sound kit, which stays outside this repository (its licence); the kit's folder is the first argument. In it:
  env/bin/python scores/ribbit_ronin_pack/{compose,stingers}.py; llmdb pack --game ribbit_ronin; sfx_sword.py out/packs/ribbit_ronin;
  llmdb render scores/ribbit_ronin_pack/{base,bonus}.json (the free spins have a tune of their own)
Usage (from games/ribbit-ronin): python3 source/tools/import_llmdb.py <kit folder>"""
import os, subprocess, sys
K = sys.argv[1]; P = f'{K}/out/packs/ribbit_ronin/audio/'; R = f'{K}/out/renders/'; OUT = 'assets/audio'; os.makedirs(OUT, exist_ok=True)
M = {P + a: b for a, b in {'reel_stop_3': 'sfx-reelstop', 'win_highlight_1': 'sfx-win', 'scatter_land_1': 'sfx-bonusland', 'wild_land_1': 'sfx-wildland', 'bonus_trigger_1': 'sfx-bonustrigger', 'transition_1': 'sfx-transition', 'button_1': 'sfx-click', 'toggle_1': 'sfx-confirm',
    'stinger_bigwin': 'stinger-bigwin', 'stinger_maxwin': 'stinger-maxwin', 'anticipation_1': 'tease', 'transition_2': 'transition-out', 'stinger_bonus_outro': 'bonus-end', 'win_tier_1_1': 'winlow', 'win_tier_2_1': 'winover', 'countup_loop_1': 'countup', 'countup_end_1': 'countup-end',
    'win_tier_3_1': 'tier-1', 'win_tier_4_1': 'tier-2', 'win_tier_5_1': 'tier-3', 'slash_1': 'slash', 'draw_1': 'draw', 'turn_1': 'turn'}.items()}
M |= {R + 'base': 'music-base', R + 'bonus': 'music-bonus'}
for a, b in M.items():
    for ext, codec in (('webm', ['-c:a', 'libopus', '-b:a', '112k']), ('mp3', ['-c:a', 'libmp3lame', '-q:a', '3'])): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a + '.wav', *codec, f'{OUT}/{b}.{ext}'], check=True)
