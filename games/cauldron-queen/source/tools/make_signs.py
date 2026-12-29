"""The title screen's three labels as things from her shop (29 Dec 2026: "the generic circling ... doesn't help with the AI usage"), painted by hand-written
rules, no generator: ui/sign-max.webp, a crooked board on two ropes with potion over its top edge; ui/tag-1.webp and tag-2.webp, torn parchment potion
labels tied on with twine.   python3 source/tools/make_signs.py"""
import sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0, 'source/tools')
from make_titles import build, fit, gloss, blur, disc, GOLD, PINK, GREEN, GOO
def fbm(h, w, sx, sy, seed, n=4):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.
    for _ in range(n):
        g = r.random((max(2, int(h / sy) + 3), max(2, int(w / sx) + 3))).astype(np.float32); out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); amp *= .5; sx, sy = max(2, sx / 2), max(2, sy / 2)
    return (out - out.min()) / np.ptp(out)
def poly(h, w, pts): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(np.array(pts) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255
def over(base, rgb, mask):
    k = np.clip(mask, 0, 1)[..., None]; a = base[..., 3:]; na = k + a * (1 - k); base[..., :3] = np.where(na > 1e-4, (np.asarray(rgb, np.float32) * k + base[..., :3] * a * (1 - k)) / np.maximum(na, 1e-4), 0); base[..., 3:] = na
def light(mask, soft):  # how a slab catches light from the upper left: + on its lit edges, - on the others
    b = blur(mask, soft); return (np.roll(b, (int(soft), int(soft * .6)), (0, 1)) - np.roll(b, (-int(soft), -int(soft * .6)), (0, 1)))
def ragged(x0, y0, x1, y1, step, rough, seed, bites=0):
    """a four-sided outline that wanders, with a few bites out of it"""
    r = np.random.default_rng(seed); P = []
    for (ax, ay), (bx, by) in zip([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]):
        L = np.hypot(bx - ax, by - ay); n = max(3, int(L / step)); nx, ny = (by - ay) / L, -(bx - ax) / L; walk = np.cumsum(r.normal(0, rough * .55, n)); walk -= np.linspace(walk[0], walk[-1], n); cut = set(r.integers(2, n - 1, bites).tolist()) if bites and n > 8 else ()
        for i in range(n):
            t = i / n; o = walk[i] + r.normal(0, rough * .35) - (rough * 3.2 if i in cut else 0); P.append((ax + (bx - ax) * t + nx * o, ay + (by - ay) * t + ny * o))
    return P
def twine(c, a, b, wide, sag=0):
    """a twisted cord from a to b"""
    h, w = c.shape[:2]; n = 160; t = np.linspace(0, 1, n); x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t); p = np.stack([x, y], 1)
    line = lambda k: (lambda m: (cv2.polylines(m, [np.round(p * 16).astype(np.int32)], False, 255, max(1, int(k)), cv2.LINE_AA, 4), m.astype(np.float32) / 255)[1])(np.zeros((h, w), np.uint8))
    over(c, (44, 24, 14), line(wide * 1.7)); over(c, (188, 138, 72), line(wide)); m = np.zeros((h, w), np.uint8); L = np.hypot(np.diff(x), np.diff(y)).sum()
    for s in np.arange(0, 1, wide * .85 / L):
        i = min(n - 2, int(s * n)); d = np.array([x[i + 1] - x[i], y[i + 1] - y[i]]); d /= np.linalg.norm(d); q = np.array([-d[1], d[0]]); u = np.array([x[i], y[i]]); cv2.line(m, tuple(np.round(u - q * wide * .5 - d * wide * .35).astype(int).tolist()), tuple(np.round(u + q * wide * .5 + d * wide * .35).astype(int).tolist()), 255, max(1, int(wide * .22)), cv2.LINE_AA)
    over(c, (104, 62, 26), m.astype(np.float32) / 255 * line(wide)); over(c, (244, 206, 136), blur(np.roll(line(wide * .28), (-int(wide * .2), -int(wide * .2)), (0, 1)), 1) * .7)
def paste(c, im, x, y):
    q = np.asarray(im).astype(np.float32); h, w = q.shape[:2]; sub = c[y:y + h, x:x + w]; q = q[:sub.shape[0], :sub.shape[1]]; over(sub, q[..., :3], q[..., 3] / 255)
def finish(c, wide, path, turn):
    im = Image.fromarray(np.dstack([np.clip(c[..., :3], 0, 255), np.clip(c[..., 3], 0, 1) * 255]).astype(np.uint8), 'RGBA').rotate(turn, resample=Image.BICUBIC, expand=True); im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox()); im = im.resize((wide, round(im.height * wide / im.width)), Image.LANCZOS); im.save(path, quality=92, method=6); print(path, im.size)

