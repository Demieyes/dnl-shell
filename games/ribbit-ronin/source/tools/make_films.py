"""Ribbit Ronin: the frog's clips. Four takes (Seedance 2.5 on Layer, 1 Jan 2027, all from one standing picture on flat magenta; the takes and their
cut-out frames are not in the repo). Cut out by frog_key.py.
    python3 games/ribbit-ronin/source/tools/make_films.py <folder with sl, id, c_tease and c_letdown: the cut-out frames>  [clip ...]
Writes assets/character: film/ for the shell's film player, webm and webp for the fallback, the poster, and prints the clip lengths."""
import os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inbetween import between
SRC, G = sys.argv[1], 'games/ribbit-ronin/assets/character/'; W, H, FPS = 720, 1280, 24
FEET = H * .95
def finish(p, name):
    """the strike ends past the take's own picture, where the key let the blade fade out: it gets its point back, inside the picture"""
    if name not in ('sl/027', 'sl/028'): return p
    h, w = p.shape[:2]; S = 4; tip = np.zeros((h * S, w * S), np.uint8); far = np.array([(640, 800), (713, 800), (713, 873), (707, 884), (697, 896), (684, 907), (668, 917), (640, 1000)]) * S; cv2.fillPoly(tip, [far.astype(np.int32)], 1)
    keep = cv2.resize((tip * 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_AREA) / 255.
    a = p[..., 3].copy(); zone = np.zeros_like(a); zone[:, 640:] = 1; solid = np.clip(a / np.maximum(1, np.clip((w - 1 - np.arange(w)) / 34, .04, 1) * 255)[None], 0, 1)   # (the key's fade taken back)
    p[..., 3] = np.where(zone > 0, (solid > .5) * 255. * keep, a); q = p[..., 3]
    line = np.zeros((h * S, w * S), np.uint8); cv2.polylines(line, [(np.array([(713, 871), (707, 884), (697, 896), (684, 907), (668, 917), (658, 921)]) * S).astype(np.int32)], False, 255, 3 * S, cv2.LINE_AA); k = cv2.resize(line, (w, h), interpolation=cv2.INTER_AREA)[..., None] / 255.
    p[..., :3] = p[..., :3] * (1 - k) + np.array((38, 34, 52)) * k; p[..., 3] = np.maximum(q, k[..., 0] * 255); return p
def even(p):
    """a smooth edge: the key's own goes in steps"""
    a = cv2.GaussianBlur(p[..., 3], (0, 0), 1.25) / 255; a = np.clip((a - .36) / .36, 0, 1); p[..., 3] = a * a * (3 - 2 * a) * 255; return p
def read(f, name=''):
    p = cv2.cvtColor(cv2.imread(f, -1), cv2.COLOR_BGRA2RGBA).astype(np.float32); p = even(finish(p, name)); p[..., :3] *= p[..., 3:] / 255; return p
def pic(folder, i): return read(f'{SRC}/{folder}/{i:03d}.png', f'{folder}/{i:03d}')
BLADE = np.array([(384, 815), (445, 813), (520, 807), (595, 789), (645, 774), (679, 762), (663, 796), (602, 830), (531, 845), (445, 851), (384, 850)], np.float32)   # the sword's blade in picture sl/029: whole, from guard to point
def lay(i, shape, a, b, c, d):
    """the blade cut out of picture `i` and turned so that its guard and point, a and b there, come to c and d"""
    a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); z = complex(*(d - c)) / complex(*(b - a)); M = np.array([[z.real, -z.imag, 0], [z.imag, z.real, 0]]); M[:, 2] = c - M[:, :2] @ a
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [shape.astype(np.int32)], 255, cv2.LINE_AA); return cv2.warpAffine(pic('sl', int(i)) * (m[..., None] / 255.).astype(np.float32), M, (W, H), flags=cv2.INTER_CUBIC).clip(0, 255)
def reblade(p, root, point):
    """where an in-between lost part of the blade: the whole one from sl/029 laid over it, from `root` (the guard) to `point`"""
    q = lay('029', BLADE, (384, 832), (676, 766), root, point); return q + p * (1 - q[..., 3:] / 255)
