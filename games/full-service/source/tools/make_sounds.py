"""Every sound of Full Service from its raw takes (ElevenLabs through Layer, 31 Dec 2026, Dylan's credits and his OK; AI-generated).
    python3 games/full-service/source/tools/make_sounds.py <folder of raw takes> [main song] [bonus song]     (from the repo root)
Cuts each take to its sound, sets its level (loudest 400 ms, against Captain Squawk's approved set), layers the washer, and makes
the two songs loop on whole bars. Writes webm (opus, no gap) and mp3."""
import subprocess, sys, numpy as np
R = sys.argv[1] + '/'; OUT = 'games/full-service/assets/audio/'; SR = 48000; rng = np.random.default_rng(4)
load = lambda n: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}{n}.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def loud(x, win=.4):
    n = min(int(win * SR), len(x)); p = np.concatenate([[0], np.cumsum((x ** 2).mean(1))]); return 10 * np.log10((p[n:] - p[:-n]).max() / int(win * SR) + 1e-12)
def cut(x, a=None, b=None, fade=.05, thr=.1):
    e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(480) / 480, 'same'))
    if a is None: a = max(0, np.argmax(e > e.max() * thr) / SR - .008)
    y = x[int(a * SR):int(b * SR) if b else None].copy(); k = int(.003 * SR); y[:k] *= np.linspace(0, 1, k)[:, None]
    f = min(len(y), int(fade * SR)); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; return y
def level(x, db, ceil=.86):
    """to a loudness; a stray peak above the ceiling is rounded off, never clipped"""
    y = x * 10 ** ((db - loud(x)) / 20); return np.where(np.abs(y) > ceil * .7, np.sign(y) * (ceil * .7 + ceil * .3 * np.tanh((np.abs(y) - ceil * .7) / (ceil * .3))), y)
def mix(*parts):
    """(sound, start in seconds, gain)"""
    n = max(int(t * SR) + len(x) for x, t, _ in parts); o = np.zeros((n, 2))
    for x, t, g in parts: o[int(t * SR):int(t * SR) + len(x)] += x * g
    return o
def save(name, y, rate='96k'):
    assert np.abs(y).max() < .98, name
    for ext, codec in (('webm', ['-c:a', 'libopus', '-b:a', rate]), ('mp3', ['-c:a', 'libmp3lame', '-b:a', '160k'])):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *codec, f'{OUT}{name}.{ext}'], input=y.astype(np.float32).tobytes(), check=True)
    print(f'{name:18s} {len(y) / SR:5.2f} s  {loud(y):6.1f} dB  peak {np.abs(y).max():.2f}')
def song(name, src, bpm, bars, start):
    # whole bars; what follows the last bar in the recording fades out under the first beat, so the join is one the band played
    x = load(src); n = round(bars * 240 / bpm * SR); a = max(0, round((start - .03) * SR)); f = round(.03 * SR); y = x[a:a + n].copy(); t = np.linspace(0, 1, f)[:, None]
    y[:f] = y[:f] * np.sin(t * np.pi / 2) + x[a + n:a + n + f] * np.cos(t * np.pi / 2); save(name, level(y, -15.6 if 'bonus' in name else -16.6, .92), '112k')

bell = cut(load('mult'), b=.9, fade=.35); click = cut(load('click'), b=.2, fade=.05); foam = cut(load('foam2'), b=.75, fade=.25); clunk = cut(load('wildland2'), b=.5, fade=.2)
save('sfx-reelstop', level(cut(load('land2'), b=.36, fade=.12), -21)); save('sfx-click', level(click, -23)); save('sfx-confirm', level(mix((click, 0, 1), (level(bell, -26), .03, 1)), -20))
save('sfx-bonusland', level(cut(load('ticket'), a=.34, b=1.15, fade=.4), -15.5)); save('sfx-wildland', level(clunk, -17)); save('sfx-win', level(load('win'), -18))
save('winover', level(cut(load('winover'), b=1.2, fade=.5), -16)); save('winlow', level(cut(load('win'), b=.5, fade=.3), -23))
save('sfx-bonustrigger', level(cut(load('trigger'), b=3.4, fade=.6), -13.5)); save('bonus-end', level(cut(load('bonusend'), b=3.2, fade=.9), -15))
wave = cut(load('wave1'), a=.05, b=2.4, fade=.5); save('sfx-transition', level(mix((level(wave, -17), 0, 1), (level(foam, -24), 1.2, 1)), -16.5)); save('transition-out', level(cut(load('wave2'), b=2.5, fade=.7), -18))
# the washer: the trigger, the blast as the water hits, and a steady hiss under it for as long as the reel takes
hiss = cut(load('spray1'), a=.12, b=2.0, fade=.35); blast = cut(load('spray4'), b=1.7, fade=.6); save('spray', level(mix((level(click, -26), 0, 1), (level(blast, -18), .03, 1), (level(hiss, -23), .05, 1)), -17.5))
save('foam', level(foam, -18)); save('mult', level(bell, -17)); save('gauge', level(cut(load('gauge2'), a=.2, b=1.45, fade=.4), -18))
save('tease', level(cut(load('tease2'), a=0, b=2.95, fade=.02), -17.5))
# the counter: one tick of the petrol pump, repeated evenly, each a hair different
tick = click[:int(.06 * SR)].copy(); tick[-900:] *= np.linspace(1, 0, 900)[:, None]; o = np.zeros((int(1.28 * SR), 2))
for i in range(16): a = int(i * .08 * SR); o[a:a + len(tick)] += tick[:len(o) - a] * (1 if i % 4 == 0 else .62) * rng.uniform(.88, 1.0)
save('countup', level(o, -27)); save('countup-end', level(mix((bell, 0, 1), (level(foam, -30), .02, 1)), -17))
for i, (n, b) in enumerate((('tier1', 3.4), ('tier2', 4.2), ('tier3', 4.8), ('tier4', 7.4), ('tier5', 9.2)), 1): save(f'tier-{i}', level(cut(load(n), a=0, b=b, fade=.9), -16 + .5 * i), '112k')
save('stinger-bigwin', level(cut(load('tier1'), a=0, b=3.4, fade=.9), -15.5)); # the biggest one: its fanfare and its last chord, without the pause the take has between them
m = load('max'); e = np.sqrt(np.convolve((m ** 2).mean(1), np.ones(4800) / 4800, 'same')); late = int(13 * SR) + np.argmax(e[int(13 * SR):] > e.max() * .25)
save('stinger-maxwin', level(mix((cut(m, b=6.7, fade=.5), 0, 1), (m[late - 480:int(20.6 * SR)] * np.minimum(1, np.linspace(6, 0, int(20.6 * SR) - late + 480))[:, None], 5.5, 1)), -13.6), '112k')
save('ambience', level(load('ambience'), -33), '64k')
a, b = (sys.argv[2:4] + ['a1', 'b2'])[:2] if len(sys.argv) > 3 else ('a1', 'b2')   # his choice, 31 Dec 2026: main A, bonus B
# (each take opens with the bass alone: the loop starts where the whole band is in, so it never drops out as it comes round)
CUTS = {'a1': (105, 20, .05 + 4 * 240 / 105), 'a2': (105, 24, .17), 'b1': (120, 20, .03 + 16), 'b2': (120, 24, .11 + 8)}
song('music-base', a, *CUTS[a]); song('music-bonus', b, *CUTS[b])
