"""Depth for the symbols and the board (Dylan, 25 Dec 2026: "symbols need some depth"). The last step, after make_assets.py and make_low_clips.py:
    python3 source/tools/make_depth.py take     make_assets.py and make_low_clips.py have just run: keep their flat pictures in source/flat, then deepen
                                                (take all: the clips of H1-H4, S and R are new too, from tools/make-live-symbols.py)
    python3 source/tools/make_depth.py          deepen again from source/flat
Every symbol, in the still and in each frame of its clip, gets a thick dark side below it, a lit upper edge, a shaded lower one and
a real shadow; the board behind becomes rows of steel pockets that they sit in, light enough for a shadow to show."""
import cv2, os, shutil, sys, numpy as np
from PIL import Image
A, FLAT = 'assets/symbols/', 'source/flat/'
NAMES = ('H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'S', 'W', 'P', 'R')
if sys.argv[1:2] == ['take']:
    os.makedirs(FLAT + 'live', exist_ok=True)
    for n in NAMES: 
        shutil.copy(f'{A}{n}.png', FLAT)
        if n[0] in 'LWP' or sys.argv[2:] == ['all']: shutil.copy(f'{A}live/{n}.webp', FLAT + 'live/')


def move(m, dx, dy): return cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), m.shape[1::-1], flags=cv2.INTER_LINEAR)


def deepen(q, u, plate=False, fire=False, clip=False):
    """q: RGBA floats 0..255; u: pixels here to one of the 512 still"""
    rgb, a = q[..., :3], q[..., 3] / 255
    body = np.clip((a - .62) / .22, 0, 1)  # the drawing without the soft shadow it was cut with
    if fire:  # flames are light, not a thing: no side, no edge, no shadow
        r_, g_, b_ = (rgb[..., i] for i in range(3)); hot = ((r_ > 150) & (r_ - b_ > 85) & (r_ > g_)).astype(np.float32); hot = np.clip(cv2.GaussianBlur(cv2.dilate(hot, np.ones((5, 5), np.uint8)), (0, 0), 1.5) * 1.6, 0, 1); body = body * (1 - hot)
    if clip:  # nor have thin rays and specks
        k = np.ones((7, 7), np.uint8); core = cv2.dilate(cv2.morphologyEx((body > .5).astype(np.uint8), cv2.MORPH_OPEN, k), k).astype(np.float32); m_, lab, st, _ = cv2.connectedComponentsWithStats((core > 0).astype(np.uint8))
        if m_ > 1: core = core * np.isin(lab, [j for j in range(1, m_) if st[j, 4] > st[1:, 4].max() * .06])
        body = body * core
    pad = lambda s: max(.35, s * u)
    # a rounded height over the body: its slope is what the light catches
    solid = (body > .5).astype(np.uint8); d = cv2.distanceTransform(solid, cv2.DIST_L2, 5); R = 30 * u
    h = np.sqrt(np.clip(1 - (1 - np.clip(d / R, 0, 1)) ** 2, 0, 1)); h = cv2.GaussianBlur(h, (0, 0), pad(3))
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) * R / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) * R / 8
    lit = -(gx * .5 + gy * .87) * -1  # rising towards the lower right faces the light at the upper left
    up, down = np.clip(lit, 0, 1), np.clip(-lit, 0, 1)
    ys = np.linspace(0, 1, q.shape[0], dtype=np.float32)[:, None]
    c = rgb * (1 - .55 * down[..., None]) * (1.06 - .16 * ys[..., None])
    c = c + (255 - c) * (.5 * up[..., None] * np.array([1, .97, .88]))
    if plate:  # its face is sunk inside a raised rim: the rim's shadow falls in from above, the far side of the well catches light
        rise = np.clip(1 - np.abs(d - 22 * u) / (15 * u), 0, 1); c = c * (1 + .28 * (rise * (1 - 2 * ys)))[..., None]
        yy, xx = np.mgrid[0:q.shape[0], 0:q.shape[1]].astype(np.float32); inside = np.where(body > .5); y0, y1, x0 = inside[0].min(initial=0), inside[0].max(initial=1), inside[1].min(initial=0)
        fall = np.clip(1 - (yy - y0 - 38 * u) / (70 * u), 0, 1) ** 1.6 * (d > 36 * u) + .6 * np.clip(1 - (xx - x0 - 38 * u) / (46 * u), 0, 1) ** 1.6 * (d > 36 * u)
        c = c * (1 - .5 * np.clip(fall, 0, 1))[..., None]; glow = np.clip(1 - (y1 - yy - 38 * u) / (60 * u), 0, 1) ** 2 * (d > 36 * u); c = c + (255 - c) * (.14 * glow)[..., None]
    # the outline stays an outline: where the drawing is nearly black the light only grazes it
    dark = np.clip(rgb.max(2) / 90, .25, 1)[..., None]; c = rgb * (1 - dark) + c * dark
    # the side: the body again, darker, stepped down and to the right under itself
    n, deep = max(2, round(19 * u * 1.5)), 19 * u
    side = np.zeros_like(body); tone = np.zeros_like(rgb); own = cv2.GaussianBlur(rgb * body[..., None], (0, 0), pad(9)) / np.maximum(cv2.GaussianBlur(body, (0, 0), pad(9)), .05)[..., None]
    for i in range(n, 0, -1):
        k = i / n; m = move(body, deep * .32 * k, deep * k); t = move(own, deep * .32 * k, deep * k) * (.62 - .34 * k); side_new = np.maximum(side, m)
        tone = tone * (1 - m[..., None]) + t * m[..., None]; side = side_new
    # the shadow on the plate behind: a tight one and a long soft one
    s = np.maximum(cv2.GaussianBlur(move(body, 8 * u, 24 * u), (0, 0), pad(7)) * .62, cv2.GaussianBlur(move(body, 15 * u, 38 * u), (0, 0), pad(17)) * .55)
    H, W = s.shape; ex = np.minimum(np.arange(W), W - 1 - np.arange(W)) / (16 * u); ey = np.minimum(np.arange(H), H - 1 - np.arange(H)) / (16 * u); s = s * np.clip(np.minimum(ex[None], ey[:, None]), 0, 1)
    # light that is not the drawing (sparks, rings, flames in the clips) stays as it was, on top
    loose = np.clip(a - body, 0, 1) * np.clip((rgb.max(2) - 70) / 60, 0, 1)
    out, al = tone * side[..., None], s + side * (1 - s)
    out = out + c * body[..., None] - out * body[..., None]; al = np.maximum(al, body)
    out = out * (1 - loose[..., None]) + rgb * loose[..., None]; al = np.maximum(loose, al * (1 - loose) + a * loose)
    return np.dstack([out / np.maximum(al, 1e-3)[..., None], al * 255]).clip(0, 255).astype(np.uint8)