HIGH = np.array([(256, 566), (270, 557), (300, 531), (350, 495), (400, 465), (450, 438), (500, 414), (520, 405), (545, 403), (578, 413), (550, 426), (500, 447), (450, 472), (400, 501), (350, 535), (284, 582), (270, 592)], np.float32)   # the blade in picture sl/087
ARC = {87: ((270, 570), (573, 414)), 88: ((252, 666), (564, 511)), 89: ((246, 746), (580, 612))}   # guard and point while it drops behind his hat
def behind(p, a, t):
    """the blade passing behind the hat, where the in-between lost it: its scraps taken off, the whole one put under him"""
    g = np.zeros((H, W), bool); g[520:648, 300:640] = True; c = p[..., :3] / np.maximum(p[..., 3:] / 255, 1e-3); bad = g & (c.max(2) > 70) & (c[..., 0] - c[..., 2] < 34) & (p[..., 3] > 8); bad = cv2.dilate(bad.astype(np.uint8), np.ones((7, 7)))
    low = g & (c[..., 0] - c[..., 2] > 60); bad = bad.astype(bool) & ~low; p[bad] = 0
    q = [np.array(ARC[a][k], float) * (1 - t) + np.array(ARC[a + 1][k], float) * t for k in (0, 1)]; return p + lay('087', HIGH, *ARC[87], *q) * (1 - p[..., 3:] / 255)
def mid(folder, a, b, t=.5):
    p = read(between(SRC, (folder, a), (folder, b), t)); over = np.clip(np.minimum(p[..., 0], p[..., 2]) - p[..., 1] - 26, 0, None) * (p[..., 2] > p[..., 0] * .62); p[..., 0] -= over; p[..., 2] -= over   # the wall's pink, where it bled into him
    if (folder, a, b, t) == ('sl', 28, 29, .75): p = reblade(p, (381, 842), (680, 777))
    if (folder, a, b, t) == ('sl', 1, 29, .75): p = reblade(p, (381, 818), (672, 752))
    if folder == 'sl' and a in (87, 88) and b == a + 1: p = behind(p, a, t)
    return p
def flow(folder, seq, big=()):
    """the take's pictures at twice the speed of film: one between each two, three where it jumps (`big`: the pairs)"""
    for a, b in zip(seq, seq[1:]):
        yield pic(folder, a)
        if a == b: yield pic(folder, a); continue
        lo, hi = min(a, b), max(a, b)
        for t in ((.25, .5, .75) if (lo, hi) in big else (.5,)): yield mid(folder, lo, hi, t if a < b else 1 - t)
    yield pic(folder, seq[-1])
def untwo(folder, seq):
    """a take drawn on twos (every picture shown twice): the second of each pair becomes the step to the next"""
    small = {i: cv2.resize(pic(folder, i), (90, 160), interpolation=cv2.INTER_AREA) for i in set(seq)}
    for n, i in enumerate(seq):
        same = n and np.abs(small[i] - small[seq[n - 1]]).mean() < .35; nx = seq[n + 1] if n + 1 < len(seq) else i
        yield mid(folder, min(i, nx), max(i, nx)) if same and nx != i and np.abs(small[nx] - small[i]).mean() > .3 else pic(folder, i)
def warp(p, skew=0, sx=1, sy=1):
    """a lean and a squash about his feet, on the whole picture"""
    if not skew and sx == sy == 1: return p
    k = np.tan(np.radians(skew)); cx = W / 2
    m = np.float32([[sx, k * sy, cx - sx * cx - k * sy * FEET], [0, sy, FEET - sy * FEET]]); return cv2.warpAffine(p, m, (W, H), flags=cv2.INTER_CUBIC).clip(0, 255)
def sweep(p, t):
    """the swing itself: one clean white sweep round him with a dark edge, no fire. t: 0 to 1"""
    out = lambda v: 1 - (1 - min(1, max(0, v))) ** 3; h, z = out((t + .1) / .5), out((t - .28) / .72); a0, a1 = -1.15 - z * 2.95, -1.15 - h * 2.95
    if a0 - a1 < .05: return p
    S = 4; e = np.linspace(0, 1, 60); an = a0 + (a1 - a0) * e; wd = np.sin(np.pi * e) ** .8 * 48 * (1 - z * .6); c = np.float32([336, 770]); r = 318
    poly = np.concatenate([np.stack([c[0] + np.cos(an) * r, c[1] + np.sin(an) * r], 1), np.stack([c[0] + np.cos(an) * (r - wd), c[1] + np.sin(an) * (r - wd)], 1)[::-1]])
    big = np.zeros((H * S // 2, W * S // 2, 4), np.float32); q = (poly * S / 2).round().astype(np.int32); cv2.polylines(big, [q], True, (20, 32, 42, 255), 18, cv2.LINE_AA); cv2.fillPoly(big, [q], (255, 255, 255, 255), cv2.LINE_AA)
    o = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA); return o + p * (1 - o[..., 3:] / 255)
ease = lambda v: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, v)))
def laugh(n, deep):
    """blade held high: the take's own pictures there and back, and his whole body shaking with the laugh (48 pictures a second)"""
    loop = list(flow('sl', [36, 37, 38, 39, 38, 37, 36, 35, 34, 33, 32, 33, 34, 35, 36]))[:-1]
    for i in range(n):
        env = min(1, i / 8, (n - 1 - i) / 8); q = np.sin(i / 48 * 2 * np.pi * 3.2) * deep * max(0, env); yield warp(loop[i % len(loop)], 0, 1 - q * .5, 1 + q)
