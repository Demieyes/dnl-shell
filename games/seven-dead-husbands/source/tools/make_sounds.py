"""Seven Dead Husbands' sounds: the songs and the band's calls from our own sound kit (source/music/*.py, rendered there), the cloth and the pour built
here, and the small knocks shared with our other games (Vampire Husband, Wicker Husband, Full Service, Ribbit Ronin).
    python3 games/seven-dead-husbands/source/tools/make_sounds.py <sound kit's render folder>      (from the repo root)"""
import subprocess, sys, numpy as np
K = sys.argv[1] + '/'; OUT = 'games/seven-dead-husbands/assets/audio/'; SR = 48000; rng = np.random.default_rng(7)
load = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
own = lambda g, n: load(f'games/{g}/assets/audio/{n}.mp3')
def loud(x, win=.4): n = min(int(win * SR), len(x)); p = np.concatenate([[0], np.cumsum((x ** 2).mean(1))]); return 10 * np.log10((p[n:] - p[:-n]).max() / int(win * SR) + 1e-12)
def level(x, db, ceil=.86): y = x * 10 ** ((db - loud(x)) / 20); return np.where(np.abs(y) > ceil * .7, np.sign(y) * (ceil * .7 + ceil * .3 * np.tanh((np.abs(y) - ceil * .7) / (ceil * .3))), y)
def cut(x, a=0, b=None, fade=.1): y = x[int(a * SR):int(b * SR) if b else None].copy(); k = 144; y[:k] *= np.linspace(0, 1, k)[:, None]; f = min(len(y), int(fade * SR)); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; return y
def mix(*parts):
    n = max(int(t * SR) + len(x) for x, t, _ in parts); o = np.zeros((n, 2))
    for x, t, g in parts: o[int(t * SR):int(t * SR) + len(x)] += x * g
    return o
def noise(dur, lo, hi, slope=0.0):
    n = int(dur * SR); f = np.fft.rfftfreq(n, 1 / SR); g = np.where((f > 20), (f / 1000 + .01) ** -(.5 + slope), 0) / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.stack([np.fft.irfft(np.fft.rfft(rng.normal(size=n)) * g, n) for _ in (0, 1)], 1)
def cloth(dur, shape):
    """heavy cloth on the move: a soft body of low rush under a lighter rustle that comes in folds"""
    t = np.arange(int(dur * SR)) / SR; env = np.interp(t / dur, *shape); folds = np.convolve(rng.random(len(t) // 2400 + 2), [.25, .5, .25], 'same'); flut = np.interp(t, np.arange(len(folds)) * .05, folds)
    return noise(dur, 180, 900)[:len(t)] * env[:, None] * .9 + noise(dur, 1200, 5200)[:len(t)] * (env * (.35 + .9 * flut))[:, None] * .8
def save(name, y, rate='96k'):
    assert np.abs(y).max() < .98, (name, np.abs(y).max())
    for ext, c in (('webm', ['-c:a', 'libopus', '-b:a', rate]), ('mp3', ['-c:a', 'libmp3lame', '-b:a', '160k'])): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *c, f'{OUT}{name}.{ext}'], input=y.astype(np.float32).tobytes(), check=True)
    print(f'{name:18s} {len(y) / SR:5.2f} s  {loud(y):6.1f} dB  peak {np.abs(y).max():.2f}')
# ---- Dylan's Engine Playbook, sound direction for a widow: a brushed drum loop, a glass tick for each reel, a watch click on a multiplier, an envelope
# tear when a portrait appears, and a short brass reply when it lands ----
def brushes(n, bpm, v=1.0):
    """wire brushes on a snare, n samples that join end to end: one hand stirs round the drum, the other taps two and four with a swung pick-up"""
    b = 60 / bpm * SR; o = np.zeros((n, 2)); t = np.arange(n); stir = noise(n / SR + .1, 900, 6000)[:n]; ph = (t / b) % 2; o += stir / np.abs(stir).max() * (.12 + .2 * np.exp(-((ph - .35) / .28) ** 2) + .15 * np.exp(-((ph - 1.4) / .3) ** 2))[:, None] * .55
    for k in range(int(round(n / b))):
        for at, g in ((0, .16 if k % 2 == 0 else .62), (2 / 3, .2 if k % 2 else 0)):
            if not g: continue
            m = int(.16 * SR); tap = noise(.17, 500, 8000)[:m]; tap /= np.abs(tap).max(); e = np.exp(-np.arange(m) / SR / (.03 if at else .045)) * np.clip(np.arange(m) / SR / .003, 0, 1); a = int((k + at) * b + rng.normal(0, .004) * SR); o[(a + np.arange(m)) % n] += tap * e[:, None] * g * rng.uniform(.85, 1.1)
    return o * v
veil = load(K + 'base_veil.wav'); br = brushes(len(veil), 104); third = len(veil) // 3; rise = np.interp(np.arange(len(veil)), [0, third * .95, third * 1.05, len(veil) * .98, len(veil)], [.75, .75, 1, 1.05, .75]); br = br * rise[:, None]
save('music-base', level(veil + br * 10 ** ((loud(veil, 3) - 15 - loud(br, 3)) / 20), loud(veil)), '112k')
def glass(f, dur=.16):
    t = np.arange(int(dur * SR)) / SR; y = sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t / d) for r, a, d, p in ((1, 1, .022, 0), (2.32, .6, .014, 1), (4.25, .35, .008, 2), (6.1, .18, .005, .5))); k = np.exp(-t / .0012) * rng.normal(size=len(t)) * .5; y = (y + k) * np.clip(t / .0006, 0, 1); return np.stack([y, y], 1)
