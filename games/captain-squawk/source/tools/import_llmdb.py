"""Brings the LLMdB sound pack for Captain Squawk into the game: each rendered WAV becomes a .webm (Opus) and an .mp3
under assets/audio/, under the names the shell and game.js use. LLMdB itself stays outside this repository (its
licence: our own games only, never shared); only the sound it rendered, the profile and scores we wrote for it and its
rights note live here (source/llmdb/).

The pack is made in an LLMdB folder (scores/captain_squawk_pack: compose.py, stingers.py, idle.py, profile.json) with:
  python tools/llmdb.py pack --game captain_squawk --sheets
Usage (from games/captain-squawk): python3 source/tools/import_llmdb.py <llmdb folder>/out/packs/captain_squawk [--music]
Without --music only the effects and stingers are copied (the music takes longest to render)."""
import os, shutil, subprocess, sys

PACK = sys.argv[1]
OUT = 'assets/audio'
SFX = {  # pack file -> game file (without extension)
    # the shell's own slots
    'reel_stop_3': 'sfx-reelstop', 'win_highlight_1': 'sfx-win', 'scatter_land_1': 'sfx-bonusland',
    'wild_land_1': 'sfx-wildland', 'bonus_trigger_1': 'sfx-bonustrigger', 'transition_1': 'sfx-transition',
    'button_1': 'sfx-click', 'toggle_1': 'sfx-confirm',
    'stinger_bigwin': 'stinger-bigwin', 'stinger_maxwin': 'stinger-maxwin',
    # the game's own effects (game.audio.fx)
    'scatter_land_2': 'scatter-2', 'scatter_land_3': 'scatter-3', 'scatter_land_4': 'scatter-4', 'scatter_land_5': 'scatter-5',
    'anticipation_1': 'anticipation', 'transition_2': 'transition-out',
    'win_tier_1_1': 'winlow', 'win_tier_2_1': 'winover', 'countup_loop_1': 'countup', 'countup_end_1': 'countup-end',
    'stinger_bonus_intro': 'stinger-bonus-in', 'stinger_bonus_outro': 'stinger-bonus-out',
}
MUSIC = {'music_base_base': 'music-base', 'music_base_bonus': 'music-bonus', 'music_idle': 'music-idle'}

todo = dict(SFX, **(MUSIC if '--music' in sys.argv else {}))
for src, name in todo.items():
    wav = os.path.join(PACK, 'audio', src + '.wav')
    # Opus in WebM (gapless, so loops close cleanly) and an MP3 for anything without Opus
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libopus', '-b:a', '112k', os.path.join(OUT, name + '.webm')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libmp3lame', '-q:a', '3', os.path.join(OUT, name + '.mp3')], check=True)
    print(src, '->', name)
os.makedirs('source/llmdb', exist_ok=True)
for f in ('RIGHTS.txt', 'README.md'):
    if os.path.exists(os.path.join(PACK, f)):
        shutil.copy(os.path.join(PACK, f), 'source/llmdb/' + f)
