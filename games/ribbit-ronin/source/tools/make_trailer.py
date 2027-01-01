"""Ribbit Ronin's trailer, vertical clip and moving thumbnail, cut from films of the game itself (tools/film-game.mjs with SOUND) and its end cards.
    python3 games/ribbit-ronin/source/tools/make_trailer.py <folder: title five duel tall tallt, each .mp4 and .json>      (repo root)
Every change of picture is his cut: a white line crosses and the next one opens from it."""
import sys, subprocess, importlib.util, cv2, numpy as np
D, M, FPS, SR = sys.argv[1] + '/', 'release/ribbit-ronin/media/RibbitRonin-', 24, 48000
sp = importlib.util.spec_from_file_location('fs', 'tools/film-sound.py'); fs = importlib.util.module_from_spec(sp); sp.loader.exec_module(fs); take = lambda n: fs.load('ribbit-ronin', n)
def film(n, a, b):
    v = cv2.VideoCapture(f'{D}{n}.mp4'); i = 0
    while True:
        ok, f = v.read()
        if not ok or i >= round(b * FPS): break
        if i >= round(a * FPS): yield f
        i += 1
def sound(n, a, b): return fs.track('ribbit-ronin', f'{D}{n}.json')[round(a * SR):round(b * SR)]
def still(n, s):
    f = cv2.imread(f'{M}{n}.jpg')
    for _ in range(round(s * FPS)): yield f
def opening(old, new, k):
    """the new picture opens from the cut, k 0 to 1"""
    h, w = new.shape[:2]; a, b = np.array((w * 1.02, h * .2)), np.array((-w * .02, h * .8)); d = b - a; L = np.hypot(*d); nx, ny = -d[1] / L, d[0] / L; out = old.copy(); line = min(1, k / .3); go = max(0, (k - .25) / .75) ** 1.6
    if go > 0:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32); far = np.abs((x - a[0]) * nx + (y - a[1]) * ny); m = far < go * np.hypot(w, h) * .62; out[m] = new[m]
    t = np.linspace(0, line, 50); wide = h * .017 * (1 - max(0, (k - .35) / .65))
    for r, col in ((wide + h * .004, (42, 32, 20)), (wide, (255, 255, 255))):
        if wide > .8: e = np.sin(np.pi * t / max(line, .01)) * r; mid = a[None] + d[None] * t[:, None]; p = np.array((nx, ny)); cv2.fillPoly(out, [np.round(np.concatenate([mid + p * e[:, None], (mid - p * e[:, None])[::-1]])).astype(np.int32)], col, cv2.LINE_AA)
    return out
def make(parts, out, size, mute=False, slash=('slash-2', 'slash-3', 'slash-4', 'slash')):
    """parts: (pictures, sound or None, seconds, 'cut' | 'hard')"""
    W = 9; tmp = D + 'silent.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{size[0]}x{size[1]}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    last, n, mix = None, 0, np.zeros((SR * 90, 2)); c = 0
    for pics, snd, kind in parts:
        at = n
        for i, f in enumerate(pics):
            if f.shape[1::-1] != size: f = cv2.resize(f, size, interpolation=cv2.INTER_AREA)
            g = opening(last, f, (i + 1) / W) if last is not None and kind == 'cut' and i < W else f
            p.stdin.write(g.tobytes()); n += 1; keep = f
        last = keep; s0, long = round(at / FPS * SR), round((n - at) / FPS * SR)
        if snd is not None:
            s = np.zeros((long + 6000, 2)); q = snd[:long]; s[:len(q)] += q; e = np.ones(len(s)); k = 3000; e[:k] = np.linspace(0, 1, k); e[long - k:long] = np.linspace(1, 0, k); e[long:] = 0; mix[s0:s0 + len(s)] += s * e[:, None]
        if kind == 'cut' and at: x = take(slash[c % 4]) * .9; c += 1; mix[s0:s0 + len(x)] += x
    p.stdin.close(); p.wait(); mix = mix[:round(n / FPS * SR)]; k = round(.9 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
    if mute: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c', 'copy', '-movflags', '+faststart', out], check=True)
    else: fs.save(mix, D + 'mix.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', D + 'mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
    print(out, round(n / FPS, 1), 's')
def outro(s):
    """the song goes on under the end card, with his big win's ring"""
    m = take('music-base'); x = m[SR * 8:SR * 8 + round(s * SR)] * .5; r = take('tier-1') * .7; x[:min(len(x), len(r))] += r[:len(x)]; return x
t = lambda n, a, b, k: (film(n, a, b), sound(n, a, b), k)
def title(n, a, b): x = take('music-base')[:round((b - a) * SR)] * .5; return (film(n, a, b), x, 'cut')
what = sys.argv[2:] or ('trailer', 'vertical', 'thumb')
if 'trailer' in what: make([title('title', 0, 2.5), t('five', .1, 14, 'cut'), t('duel', .9, 4.55, 'cut'), t('duel', 6.75, 9.1, 'hard'), t('duel', 10.3, 17, 'cut'), (still('End-card', 3.2), outro(3.2), 'cut')], M + 'Trailer.mp4', (1920, 1080))
if 'vertical' in what: make([title('tallt', 0, 2.1), t('tall', .1, 14, 'cut'), (still('End-card-tall', 2.8), outro(2.8), 'cut')], M + 'Vertical.mp4', (1080, 1920))
if 'thumb' in what: make([t('five', 1.0, 6.6, 'cut')], M + 'Animated-thumbnail.mp4', (1920, 1080), mute=True)