body = cut(own('vampire-husband', 'sfx-reelstop'), 0, .2, .12)
for i, f in enumerate((1850, 1990, 1760)): save('reel-' + str(i + 1), level(mix((level(body, -26), 0, 1), (level(glass(f), -29), .004, 1)), -24))
def click(f=3200, g=1.0):
    t = np.arange(int(.05 * SR)) / SR; y = (np.sin(2 * np.pi * f * t) * np.exp(-t / .004) + .7 * np.sin(2 * np.pi * f * 1.83 * t) * np.exp(-t / .002) + .5 * np.sin(2 * np.pi * 640 * t) * np.exp(-t / .007)) * np.clip(t / .0003, 0, 1); return np.stack([y, y], 1) * g
save('watch', level(mix((click(3000), 0, 1), (click(3900, .7), .055, 1), (level(glass(1240, .2), -30), .055, 1)), -24))
tick = np.zeros((int(1.2 * SR), 2))
for i in range(12): c = click(3300 if i % 2 == 0 else 2700, 1 if i % 2 == 0 else .75) * rng.uniform(.9, 1); a = int(i * .1 * SR); tick[a:a + len(c)] += c
def tear(dur=.42):
    """thick paper torn: fibres snapping faster and faster, each a tiny crack of its own brightness, over a dry rasp"""
    n = int(dur * SR); o = np.zeros(n + 2000); at = 0.0
    while at < dur: rate = 260 + 900 * (at / dur); m = int(rng.uniform(.0006, .0028) * SR); i = int(at * SR); o[i:i + m] += rng.normal(size=m) * np.linspace(1, 0, m) * rng.uniform(.25, 1); at += rng.exponential(1 / rate)
    y = np.stack([o[:n], np.roll(o[:n], 11)], 1); y = np.fft.irfft(np.fft.rfft(y, axis=0) * (1 / (1 + (1100 / np.maximum(np.fft.rfftfreq(n, 1 / SR), 1)) ** 4) / (1 + (np.fft.rfftfreq(n, 1 / SR) / 8500) ** 4))[:, None], n, axis=0); t = np.arange(n) / n; return y / np.abs(y).max() * np.interp(t, [0, .06, .75, .92, 1], [0, .55, 1, .8, 0])[:, None]
save('music-bonus', load(K + 'bonus.wav'), '112k')
# the band, louder as the win grows
for name, src, db in (('winlow', 'winlow', -22), ('sfx-win', 'win', -18), ('winover', 'winover', -16.5), ('tier-1', 'tier1', -15.5), ('tier-2', 'tier2', -15), ('tier-3', 'tier3', -14.6), ('stinger-bigwin', 'tier4', -14.2), ('tier-5', 'tier5', -13.9), ('stinger-maxwin', 'max', -13.6), ('family', 'family', -14.5), ('bonus-end', 'bonusend', -15)): save(name, level(load(f'{K}st_{src}.wav'), db), '112k')
# the coffins: their own heavy knock under the band's call
thud = own('vampire-husband', 'sfx-bonusland'); save('sfx-bonusland', level(cut(thud, 0, 1.3, .5), -16)); save('sfx-bonustrigger', level(mix((level(thud, -17), 0, 1), (level(load(K + 'st_trigger.wav'), -14), .06, 1)), -13.8), '112k')
# the curtains (shell/CurtainCut.svelte, 2100 ms): they meet at 0.76 s and part from 1.26 s
close = cloth(.86, ([0, .12, .7, .88, 1], [.1, .55, 1, .6, 0])); part = cloth(.95, ([0, .1, .55, 1], [0, .7, 1, 0])); meet = cut(own('vampire-husband', 'sfx-reelstop'), 0, .4, .25)
save('sfx-transition', level(mix((close, 0, 1), (level(meet, -24), .74, .8), (part, 1.24, .9)), -17.5))
# her toast: the drink leaves the glass at 0.83 s, lands, and hisses where it eats
splash = own('wicker-husband', 'move-splash'); e = np.convolve((splash ** 2).mean(1), np.ones(960) / 960, 'same'); p = int(np.argmax(e)) / SR; print('splash loudest at', round(p, 2), 'of', round(len(splash) / SR, 2)); t = np.arange(int(1.1 * SR)) / SR
hiss = noise(1.1, 2500, 7500)[:len(t)] * (np.exp(-t * 3.2) * np.clip(t / .08, 0, 1) * (.7 + .5 * rng.random(len(t))))[:, None]
save('toast', level(mix((level(cut(splash, max(0, p - .12), p + .55, .3), -18), .84, 1), (level(hiss, -25), 1.05, 1), (level(load(K + 'st_reply.wav'), -18), 1.25, 1)), -17))
save('sfx-wildland', level(mix((level(tear(), -20), 0, 1), (level(cut(own('vampire-husband', 'sfx-reelstop'), 0, .35, .2), -21), .36, 1)), -19)); save('sfx-reelstop', level(own('vampire-husband', 'sfx-reelstop'), -22)); save('sfx-click', level(own('vampire-husband', 'sfx-click'), -25)); save('sfx-confirm', level(own('vampire-husband', 'sfx-confirm'), -21))
save('countup', level(tick, -30)); save('countup-end', level(own('ribbit-ronin', 'countup-end'), -20))
