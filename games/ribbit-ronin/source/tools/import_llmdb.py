"""Brings Ribbit Ronin's sounds into the game: every rendered WAV becomes a .webm (Opus) and an .mp3 in assets/audio. They are made with
our own sound kit, which stays outside this repository (its licence); the kit's folder is the first argument. In it:
  env/bin/python scores/ribbit_ronin_pack/{compose,stingers}.py; llmdb pack --game ribbit_ronin; sfx_sword.py out/packs/ribbit_ronin;
  llmdb render scores/ribbit_ronin_pack/{base,bonus}.json (the free spins have a tune of their own)
Usage (from games/ribbit-ronin): python3 source/tools/import_llmdb.py <kit folder>"""
import os, subprocess, sys
K = sys.argv[1]; P = f'{K}/out/packs/ribbit_ronin/audio/'; R = f'{K}/out/renders/'; OUT = 'assets/audio'; os.makedirs(OUT, exist_ok=True)
# (its effects were replaced on 1 Jan 2027: make_sounds.py. Only the songs come from here now)
M = {R + 'base': 'music-base', R + 'bonus': 'music-bonus'}
for a, b in M.items():
    for ext, codec in (('webm', ['-c:a', 'libopus', '-b:a', '112k']), ('mp3', ['-c:a', 'libmp3lame', '-q:a', '3'])): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a + '.wav', *codec, f'{OUT}/{b}.{ext}'], check=True)