def board():
    H, W = 900, 2200; c = np.zeros((H, W, 4), np.float32); x0, x1, y0, y1 = 120, W - 120, 330, 720
    for x, d in ((430, -46), (W - 430, 40)): twine(c, (x + d, 0), (x, y0 + 74), 25)
    m = poly(H, W, [(x0 + 26, y0 + 12)] + ragged(x0, y0, x1, y1, 58, 7, 4, 2)[1:]); split = np.zeros((H, W), np.float32)
    # two planks, the seam between them wandering
    ym = (y0 + y1) / 2 + 12; seam = [(x, ym + 7 * np.sin(x / 170) + 4 * np.sin(x / 61)) for x in range(x0, x1 + 1, 20)]; s8 = np.zeros((H, W), np.uint8); cv2.polylines(s8, [np.array(seam, np.int32)], False, 255, 9, cv2.LINE_AA); split = s8.astype(np.float32) / 255
    yy, xx = np.mgrid[:H, :W].astype(np.float32); bend = fbm(H, W, 700, 150, 5, 3) * 150
    for kx, ky, r in ((660, 610, 60), (1720, 440, 50)): d = np.hypot((xx - kx) / 2.3, yy - ky); bend += 95 * np.exp(-(d / r) ** 2) * np.sign(yy - ky)
    ring = .5 + .5 * np.sin((yy + bend) / 8.5 + 2.4 * fbm(H, W, 420, 30, 6)); fine = fbm(H, W, 260, 5, 7, 3); tone = np.clip(.30 + .30 * ring + .42 * fine - .1, 0, 1)
    stops = np.array([(38, 14, 18), (88, 36, 28), (142, 66, 36), (204, 118, 60)], np.float32); v = tone * 2.999; i = v.astype(int); wood = stops[i] + (stops[i + 1] - stops[i]) * (v - i)[..., None]
    wood *= (np.where(yy > ym, .90, 1.04) + .16 * (fbm(H, W, 500, 260, 8) - .5))[..., None]; wood += light(m, 13)[..., None] * 95 + light(1 - split * m, 6)[..., None] * 60
    for kx, ky, r in ((660, 610, 24), (1720, 440, 20)): d = np.hypot((xx - kx) / 1.5, yy - ky); wood *= (1 - .62 * np.exp(-(d / r) ** 2))[..., None]
    big = blur(cv2.dilate(m, disc(11)), 1.4); fall = np.roll(big, (15, 5), (0, 1)); over(c, (26, 9, 20), np.maximum(big, fall)); over(c, wood, m); over(c, (30, 14, 14), split * m * .92); over(c, (236, 176, 108), np.roll(split, 9, 0) * m * .30)
    for x in (430, W - 430):  # the ropes come through and are knotted in front
        q = np.zeros((H, W), np.uint8); cv2.circle(q, (x, y0 + 74), 31, 255, -1, cv2.LINE_AA); over(c, (30, 14, 16), q.astype(np.float32) / 255); twine(c, (x - 25, y0 + 62), (x + 25, y0 + 88), 27); twine(c, (x + 23, y0 + 60), (x - 20, y0 + 94), 25); twine(c, (x + 6, y0 + 92), (x + 20, y0 + 158), 15)
    # potion spilt over the top edge
    g = np.zeros((H, W), np.float32)
    for a, b, runs in ((620, 1010, ((668, 70, 20), (742, 44, 17), (826, 92, 22), (916, 62, 18), (968, 34, 14))), (1250, 1480, ((1294, 40, 16), (1366, 62, 20), (1438, 30, 14)))):
        q = np.zeros((H, W), np.uint8); cv2.ellipse(q, ((a + b) // 2, y0 + 4), ((b - a) // 2, 25), 0, 0, 360, 255, -1, cv2.LINE_AA)
        for x, L, r in runs:
            for k in range(L + r): u = k / (L + r); wide = r * (.66 + 1.5 * (1 - u) ** 4); cv2.line(q, (int(x - wide), y0 + k), (int(x + wide), y0 + k), 255, 1)
            cv2.circle(q, (x, y0 + L), int(r * 1.05), 255, -1, cv2.LINE_AA)
        g = np.maximum(g, q.astype(np.float32) / 255)
    g = np.clip((blur(g, 5) - .35) * 3.4, 0, 1); over(c, (40, 6, 30), np.roll(blur(cv2.dilate(g, disc(7)), 3), 9, 0) * m * .55); over(c, (92, 6, 74), blur(cv2.dilate(g, disc(6)), 1.2)); over(c, gloss(np.clip(g, 0, 1), GOO, 22), g)
    a = fit(build([('WIN UP TO', 120, [(255, 250, 232), (250, 226, 190), (214, 168, 122)])], seed=5, drip=0, tilt=0), 860, 215); b = fit(build([('50,000x', 200, GOLD)], seed=3, drip=0, tilt=0), 1010, 325)
    wide = a.width + b.width + 34; xa = (W - wide) // 2; mid = (y0 + y1) // 2 + 34; paste(c, a, xa, mid - a.height // 2 + 6); paste(c, b, xa + a.width + 34, mid - b.height // 2)
    finish(c, 1100, 'assets/ui/sign-max.webp', 1.6)

def tag(name, tone, seed, path, turn, stain, corner):
    H, W = 620, 1300; c = np.zeros((H, W, 4), np.float32); x0, x1, y0, y1 = 70, W - 70, 170, 540; cx = W // 2
    m = poly(H, W, ragged(x0, y0, x1, y1, 26, 6.5, seed, 5)); yy, xx = np.mgrid[:H, :W].astype(np.float32)
    age = fbm(H, W, 300, 200, seed + 1); grain = fbm(H, W, 34, 10, seed + 2, 3); inside = np.clip(cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) / 74, 0, 1)
    v = np.clip(.20 + .66 * inside ** .55 + .46 * (age - .5) + .16 * (grain - .5), 0, 1); stops = np.array([(84, 36, 28), (168, 98, 52), (222, 168, 100), (246, 212, 150)], np.float32); u = v * 2.999; i = u.astype(int); paper = stops[i] + (stops[i + 1] - stops[i]) * (u - i)[..., None]
    fold = light((xx > cx - 160).astype(np.float32), 7) + light((xx > cx + 236).astype(np.float32), 7); paper += fold[..., None] * 34 + light(m, 8)[..., None] * 80
    # a ring where a flask stood, and a splash
    sx, sy, sr = stain; d = np.abs(np.hypot(xx - sx, (yy - sy) * 1.05) - sr) + 16 * (fbm(H, W, 80, 80, seed + 3) - .5); paper = paper * (1 - .5 * np.exp(-(d / 8) ** 2)[..., None] * (1 - np.array([.80, .16, .55]))[None, None])
    big = blur(cv2.dilate(m, disc(8)), 1.2); over(c, (30, 8, 26), np.maximum(big, np.roll(big, (14, 6), (0, 1)))); over(c, paper, m)
    # one corner curls over
    k = 88; p = {'r': [(x1 - k, y1 + 9), (x1 + 9, y1 - k), (x1 - k * .92, y1 - k * .86)], 'l': [(x0 + k, y1 + 9), (x0 - 9, y1 - k), (x0 + k * .92, y1 - k * .86)]}[corner]; gone = {'r': (xx - x1) + (yy - y1) + k, 'l': (x0 - xx) + (yy - y1) + k}[corner]
    c[..., 3] *= np.clip(-gone / 3 + .5, 0, 1) * (gone < 400) + 0; q = poly(H, W, p); over(c, (36, 12, 24), blur(cv2.dilate(q, disc(7)), 3) * (c[..., 3] > .5) * .75); over(c, (42, 16, 22), blur(cv2.dilate(q, disc(5)), 1)); over(c, np.array((214, 158, 96), np.float32) + light(q, 9)[..., None] * 110, q)
    # the string: up to the frame, round and in a bow
    for x in (cx - 190, cx + 190):
        h8 = np.zeros((H, W), np.uint8); cv2.circle(h8, (x, y0 + 44), 23, 255, -1, cv2.LINE_AA); over(c, (120, 60, 30), cv2.dilate(h8, disc(7)).astype(np.float32) / 255); over(c, (34, 10, 26), h8.astype(np.float32) / 255); twine(c, (x, y0 + 40), (x + (26 if x < cx else -26), 0), 15)
    t = fit(build([(name, 150, tone)], seed=seed, drip=1.15 if tone is PINK else 0, goo=GOO, tilt=0), 1070, 275); paste(c, t, (W - t.width) // 2, (y0 + y1) // 2 + 26 - t.height // 2)
    finish(c, 760, path, turn)
board(); tag("WITCH'S BREW", GREEN, 11, 'assets/ui/tag-1.webp', 2.2, (210, 420, 92), 'r'); tag('MAX BREW', PINK, 23, 'assets/ui/tag-2.webp', -2.6, (1080, 330, 86), 'l')
