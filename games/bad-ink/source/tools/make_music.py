"""The two songs (written and recorded with the studio's own sound toolkit, Dec 29 2026; the scores are kept outside the repo):
a garage-rock strut for the main game, a faster rock song of its own for the Cover-Up free spins. Dylan chose both by ear.
    python3 games/bad-ink/source/tools/make_music.py <main.wav> <bonus.wav>      (from the repo root)
The recordings are exactly one loop long and seamless, so nothing is cut: each is set as loud as the other games' songs and
written as webm (opus, at the recording's own 48 kHz, so the join stays sample-exact) and mp3."""
import subprocess, sys, numpy as np
G = 'games/bad-ink/'; OUT = G + 'assets/audio'; SR = 48000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def loudest(x, win=3.0): n = int(win * SR); p = np.concatenate([[0], np.cumsum((x ** 2).mean(1))]); return 10 * np.log10((p[n:] - p[:-n]).max() / n)
for name, src in (('music-base', sys.argv[1]), ('music-bonus', sys.argv[2])):
    y = load(src); gain = loudest(load(f'games/hot-mess/assets/audio/{name}.mp3')) - loudest(y); y *= 10 ** (gain / 20)
    peak = float(np.abs(y).max()); assert peak < 0.98, f'{name}: {peak:.2f} would clip'
    for ext, codec in (('webm', ['-c:a', 'libopus', '-b:a', '112k']), ('mp3', ['-c:a', 'libmp3lame', '-b:a', '160k'])):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *codec, f'{OUT}/{name}.{ext}'], input=y.astype(np.float32).tobytes(), check=True)
    print(f'{name}: {len(y) / SR:.2f} s, {gain:+.1f} dB to match the studio level, peak {peak:.2f}')