arr = lambda p: np.array(Image.open(p).convert('RGBA')).astype(np.float32)
for n in NAMES:
    q = arr(f'{FLAT}{n}.png'); u = q.shape[0] / 512; Image.fromarray(deepen(q, u, n in 'WPR'), 'RGBA').save(f'{A}{n}.png')
    s = arr(f'{FLAT}live/{n}.webp'); o = np.zeros(s.shape, np.uint8)
    for y in range(0, s.shape[0], 256):
        for x in range(0, s.shape[1], 256): o[y:y + 256, x:x + 256] = deepen(s[y:y + 256, x:x + 256], 256 * 560 / 768 / 512, n in 'WPR', n in ('H3', 'H4'), n in ('H1', 'H2', 'H3', 'H4', 'S'))
    Image.fromarray(o, 'RGBA').save(f'{A}live/{n}.webp', quality=86, method=5); print(n, os.path.getsize(f'{A}live/{n}.webp') // 1024, 'KB')
for n in NAMES[:-1]:  # smeared for the turning reels, as in make_assets.py
    q = np.array(Image.open(f'{A}{n}.png').convert('RGBA').resize((192, 192), Image.LANCZOS)).astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.copyMakeBorder(q, 24, 24, 0, 0, cv2.BORDER_CONSTANT); q = cv2.blur(q, (1, 43)); al = q[..., 3:]
    q[..., :3] = np.where(al > 1, q[..., :3] * 255 / np.maximum(al, 1), 0); Image.fromarray(q.clip(0, 255).astype(np.uint8), 'RGBA').save(f'{A}blur/{n}.webp', quality=88, method=6)

# the blank of Pedal Down is an empty pocket with a bolt in it (its own plate drew a second edge inside the pocket's)
b = np.zeros((512, 512, 4), np.float32); yy, xx = np.mgrid[0:512, 0:512].astype(np.float32); d = np.hypot(xx - 256, yy - 256); m = np.clip(34 - d, 0, 1)
b[..., :3] = np.array([92, 106, 144]) * (1.25 - .75 * np.clip((xx + yy - 460) / 104, 0, 1))[..., None]; slot = (np.abs((xx - 256) * .5 + (yy - 256) * .87) < 5) & (d < 27); b[slot, :3] = (26, 30, 48); b[..., 3] = np.maximum(m * 200, np.clip(1 - np.abs(np.hypot(xx - 260, yy - 263) - 30) / 14, 0, 1) * 120 * (d > 33)); b[d > 34, :3] = (8, 10, 20)
x = Image.fromarray(b.clip(0, 255).astype(np.uint8), 'RGBA'); x.save(f'{A}X.png'); x.resize((192, 192), Image.LANCZOS).save(f'{A}blur/X.webp', quality=88)

# ---- the board: 6 x 5 pockets pressed into dark steel
K, W, H = 300, 1800, 1500
yy, xx = np.mgrid[0:K, 0:K].astype(np.float32); cx, cy = np.abs(xx - K / 2 + .5), np.abs(yy - K / 2 + .5)
r, half = 34, K / 2 - 9; far = np.hypot(np.maximum(cx - half + r, 0), np.maximum(cy - half + r, 0)) + np.minimum(np.maximum(cx - half + r, cy - half + r), 0) - r  # < 0 inside
inside = np.clip(.5 - far, 0, 1); deep = -far
floor = np.array([58, 70, 104], np.float32)[None, None] * (1.12 - .42 * (yy / K))[..., None] * (1.12 - .3 * np.clip(np.hypot(xx - K * .5, yy - K * .42) / (K * .62), 0, 1.3))[..., None]
rng = np.random.RandomState(3); grain = cv2.GaussianBlur(rng.normal(0, 1, (K, K)).astype(np.float32), (0, 0), sigmaX=14, sigmaY=.7); floor *= (1 + grain / grain.std() * .022)[..., None]  # brushed
top, left = np.clip(1 - (yy - 9) / 62, 0, 1) ** 1.7, np.clip(1 - (xx - 9) / 40, 0, 1) ** 1.8; right = np.clip(1 - (K - 9 - xx) / 26, 0, 1) ** 2
floor *= (1 - .68 * top)[..., None] * (1 - .42 * left)[..., None] * (1 - .25 * right)[..., None]  # the wall's own shadow falls in from above
lip = np.exp(-((deep - 3) / 2.6) ** 2) * np.clip((yy / K - .55) * 3, 0, 1); floor += lip[..., None] * np.array([92, 112, 150])  # the lower lip catches the light
rim = np.array([24, 28, 48], np.float32)[None, None] * np.ones((K, K, 1), np.float32); edge = np.exp(-((far - 2.5) / 2) ** 2); rim += (edge * np.clip((.5 - yy / K) * 2, 0, 1))[..., None] * -14 + (edge * np.clip((yy / K - .5) * 2, 0, 1))[..., None] * np.array([46, 54, 80])
cell = rim * (1 - inside[..., None]) + floor * inside[..., None]
board = np.tile(cell, (5, 6, 1)); Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
board *= (1 - .55 * np.clip(1 - Y / 95, 0, 1) ** 1.6)[..., None] * (1 - .4 * np.clip(1 - X / 60, 0, 1) ** 1.6)[..., None] * (1 - .4 * np.clip(1 - (W - X) / 60, 0, 1) ** 1.6)[..., None]  # and the trailer's frame throws its own
Image.fromarray(board.clip(0, 255).astype(np.uint8), 'RGB').convert('RGBA').save('assets/frame/backing.png'); print('board', W, H)
