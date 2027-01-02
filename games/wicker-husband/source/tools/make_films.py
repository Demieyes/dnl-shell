"""Wicker Husband: his films for the one-canvas player (shell/CharacterFilm.svelte), from his own takes (source/character/*-green.mp4, 24 a second).
1 Jan 2027, rule 28. Before, the fast parts threw pictures away and the cuts inside a clip were see-through fades (choppy, after-images). Now a clip is one
unbroken run through its take at 48 pictures a second: the real pictures, and between them ones made on this computer with RIFE 4.6 (free). Every take
starts and ends in his standing pose, so nothing is faded. All of them lie on one canvas, at one size, wherever he stood in the take.
    RIFE=<folder> python3 games/wicker-husband/source/tools/make_films.py [names]      (from the repo root)"""
import os, sys, subprocess, tempfile, types
import cv2, numpy as np
from PIL import Image
ROOT = os.getcwd(); G = 'games/wicker-husband/'; SRC = G + 'source/character/'; MID = os.environ.get('MIDS', '/home/claude/wicker-mids/'); OUT = G + 'assets/character/'; FILM = OUT + 'film/'
sys.path.insert(0, os.environ.get('RIFE', '/home/claude/rife'))
# the key and the breathing rest of key_moves.py, without running it
src = open(G + 'source/tools/key_moves.py').read(); km = types.ModuleType('km'); exec(src[:src.index("only = sys.argv")].replace("os.makedirs(OUT, exist_ok=True)", ''), km.__dict__); exec(src[src.index("YY, XX = np"):src.index("# BEATS:")], km.__dict__)
W, H = 832, 1480; BIG = (936, 1664); K = W / BIG[0]   # a canvas with room over his head and beside him for the big moves
# clip: take, [(from picture, to picture, speed)], pictures a second
PLAN = {
    'M1': ('M1', [(0, 50, 2), (50, 86, 1), (86, 114, 1.3)], 48), 'M2': ('M2', [(4, 34, 1.25), (34, 58, 1), (58, 104, 1.4)], 48),
    'M3': ('M3', [(0, 36, 1.25), (36, 53, 1), (53, 113, 1.4)], 48), 'M4': ('M4', [(2, 30, 1.5), (30, 62, 2), (62, 86, 1), (86, 114, 1.25)], 48),
    'M5': ('M5', [(0, 36, 1.5), (36, 77, 1), (77, 114, 1.25)], 48),
    'win': ('bigwin', [(114, 84, 1.5), (84, 78, .6), (78, 84, .6), (84, 114, 1.25)], 48), 'bigwin': ('bigwin', [(0, 114, 1.1)], 48), 'bonus': ('bonus', [(0, 112, 1.15)], 48),
    'letdown': ('letdown', [(0, 41, 1.15), (41, 76, 0), (76, 114, 1.1)], 48),   # (speed 0: a made bridge; the pour between looked wrong)
    'idle2': ('idle', [(0, 30, 1.25), (30, 26, .5), (26, 0, 1.25)], 48), 'idle3': ('tease', [(0, 30, 1.25), (30, 34, .5), (34, 0, 1.3)], 48),
    'tease': ('tease', [(0, 40, 1.2), (40, 100, 1), (100, 40, 1)], 24), 'teaseout': ('tease', [(42, 0, 1.6)], 48),
}
HIT = {'M1': 60, 'M2': 41.8, 'M3': 42.2, 'M4': 64.8, 'M5': 41.3}   # where in the take the move lands
ASIDE = -118   # he steps aside as he leans in, so his elbow stays off the first reel
TAKES = {}
def take(n):
    if n not in TAKES: TAKES[n] = km.frames(f'{SRC}{n}-green.mp4')
    return TAKES[n]
_r = None
def between(n, a, b, t):
    global _r; f = f'{MID}{n}-{a:03d}-{b:03d}-{round(t * 100):02d}.png'
    if not os.path.exists(f):
        os.makedirs(MID, exist_ok=True)
        if _r is None:
            from rife_ncnn_vulkan_python import Rife
            _r = Rife(gpuid=-1, model='rife-v4.6', num_threads=2)
        A, B = (Image.fromarray(take(n)[i][..., ::-1]) for i in (a, b)); _r.process(A, B, timestep=t).save(f)
    return cv2.imread(f)
