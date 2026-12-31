"""Squawk's own symbol: he leans out of a brass porthole, over its rim, with a sea-bright burst behind him; when he grabs, he throws
his wings wide out of it in a shower of coins (Dylan, 28 Dec 2026: "the parrot symbol needs a huge lift in animation and style").
Made from his filmed moves on magenta (source/character), free. Run from the repo root; then tools/make-mobile.mjs.
P.png the symbol, live/P.webp the win, live/P2.webp the smaller move for landing and resting."""
import sys, cv2, numpy as np
from PIL import Image
CH, OUT = 'games/captain-squawk/source/character/', 'games/captain-squawk/assets/symbols/'
# the clip's frame is V/512 cells across (it was 702: his wings and hat were cut in 28 of the 36 frames; game.js scale: V / 512)
V = 860; N = 940; U = N / V         # U: pixels of ours per 1/512 of a cell
C = N // 2; CY = C + int(14 * U); R, RI = 214 * U, 158 * U
ARM = 104; INK = (38, 12, 10); el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2)
yy, xx = np.mgrid[:N * 2, :N * 2] / 2.0
rr = np.hypot(xx - C, yy - CY); an = np.arctan2(yy - CY, xx - C); lit = -(np.cos(an) * .45 + np.sin(an) * .9)

def down(a): return cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA)
def pic(mask_colors):
    o = np.zeros((N * 2, N * 2, 4), np.float32)
    for m, c in mask_colors: o[m] = (*c, 255)
    a = o[..., 3:] / 255; o[..., :3] *= a; o = down(o); al = np.maximum(o[..., 3:] / 255, 1e-4); o[..., :3] /= al
    return np.clip(o, 0, 255).astype(np.uint8)
def back(turn):
    """the view through the glass: rays from the middle, in flat steps, darker under the rim"""
    ray = np.sin(an * 9 + turn) > 0; inside = rr < RI + 4 * U; under = np.hypot(xx - C, yy - CY - 20 * U) > RI - 2 * U
    return pic([(inside, (18, 120, 178)), (inside & ray, (32, 158, 208)), (inside & (rr < 96 * U), (74, 204, 232)), (inside & (rr < 96 * U) & ray, (132, 232, 244)), (inside & under, (12, 66, 118))])
def ring(shine):
    q = [((rr < R + 11 * U) & (rr > RI - 9 * U), INK), ((rr < R) & (rr > RI), (240, 160, 30))]
    band = lambda a, b: (rr < a * U) & (rr > b * U)
    top, low = lit > .25, lit < -.35
    q += [(band(214, 158) & top, (255, 200, 52)), (band(214, 158) & low, (206, 116, 20)),
          (band(214, 201) & top, (255, 246, 190)), (band(214, 201) & low, (150, 70, 12)), (band(214, 201) & ~top & ~low, (255, 200, 60)),
          (band(171, 158) & top, (136, 60, 12)), (band(171, 158) & low, (255, 236, 150)), (band(171, 158) & ~top & ~low, (184, 96, 16)),
          (band(203.5, 200.5), INK), (band(172.5, 169.5), INK)]
    # a bright glint running round the brass
    if shine is not None:
        d = np.abs((an - shine + np.pi) % (2 * np.pi) - np.pi); q += [(band(200, 173) & (d < .20), (255, 250, 214))]
    for k in range(8):
        t = k * np.pi / 4 + np.pi / 8; bx, by = C + 186.5 * U * np.cos(t), CY + 186.5 * U * np.sin(t); b = np.hypot(xx - bx, yy - by); up = np.hypot(xx - bx + 3 * U, yy - by + 4 * U)
        q += [(b < 14 * U, INK), (b < 10.5 * U, (196, 104, 16)), ((b < 10.5 * U) & (up < 9.5 * U), (255, 214, 80)), (up < 3.6 * U, (255, 252, 226))]
    return pic(q)
def key(f):
    b, g, r = [c.astype(np.float32) for c in cv2.split(f)]
    m = np.clip(1 - (np.sqrt((255 - r) ** 2 + g ** 2 + (255 - b) ** 2) - 50) / 70, 0, 1); a = cv2.GaussianBlur(cv2.erode(((1 - m) * 255).astype(np.uint8), np.ones((3, 3), np.uint8)), (3, 3), 0)
    sp = np.clip(np.minimum(r, b) - g, 0, None) * (m > .02) * .5 * m
    return np.dstack([np.clip(r - sp, 0, 255), g, np.clip(b - sp, 0, 255), a]).astype(np.uint8)
def film(name): 
    cap = cv2.VideoCapture(f'{CH}{name}-magenta.mp4'); fr = []
    while True:
        ok, f = cap.read()
        if not ok: return fr
        fr.append(f)
def over(a, b):
    k = b[..., 3:].astype(np.float32) / 255; ka = a[..., 3:].astype(np.float32) / 255; o = k + ka * (1 - k)
    rgb = (b[..., :3] * k + a[..., :3] * ka * (1 - k)) / np.maximum(o, 1e-4); return np.dstack([rgb, o * 255]).round().astype(np.uint8)