UP, DOWN = [103, 98, 94, 91, 90, 89, 88, 87, 86, 85, 84], list(range(84, 104))
def rest():
    """the take, with him breathing: twice in five seconds he rises two hundredths of his height and leans a hair to the board, from and back to the pose
    every clip starts on (the take alone moved 2.2% of his height, Goat of Valhalla's rest 5%: he must not stand frozen)"""
    for i in range(120): b = (1 - np.cos(i / 120 * 4 * np.pi)) / 2; yield warp(pic('id', i), -.55 * b, 1 - .006 * b, 1 + .022 * b)
def slash():
    """48 pictures a second. The wind-up; the strike on picture 22 (458 ms); he stands in it from 36 (750 ms) for as long as there are cuts to make; then the blade
    goes straight back over his shoulder (not up in the air again: the take's way, which jumped)"""
    P, M = (lambda i: pic('sl', i)), (lambda a, b, t=.5: mid('sl', a, b, t))
    up = [P(0), P(0), M(0, 1, .25), M(0, 1, .75), P(1), P(1), M(1, 2), P(2), M(2, 3, .25), P(3), M(3, 4), P(4), M(4, 5), P(5), M(5, 6), P(6), P(7), P(7), P(8), P(9), P(10), P(10)]
    hit = [warp(sweep(P(27), i / 12) if i < 13 else P(27), 0, 1 + .016 * np.exp(-i / 4.4), 1 - .03 * np.exp(-i / 4.4)) for i in range(18)]
    return up + hit + [P(28), M(28, 29, .75), P(29), P(29), M(1, 29, .75), P(1), P(1), P(1), M(0, 1, .75), M(0, 1, .25), P(0), P(0), P(0), P(0)]
BIG = {(84, 85), (85, 86), (86, 87), (87, 88), (88, 89)}
def raised(n, deep):
    yield from flow('sl', UP, BIG); yield from (mid('sl', 36, 84, t) for t in (.75, .5, .25)); yield from laugh(n, deep); yield from (mid('sl', 36, 84, t) for t in (.25, .5, .75)); yield from flow('sl', DOWN, BIG)
