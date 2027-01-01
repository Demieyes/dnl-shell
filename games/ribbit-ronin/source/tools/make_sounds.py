"""Ribbit Ronin's sound effects from their raw takes (ElevenLabs Sound Effects v3 through Layer, 1 Jan 2027, Dylan's credits and his OK; AI-generated).
    python3 games/ribbit-ronin/source/tools/make_sounds.py <folder of raw takes>      (from the repo root)
Cuts each take to its sound, sets its level and builds the few that are made of parts. Writes webm (opus, no gap) and mp3. The two songs are not
touched here (import_llmdb.py)."""
import subprocess, sys, numpy as np
R = sys.argv[1] + '/'; OUT = 'games/ribbit-ronin/assets/audio/'; SR = 48000; rng = np.random.default_rng(4)
load = lambda n: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}{n}.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def loud(x, win=.4):
    n = min(int(win * SR), len(x)); p = np.concatenate([[0], np.cumsum((x ** 2).mean(1))]); return 10 * np.log10((p[n:] - p[:-n]).max() / int(win * SR) + 1e-12)
def cut(x, a=None, b=None, fade=.05, thr=.1):
    """from a (or from where it starts to be heard) to b seconds, with a short fade"""
    e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(480) / 480, 'same'))
    if a is None: a = max(0, np.argmax(e > e.max() * thr) / SR - .008)
    y = x[int(a * SR):int(b * SR) if b else None].copy(); k = int(.003 * SR); y[:k] *= np.linspace(0, 1, k)[:, None]
    f = min(len(y), int(fade * SR)); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; return y
def level(x, db, ceil=.86):
    y = x * 10 ** ((db - loud(x)) / 20); return np.where(np.abs(y) > ceil * .7, np.sign(y) * (ceil * .7 + ceil * .3 * np.tanh((np.abs(y) - ceil * .7) / (ceil * .3))), y)
def pitch(x, r): n = int(len(x) / r); t = np.arange(n) * r; return np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
def mix(*parts):
    n = max(int(t * SR) + len(x) for x, t, _ in parts); o = np.zeros((n, 2))
    for x, t, g in parts: o[int(t * SR):int(t * SR) + len(x)] += x * g
    return o
def save(name, y, rate='96k'):
    assert np.abs(y).max() < .98, (name, np.abs(y).max())
    for ext, codec in (('webm', ['-c:a', 'libopus', '-b:a', rate]), ('mp3', ['-c:a', 'libmp3lame', '-b:a', '160k'])):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *codec, f'{OUT}{name}.{ext}'], input=y.astype(np.float32).tobytes(), check=True)
    print(f'{name:18s} {len(y) / SR:5.2f} s  {loud(y):6.1f} dB  peak {np.abs(y).max():.2f}')
# the sword: four different strikes, so no two cuts in a row sound the same (game.audio.fx.slash is a list)
save('slash', level(cut(load('slash4'), b=.74, fade=.12), -13.5)); save('slash-2', level(cut(load('slash1'), a=.39, b=1.0, fade=.3), -14.5))
save('slash-3', level(cut(load('slash3'), b=.75, fade=.35), -15)); save('slash-4', level(cut(load('slash1'), a=.035, b=.34, fade=.1), -14.5)); save('draw', level(cut(load('draw'), b=.6, fade=.35), -21))
# the golden cut: the heaviest strike, lower, with the big win's ring opening behind it; then a knock and a bright chime for each multiplier
save('slash-gold', level(mix((level(pitch(cut(load('slash4'), b=.74, fade=.3), .8), -13), 0, 1), (level(cut(load('wild'), a=0, b=1.3, fade=.8), -18), .1, 1)), -13))
save('multi', level(mix((level(cut(load('win'), a=0, b=.75, fade=.5), -18), 0, 1), (level(cut(load('confirm'), a=.035, b=.2, fade=.1), -18), 0, 1)), -16))
# the cut symbols come back: the tiles' own clacks, run together from his side
t = load('turn2'); clack = [cut(t, a, a + .11, fade=.05) for a in (.77, .67, .53, .355, .28, .185)]; save('turn', level(mix(*[(c / np.abs(c).max(), i * .042, .5 + .1 * i) for i, c in enumerate(clack)]), -20))
knock = cut(load('confirm'), a=.035, b=.2, fade=.1); save('sfx-click', level(cut(knock, a=0, b=.09, fade=.06), -25)); save('sfx-confirm', level(mix((knock, 0, .8), (pitch(knock, 1.26), .075, 1)), -20))
save('sfx-reelstop', level(cut(load('reel'), a=0, b=.3, fade=.15), -21))
save('sfx-bonusland', level(cut(load('bonusland'), a=0, b=1.3, fade=.5), -15.5)); save('sfx-wildland', level(cut(load('wild'), a=0, b=.9, fade=.4), -16))
save('tease', level(cut(load('tease'), a=0, b=2.72, fade=.03), -17)); save('sfx-bonustrigger', level(mix((level(cut(load('trigger2'), a=0, b=2.2, fade=.7), -15), 0, 1), (level(cut(load('trigger'), a=0, b=2.6, fade=1.0), -13), 1.39, 1)), -13.5))
# the doors (shell/DoorCut.svelte, 2200 ms): they meet 0.59 s in, and the blade crosses them at 1.49 s
d = level(cut(load('doors'), a=0, b=1.1, fade=.4), -15); c = load('doorcut'); save('sfx-transition', level(mix((d, .46, 1), (level(cut(c, a=.05, b=1.8, fade=.7), -14), 1.37, 1)), -14.5)); save('transition-out', level(mix((pitch(d, .92), .44, 1), (level(pitch(cut(c, a=.05, b=1.8, fade=.7), .94), -14), 1.36, 1)), -15.5))
save('bonus-end', level(cut(load('bonusend2'), a=0, b=3.9, fade=1.0), -14.5))
save('sfx-win', level(cut(load('win'), a=0, b=1.2, fade=.5), -18)); save('winlow', level(cut(load('winlow'), b=.6, fade=.3), -23)); save('winover', level(cut(load('winover'), a=0, b=1.4, fade=.6), -16))
# the counter: his knock, small and even, sixteen to a round, each a hair different; it ends on a pouring of coins
tick = pitch(knock, 1.5)[:int(.055 * SR)].copy(); tick[-900:] *= np.linspace(1, 0, 900)[:, None]; o = np.zeros((int(1.28 * SR), 2))
for i in range(16): a = int(i * .08 * SR); o[a:a + len(tick)] += tick[:len(o) - a] * (1 if i % 4 == 0 else .62) * rng.uniform(.88, 1.0)
save('countup', level(o, -28)); save('countup-end', level(cut(load('countend'), a=.55, b=1.15, fade=.25), -19))
for name, src, a, b, db in (('tier-1', 'tier1', 0, 2.9, -15.5), ('tier-2', 'mega2', 0, 4.6, -15), ('tier-3', 'tier3', 0, 4.4, -14.5), ('stinger-bigwin', 'tier4', 0, 6.2, -14)): save(name, level(cut(load(src), a=a, b=b, fade=1.2), db), '112k')
m = load('insane'); save('tier-5', level(cut(m, a=None, b=min(11.9, len(m) / SR - .05), fade=1.6), -13.8), '112k'); save('stinger-maxwin', level(cut(load('max'), a=.75, b=14.2, fade=2.0), -13.4), '112k')