MIDX, MIDY = 455, 905               # the middle of his bust in the 1080 x 1920 film
def place(f, grow=1.0, lift=0.0, turn=0.0):
    k = .56 * U * grow; M = cv2.getRotationMatrix2D((MIDX, MIDY + 260), turn, k); M[0, 2] += C - MIDX; M[1, 2] += CY + (146 - lift) * U - (MIDY + 260)
    p = key(f).astype(np.float32)
    # a coin cut by the film's sides goes altogether
    n, lab, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 60).astype(np.uint8))
    for j in range(1, n):
        if st[j][4] < 30000 and (st[j][0] < 4 or st[j][0] + st[j][2] > 1076): p[..., 3][cv2.dilate((lab == j).astype(np.uint8), el(3)) > 0] = 0
    # the film cuts his widest wings off at its sides: there they end in a row of rounded feather tips instead of a straight line
    fy, fx = np.mgrid[:f.shape[0], :1080].astype(np.float32); tip = 8 + 62 * (1 - np.sqrt(np.clip(1 - ((fy % 92) / 46 - 1) ** 2, 0, 1)))
    p[..., 3] *= np.clip((np.minimum(fx, 1079 - fx) - tip) / 2 + .5, 0, 1); p[..., :3] *= p[..., 3:] / 255; p = cv2.warpAffine(p, M, (N, N), flags=cv2.INTER_AREA); p[..., :3] /= np.maximum(p[..., 3:] / 255, 1e-3); return np.clip(p, 0, 255).astype(np.uint8)
y1, x1 = np.mgrid[:N, :N]; r1 = np.hypot(x1 - C, y1 - CY)
def compose(p, turn=0.0, shine=None, low=30, wings=True):
    """he is over the rim from his chest up, and his arms and wings are over its sides; lower down the rim is in front of him"""
    dx = (x1 - C) / U; scal = 20 * (1 - np.sqrt(np.clip(1 - ((dx % 34) / 17 - 1) ** 2, 0, 1))); low_l, low_r = [np.clip((CY + (v - scal) * U - y1) / 3 + .5, 0, 1) for v in (238, 226)]
    side = np.clip((-dx - ARM - .10 * np.maximum(0, (y1 - CY) / U - 60)) / 3 + .5, 0, 1) * low_l
    if wings: side = np.maximum(side, np.clip((dx - 146) / 3 + .5, 0, 1) * low_r)
    keep = np.maximum(np.maximum(np.clip((CY + low * U - y1) / 3 + .5, 0, 1), side), np.clip((RI + 2 * U - r1) / 2 + .5, 0, 1))
    p = p.copy(); p[..., 3] = (p[..., 3] * keep).astype(np.uint8); a = p[..., 3]
    solid = cv2.morphologyEx((a > 90).astype(np.uint8) * 255, cv2.MORPH_OPEN, el(2)); fat = cv2.dilate(solid, el(int(6 * U)))
    # inside the glass the line under him stays within the rim
    body = np.dstack([np.full_like(a, c) for c in INK] + [cv2.GaussianBlur(fat, (0, 0), 1.0)])
    sh = np.roll(fat, (int(13 * U), int(9 * U)), (0, 1)); shade = np.dstack([np.full_like(a, c) for c in (30, 10, 20)] + [(sh * .42 * (r1 < R + 6 * U)).astype(np.uint8)])
    q = over(over(over(over(back(turn), ring(shine)), shade), body), p).astype(np.float32)
    q[..., 3] *= np.clip(np.minimum.reduce([x1, y1, N - 1 - x1, N - 1 - y1]) / 26.0, 0, 1)    # a coin that flies out of the picture fades, it is not cut
    return q.astype(np.uint8)
def still(f, **k): return compose(place(f, **{a: k.pop(a) for a in ('grow', 'lift', 'turn') if a in k}), **k)
def ease(points, i):
    k = np.clip(np.searchsorted([q[0] for q in points], i) - 1, 0, len(points) - 2); (t0, v0), (t1, v1) = points[k], points[k + 1]
    t = np.clip((i - t0) / (t1 - t0), 0, 1); return v0 + (v1 - v0) * t * t * (3 - 2 * t)
F, COLS = 384, 6
def sheet(name, frames):
    W = Image.new('RGBA', (COLS * F, -(-len(frames) // COLS) * F))
    for i, f in enumerate(frames): W.paste(Image.fromarray(f).resize((F, F), Image.LANCZOS), (i % COLS * F, i // COLS * F))
    W.save(f'{OUT}live/{name}.webp', quality=82, method=6)
if __name__ == '__main__':
    m, s = film('max'), film('smallwin'); rest = m[-1]
    r = Image.fromarray(still(rest, wings=False)); e = round(N * (1 - 512 / V) / 2); r.crop((e, e, N - e, N - e)).resize((512, 512), Image.LANCZOS).save(OUT + 'P.png')
    # the win: he ducks, bursts out with his hat in the air, laughs and beats his wings, catches his coin
    pick = [123, 123, 123] + [round(48 + i * 1.6) for i in range(9)] + [81 + i for i in range(19)] + [104, 108, 113, 118, 123]
    size = [(0, 1), (2, .9), (5, .98), (9, 1.02), (14, 1.08), (20, 1.05), (29, 1.08), (34, 1), (36, 1)]
    sheet('P', [still(m[f], grow=ease(size, i), lift=ease([(0, 0), (3, -34), (6, -30), (9, 0), (36, 0)], i), wings=f < 100, turn=i / 36 * 2 * np.pi, shine=-2.6 + i / 36 * 4 * np.pi if 3 < i < 33 else None) for i, f in enumerate(pick)])
    # landing and resting: a laugh and a coin toss
    pick2 = [42, 45] + [round(48 + i * 2) for i in range(29)] + [138, 143, 148, 153, 157]
    sheet('P2', [still(s[f], grow=ease([(0, 1), (3, .94), (7, 1.12), (13, 1.05), (20, 1.11), (28, 1.04), (35, 1)], i), lift=ease([(0, 0), (3, -8), (7, 16), (13, 0), (20, 14), (28, 0), (35, 0)], i), wings=False, turn=i / 36 * 2 * np.pi / 3, shine=-2.6 + i / 36 * 2 * np.pi) for i, f in enumerate(pick2)])