SMALL = {}
def far(n, a, b):
    if n not in SMALL: SMALL[n] = [cv2.resize(f, (96, 168), interpolation=cv2.INTER_AREA).astype(int) for f in take(n)]
    return float(np.abs(SMALL[n][a] - SMALL[n][b]).mean())
def raw(n, s):
    """the take at picture s, which may fall between two; where it moves too far in one step for a clean one between (a smear), the nearest real one"""
    a = int(np.floor(s + 1e-6)); t = round((s - a) * 4) / 4
    if t >= 1: a += 1; t = 0
    if t == 0: return take(n)[min(a, len(take(n)) - 1)]
    return take(n)[a if t < .5 else a + 1] if far(n, a, a + 1) > SMEAR else between(n, a, a + 1, t)
SMEAR = 30
def path(segs, fps):
    out = []
    for a, b, v in segs:
        if v == 0: out += [(a, b, k / 6) for k in range(1, 6)]; continue
        step = v * 24 / fps * (1 if b > a else -1); s = a
        while (s < b - 1e-6) if step > 0 else (s > b + 1e-6): out.append(s); s += step
    return out + [segs[-1][1]]
REST = [km.key(f) for f in take('idle')[-30:-2]]
def place(im, M, dx=0):
    """onto the canvas at the size and place of his rest pose, colour already times its opacity"""
    p = im.astype(np.float32); p[..., :3] *= p[..., 3:] / 255; Q = np.array(M, np.float64).copy(); Q[0, 2] += (BIG[0] - 720) / 2 + dx; Q[1, 2] += BIG[1] - 1280; Q *= K
    return cv2.warpAffine(p, Q, (W, H), flags=cv2.INTER_AREA if Q[0, 0] < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0).clip(0, 255)
def lean(p):
    """how the picture p (on the canvas) has to be bent for him to stand exactly in the rest pose: a pixel or two off showed as a flicker in his weave at every hand-over"""
    A = place(REST[0], [[1, 0, 0], [0, 1, 0]]); g = lambda q: cv2.cvtColor((q[..., :3] + np.array((90, 110, 130)) * (1 - q[..., 3:] / 255)).clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1); f = dis.calc(g(A), g(p), None); body = A[..., 3] / 255; w = cv2.GaussianBlur(body, (0, 0), 5) + 1e-4
    return np.dstack([cv2.GaussianBlur(f[..., k] * body, (0, 0), 5) / w for k in (0, 1)]).clip(-14, 14)
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def bend(p, f, k): return p if k <= 0 else cv2.remap(p, GX + f[..., 0] * k, GY + f[..., 1] * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0).clip(0, 255)
SETTLE = 14   # pictures over which a clip comes out of the exact rest pose, and goes back into it
def frames(name):
    """the clip's pictures, the first and last ones bent onto the rest pose"""
    if name == 'rest': yield from loose(name); return
    start, end = name != 'teaseout', name != 'tease'; n = len(path(*PLAN[name][1:])); first = None; held = []
    for i, p in enumerate(loose(name)):
        if start and i == 0: first = lean(p)
        if first is not None and i < SETTLE: t = 1 - i / SETTLE; p = bend(p, first, t * t * (3 - 2 * t))
        if end and i >= n - SETTLE: held.append(p); continue
        yield p
    if held:
        last = lean(held[-1])
        for i, p in enumerate(held): t = (i + 1) / len(held); yield bend(p, last, t * t * (3 - 2 * t))
def loose(name):
    if name == 'rest':
        for im in km.breathe(REST + REST[-2:0:-1]): yield place(im, [[1, 0, 0], [0, 1, 0]])
        return
    n, segs, fps = PLAN[name]; M = km.placing(km.key(take(n)[0]), REST[0]); print(name, 'feet at', round(M[1, 0] * 360 + M[1, 1] * 1280 + M[1, 2]), 'of 1280', flush=True)
    for s in path(segs, fps):
        f = between(n, s[0], s[1], s[2]) if isinstance(s, tuple) else raw(n, s); at = s[0] if isinstance(s, tuple) else s
        q = km.key(f, n in ('M1', 'idle') and at > 44); q = km.no_haze(q) if n == 'M5' and 34 < at < 88 else q
        k = np.clip(at / 26, 0, 1) if n == 'tease' else 0; yield place(q, M, ASIDE * k * k * (3 - 2 * k))