def win(): return raised(57, .012)
def bigwin(): return raised(141, .018)
LEAN = 4
def tease(): there = list(range(30, 92)) + list(range(92, 30, -1)); return (warp(p, LEAN * ease(n / 16)) for n, p in enumerate(untwo('c_tease', list(range(30)) + there * 2)))
def teaseout(): return (warp(p, LEAN * (1 - ease(n / 14))) for n, p in enumerate(untwo('c_tease', list(range(92, 121)))))
def letdown(): return untwo('c_letdown', list(range(121)))
def crisp(p): return np.dstack([np.minimum((p[..., :3] + .45 * (p[..., :3] - cv2.GaussianBlur(p[..., :3], (0, 0), 1.1))).clip(0, 255), p[..., 3:]), p[..., 3:]])   # what the video codec takes off the ink lines, put back first
def write(name, frames, slots, fps=FPS):
    """for the film player: colour on the left, the cut-out as grey on the right, in ordinary video. For the fallback: see-through webm and webp"""
    os.makedirs(G + 'film', exist_ok=True); jobs = []
    run = lambda fmt, size, *o, rate=fps: jobs.append((fmt, subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', fmt, '-s', size, '-r', str(rate), '-i', '-', *o], stdin=subprocess.PIPE)))
    tv = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
    if 'film' in slots:
        run('rgb24', f'{W * 2}x{H}', *tv, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-profile:v', 'high', '-bf', '0', *(['-g', '6'] if name == 'slash' else []), '-movflags', '+faststart', f'{G}film/{name}.mp4')
        run('rgb24', f'{W * 2}x{H}', *tv, '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '28', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', f'{G}film/{name}.webm')
    if 'clip' in slots:
        run('rgba', f'{W}x{H}', '-vf', 'scale=900:1600:flags=lanczos', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '26', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', f'{G}{name}.webm', rate=FPS)
        run('rgba', f'{W}x{H}', '-vf', 'scale=450:800:flags=lanczos', '-r', '12', '-c:v', 'libwebp_anim', '-lossless', '0', '-q:v', '60', '-loop', '0', f'{G}{name}.webp', rate=FPS)
    n = 0
    for p in frames:
        n += 1
        p = crisp(p); two = np.concatenate([p[..., :3], np.repeat(p[..., 3:], 3, 2)], 1).clip(0, 255).round().astype(np.uint8).tobytes(); un = np.dstack([p[..., :3] / np.maximum(p[..., 3:] / 255, 1e-3) * (p[..., 3:] > 0), p[..., 3:]]).clip(0, 255).round().astype(np.uint8).tobytes()
        
        for fmt, j in jobs:
            if fmt == 'rgb24': j.stdin.write(two)
            elif fps == FPS or n % 2: j.stdin.write(un)   # (the see-through fallbacks stay at 24 a second)
    for _, j in jobs: j.stdin.close(); j.wait()
    print(f'{name}: {round(n / fps * 1000)}', slots, flush=True)
def home():
    """film/home.webp: how he gets from any moment of his rest to the pose every clip starts in. For each third picture of the rest (8 to a row) where each
    part of him stands compared with that pose, red across and green down, 127.5 is nothing and the ends are 48 pixels. The player bends one picture into
    the other with it, so nobody is mixed out of two poses (that showed him double for a tenth of a second)"""
    from scipy import ndimage as N
    flat = lambda p: cv2.resize(p[..., :3] + np.array((90, 110, 130)) * (1 - p[..., 3:] / 255), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    rests = [flat(p) for p in rest()]; goal = rests[0]; grey = lambda a: cv2.cvtColor(a.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1)
    body = cv2.resize(pic('id', 0)[..., 3], (W // 2, H // 2), interpolation=cv2.INTER_AREA) / 255; out = np.zeros((5 * 128, 8 * 72, 3), np.uint8); m = lambda a, b: float(np.abs(a - b).mean()); Y, X = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
    for n in range(40):
        f = dis.calc(grey(goal), grey(rests[n * 3]), None); w = cv2.GaussianBlur(body, (0, 0), 7) + 1e-4; f = np.dstack([cv2.GaussianBlur(f[..., k] * body, (0, 0), 7) / w for k in (0, 1)]); near = np.clip(cv2.GaussianBlur(body, (0, 0), 16) * 3, 0, 1)[..., None]; f = f * near
        a = (X + f[..., 0], Y + f[..., 1]); moved = cv2.remap(rests[n * 3].astype(np.float32), *a, cv2.INTER_LINEAR)
        if n % 6 == 0: print('home', n * 3, 'apart', round(m(goal, rests[n * 3]), 2), 'after', round(m(goal, moved), 2), 'most', round(float(np.abs(f).max()) * 2, 1))
        q = cv2.resize(f * 2, (72, 128), interpolation=cv2.INTER_AREA); cell = np.full((128, 72, 3), 127.5); cell[..., 0] += q[..., 0] / 48 * 127.5; cell[..., 1] += q[..., 1] / 48 * 127.5; y, x = divmod(n, 8); out[y * 128:y * 128 + 128, x * 72:x * 72 + 72] = cell.round().clip(0, 255)
    from PIL import Image
    Image.fromarray(out).save(f'{G}film/home.webp', lossless=True, exact=True)
if __name__ == '__main__':
    want = sys.argv[2:]; full = lambda: (warp(pic('c_tease', i), LEAN * ease(i / 16) * ease((120 - i) / 16)) for i in range(121))
    PLAN = {'rest': (rest, ['film']), 'idle': (rest, ['clip']), 'slash': (slash, ['film', 'clip']), 'win': (win, ['film', 'clip']), 'bonus': (win, ['clip']), 'bigwin': (bigwin, ['film', 'clip']), 'letdown': (letdown, ['film', 'clip'])}
    if not want or 'home' in want: home()
    for n, (f, s) in PLAN.items():
        if not want or n in want: write(n, f(), s, 48 if n in ('slash', 'win', 'bonus', 'bigwin') else FPS)
    if not want or 'tease' in want: write('tease', tease(), ['film']); write('teaseout', teaseout(), ['film']); write('tease', full(), ['clip'])
    if not want: cv2.imwrite(G + 'poster.png', cv2.cvtColor(cv2.resize(np.dstack([(pic('id', 0)[..., :3] / np.maximum(pic('id', 0)[..., 3:] / 255, 1e-3)).clip(0, 255), pic('id', 0)[..., 3]]), (900, 1600), interpolation=cv2.INTER_CUBIC).clip(0, 255).round().astype(np.uint8), cv2.COLOR_RGBA2BGRA))
