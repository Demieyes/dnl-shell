"""ElevenLabs takes (source/audio/elevenlabs, through Layer, 27 Dec 2026) -> the game's sounds. Dylan heard both takes of each and left the
choice to Claude (27 Dec 2026): by measurement. Run from the repo root:  python3 games/hot-mess/source/tools/make_sounds.py
Every sound is cut to its first moment, timed to what is seen, and set to its own loudness (dB over its loudest 0.4 s; his voice is about -12,
the songs about -21 as played)."""
import subprocess, numpy as np
G = 'games/hot-mess/'; SR = 44100; OUT = G + 'assets/audio/'
load = lambda n: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{G}source/audio/elevenlabs/{n}.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
s = lambda t: int(t * SR); hush = lambda t: np.zeros((s(t), 2))
def loud(x, win=.4): n = min(len(x), s(win)); p = np.concatenate([[0], np.cumsum((x ** 2).mean(1))]); return 10 * np.log10((p[n:] - p[:-n]).max() / s(win) + 1e-12)
def cut(n):
    x = load(n); e = np.abs(x).max(1); m = e.max(); a = max(0, int(np.argmax(e > m * .05)) - s(.004)); b = len(e) - int(np.argmax(e[::-1] > m * .012)); x = x[a:b + s(.03)].copy(); r = min(len(x), s(.03)); x[-r:] *= np.linspace(1, 0, r)[:, None]; return x
def limit(x, top=.8):
    a = np.abs(x).max(1); w = s(.004); k = np.lib.stride_tricks.sliding_window_view(np.pad(a, w, mode='edge'), 2 * w + 1).max(1); g = np.minimum(1, top / np.maximum(k, 1e-9)); return x * np.convolve(np.pad(g, w, mode='edge'), np.ones(2 * w + 1) / (2 * w + 1), 'valid')[:, None]
def save(x, name, want, top=.8):
    for _ in range(3): x = limit(x * 10 ** ((want - loud(x)) / 20), top)
    for ext, c in (('mp3', ['libmp3lame', '-b:a', '160k']),) + ((('webm', ['libopus', '-b:a', '112k']),) if not name.startswith(('sfx', 'stinger')) else ()):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', *c, f'{OUT}{name}.{ext}'], input=x.astype(np.float32).tobytes(), check=True)
    print(f'{name:18} {len(x) / SR:5.2f} s  loud {loud(x):6.1f} (wanted {want})  peak {20 * np.log10(np.abs(x).max()):5.1f}')
def long_roll(total=5.6):
    """the drum roll, made as long as the longest tease (5 columns): its quiet part goes round, swelling, then the take's own build-up"""
    x = cut('tease-b'); q = x[:s(1.25)]; f = s(.12); k = np.linspace(0, 1, f)[:, None]; y = x.copy()
    while len(y) < s(total): j = q.copy(); y = np.concatenate([j[:-f], j[-f:] * np.sqrt(1 - k) + y[:f] * np.sqrt(k), y[f:]])
    y = y[-s(total):]; n = len(y) - len(x); g = np.ones(len(y)); g[:n] = np.linspace(.45, 1, n); y = y * g[:, None]; y[:f] *= k; return y
save(cut('land-b'), 'land', -28); save(cut('land-b'), 'sfx-reelstop', -20)      # each column; and the board's one big landing in the opening
save(cut('win-b'), 'sfx-win', -28); save(cut('win-a'), 'pop', -19)                # the winners light up; the winners burst
save(cut('bonusland-a'), 'sfx-bonusland', -17); save(long_roll(), 'tease', -17)
save(cut('bombland-a'), 'bombland', -20)
save(np.concatenate([hush(.33), cut('boom-a')]), 'boom', -13)                     # the painted bomb goes off a third of a second into its clip
save(cut('multup-a'), 'multup', -17.5)
save(cut('flood-a'), 'flood', -14.5)
save(cut('bonusstart-a'), 'sfx-bonustrigger', -16)                                # he shouts over this one
save(np.concatenate([hush(.28), cut('scene-a')]), 'sfx-transition', -17)          # loudest as the wipe closes
save(cut('bigwin-a'), 'stinger-bigwin', -13.5); save(cut('maxwin-a'), 'stinger-maxwin', -13)
for n in ('sfx-click', 'sfx-confirm'): save(cut('click-b'), n, -28, .3)