def write(name, fps):
    x = lambda fmt, size, rate, *o: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', fmt, '-s', size, '-r', str(rate), '-i', '-', *o], stdin=subprocess.PIPE)
    still = {'rest': 'idle'}.get(name, name); two = f'{2 * W}x{H}'; tv = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
    jobs = [x('rgb24', two, fps, *tv, '-c:v', 'libx264', '-profile:v', 'high', '-crf', '21', '-preset', 'medium', '-bf', '0', '-movflags', '+faststart', '-an', f'{FILM}{name}.mp4'),
        x('rgb24', two, fps, *tv, '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '34', '-deadline', 'good', '-cpu-used', '5', '-row-mt', '1', '-g', '24', f'{FILM}{name}.webm')]
    alpha = None if name == 'teaseout' else x('rgba', f'{W}x{H}', 24, '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '38', '-deadline', 'good', '-cpu-used', '5', '-row-mt', '1', '-auto-alt-ref', '0', f'{OUT}{still}.webm'); ims = []; n = 0; side = 0
    for p in frames(name):
        a = p[..., 3]; side = max(side, int((a[:, 1] > 128).sum()), int((a[:, -2] > 128).sum())); m = np.repeat(a[..., None], 3, 2)
        for j in jobs: j.stdin.write(np.concatenate([p[..., 2::-1], m], 1).round().astype(np.uint8).tobytes())
        if alpha and (fps == 24 or n % 2 == 0):
            q = np.dstack([p[..., 2::-1] * 255 / np.maximum(a[..., None], 1), a]).clip(0, 255).round().astype(np.uint8); alpha.stdin.write(q.tobytes())
            if (n // (fps // 24)) % 2 == 0: ims.append(Image.fromarray(q).resize((360, 640), Image.LANCZOS))
            if name == 'rest' and n == 0: Image.fromarray(q).save(OUT + 'poster.png')
        n += 1
    for j in jobs + [alpha] * bool(alpha): j.stdin.close(); j.wait()
    if alpha: ims[0].save(f'{OUT}{still}.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=80, method=3)
    hit = ''
    if name in HIT: hit = 'windMs ' + str(round(next(i for i, s in enumerate(path(PLAN[name][1], fps)) if s >= HIT[name]) * 1000 / fps))
    print(name, n, 'pictures', round(n / fps * 1000), 'ms', hit, 'side', side, os.path.getsize(f'{FILM}{name}.mp4') // 1024, 'KB', flush=True)
def home():
    """film/home.webp, as Ribbit Ronin's (its make_films.py says what it is)"""
    flat = lambda p: cv2.resize(p[..., :3] + np.array((90, 110, 130)) * (1 - p[..., 3:] / 255), (360, 640), interpolation=cv2.INTER_AREA); R = list(frames('rest')); body = cv2.resize(R[0][..., 3], (360, 640), interpolation=cv2.INTER_AREA) / 255; rests = [flat(p) for p in R]; goal = rests[0]
    grey = lambda a: cv2.cvtColor(a.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1); out = np.zeros((5 * 128, 8 * 72, 3), np.uint8)
    for n in range(40):
        q = rests[min(n * 3, len(rests) - 1)]; f = dis.calc(grey(goal), grey(q), None); w = cv2.GaussianBlur(body, (0, 0), 7) + 1e-4; f = np.dstack([cv2.GaussianBlur(f[..., k] * body, (0, 0), 7) / w for k in (0, 1)]); f *= np.clip(cv2.GaussianBlur(body, (0, 0), 16) * 3, 0, 1)[..., None]
        c = cv2.resize(f * 2, (72, 128), interpolation=cv2.INTER_AREA); cell = np.full((128, 72, 3), 127.5); cell[..., 0] += c[..., 0] / 48 * 127.5; cell[..., 1] += c[..., 1] / 48 * 127.5; y, x = divmod(n, 8); out[y * 128:y * 128 + 128, x * 72:x * 72 + 72] = cell.round().clip(0, 255)
    Image.fromarray(out).save(FILM + 'home.webp', lossless=True, exact=True)
if __name__ == '__main__':
    os.makedirs(FILM, exist_ok=True); want = sys.argv[1:] or ['rest', 'home', *PLAN]
    for n in want:
        home() if n == 'home' else write(n, 24 if n == 'rest' else PLAN[n][2])
        TAKES.clear(); SMALL.clear()   # (a take is some 350 MB)
