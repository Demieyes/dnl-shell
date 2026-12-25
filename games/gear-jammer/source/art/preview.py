"""A moving phone preview of the layout, made from the art alone (not the game). python3 preview.py [frame,frame,...]"""
import sys, math, random, subprocess, numpy as np, cv2
from PIL import Image, ImageFont, ImageDraw
W, H, FPS, HOR = 720, 1560, 30, 800
R = np.random.default_rng(4); random.seed(11)
def rgba(p): return np.array(Image.open(p).convert('RGBA'))
def fit(a, w, h=None): h = h or round(a.shape[0] * w / a.shape[1]); return cv2.resize(a, (max(1, round(w)), max(1, round(h))), interpolation=cv2.INTER_AREA if w < a.shape[1] else cv2.INTER_LINEAR)
def put(f, s, x, y, k=1.0, light=None):
    x, y = round(x), round(y); h, w = s.shape[:2]; a, b, c, d = max(0, x), max(0, y), min(f.shape[1], x + w), min(f.shape[0], y + h)
    if a >= c or b >= d: return
    q = s[b - y:d - y, a - x:c - x]; al = q[..., 3:].astype(np.float32) * (k / 255); f[b:d, a:c] = (f[b:d, a:c] * (1 - al) + q[..., :3] * al + .5).astype(np.uint8)
# --- scenery: the painting, squeezed so the verges show either side of the cab, horizon at HOR
def scene(p):
    a = np.array(Image.open(p).convert('RGB')); s = 1.56; M = np.float32([[s * .62, 0, W / 2 - 768 * s * .62], [0, s, HOR - 519 * s]])
    o = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); return o
DAY, NIGHT = scene('highway-day.png'), scene('highway-night.png'); SL = 768 / 355 * .62   # road half width per row below the horizon
yy, xx = np.mgrid[HOR + 6:H, 0:W].astype(np.float32); dy = yy - HOR; u = (xx - W / 2) / dy; z = 90000 / dy
T = 1024; fade = np.clip((dy - 25) / 120, 0, 1)
def wrap(t, fn, p=96): return fn(np.pad(t, p, mode='wrap'))[p:-p, p:-p]
def tex(blur):
    t = wrap(R.random((T, T), dtype=np.float32), lambda q: cv2.GaussianBlur(q, (0, 0), 1.2, sigmaY=5)); t = (t - t.mean()) / t.std() * 20
    b = np.zeros((T, T), np.float32)
    for _ in range(130): x, y = R.integers(T), R.integers(T); cv2.ellipse(b, (int(x), int(y)), (int(R.integers(6, 40)), int(R.integers(8, 34))), 0, 0, 360, float(R.choice([-34, 30, -24, 40])), -1)
    t = t + wrap(b, lambda q: cv2.GaussianBlur(q, (0, 0), 2))
    if blur: t = wrap(t, lambda q: cv2.blur(q, (1, blur))) * 1.15
    return np.clip(128 + t, 0, 255).astype(np.uint8)
TX = [tex(0), tex(30), tex(80)]
mx = ((u * 190 + 512) % T).astype(np.float32)
def ground(f, off, sp, night):
    my = ((z + off) % T).astype(np.float32); t = cv2.remap(TX[min(2, int(sp // 14))], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32) - 128
    m = 1 + t * fade / 128 * (1.0 if not night else 1.15); q = f[HOR + 6:].astype(np.float32) * m[..., None]
    zz = (z + off) % 340; long = 130 + min(110, sp * 3); on = np.clip(np.minimum(zz, long - zz) / 6, 0, 1)
    for lane in (-.46, .46): d = np.clip((.033 - np.abs(u / SL - lane)) * dy * SL, 0, 1) * on * np.clip((dy - 10) / 40, 0, 1); q += (np.array([255, 226, 150], np.float32) - q) * (d * .92)[..., None]
    f[HOR + 6:] = np.clip(q, 0, 255).astype(np.uint8)
P = rgba('props.png'); cut = lambda x0, y0, x1, y1: (lambda q: q[np.any(q[..., 3] > 20, 1)][:, np.any(q[..., 3] > 20, 0)])(P[y0:y1, x0:x1])
CACT, ROCK, POLE, ROO = cut(560, 505, 940, 1024), cut(1000, 640, 1536, 1024), cut(100, 510, 430, 1024), cut(60, 0, 470, 500)
ITEMS = [(CACT, -1.75, 0, 1.15), (ROCK, 1.55, 260, .75), (POLE, 1.95, 520, 1.9), (ROCK, -1.5, 700, .6), (CACT, 1.7, 1000, 1.0), (POLE, -2.0, 1240, 1.9)]; LOOP = 1500
def roadside(f, off, night):
    for s, X, z0, k in sorted(((s, X, (z0 - off) % LOOP + 95, k) for s, X, z0, k in ITEMS), key=lambda q: -q[2]):
        d = 90000 / z0; h = d * k; w = h * s.shape[1] / s.shape[0]
        if h < 8 or w > 1400: continue
        q = fit(s, w)
        if night: q = q.copy(); q[..., :3] = (q[..., :3] * np.array([.38, .42, .72])).astype(np.uint8)
        put(f, q, W / 2 + X * SL * d - w / 2, HOR + d - h)
# --- truck: trailer made taller by repeating a stretch of its rails, cab on its own so it can bounce
tr = rgba('truck.png'); a, b = 265, 485; n = b - a; bl = 24
top, bot = tr[:b].copy(), tr[a:]; ramp = np.linspace(0, 1, bl)[:, None, None]; mixd = (tr[b - bl:b] * (1 - ramp) + tr[a - bl:a] * ramp).astype(np.uint8)
trail = np.vstack([top[:-bl], mixd, bot])[:668 + n]; BW = 704; ks = BW / (997 - 27); trail = fit(trail[:, 27:997], BW); BX, BY = (W - BW) // 2, 205 - round(34 * ks)
ox, oy, ow, oh = BX + 42 * ks, BY + 100 * ks, 888 * ks, (530 + n) * ks; cw, ch = ow / 6, oh / 5
cab = tr[666:1534, 60:960]; CW = 570; cab = fit(cab, CW); CX, CY = (W - CW) // 2, BY + trail.shape[0] - 6; kc = CW / 900
hl = [(CX + (x - 60) * kc, (y - 666) * kc) for x, y in ((174, 1257), (249, 1257), (762, 1259), (837, 1259))]; st = [(CX + (x - 60) * kc, (y - 666) * kc) for x, y in ((158, 690), (862, 690))]
# --- symbols
sy = np.array(Image.open('../style-test/symbols.png').convert('RGB')).astype(np.int16); g = sy[..., 1] - np.maximum(sy[..., 0], sy[..., 2]); al = np.clip((150 - g) / 90, 0, 1); al[450:592, 880:1018] = 1
near = cv2.dilate((al < .9).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; sy[..., 1] -= np.where(near, np.maximum(g, 0), 0).astype(np.int16); SY = np.dstack([sy.clip(0, 255), al * 255]).astype(np.uint8)
box = {'H1': (40, 15, 385, 375), 'H3': (800, 15, 1110, 375), 'H4': (1145, 15, 1500, 375), 'L1': (70, 395, 350, 655), 'L2': (440, 395, 720, 655), 'L3': (810, 395, 1095, 655), 'L4': (1180, 395, 1465, 655), 'L5': (60, 700, 355, 965), 'W': (405, 670, 720, 1005), 'S': (770, 670, 1135, 1005)}
TINT = {'L1': (255, 120, 120), 'L2': (255, 178, 96), 'L3': (120, 240, 130), 'L4': (125, 205, 255), 'L5': (208, 140, 255)}
def sym(n):
    q = ROO if n == 'H2' else SY[box[n][1]:box[n][3], box[n][0]:box[n][2]].copy()
    if n in TINT: q[..., :3] = np.clip(q[..., :3] * np.array(TINT[n]) / 255 * 1.08, 0, 255)
    q = q[np.any(q[..., 3] > 60, 1)][:, np.any(q[..., 3] > 60, 0)]; f = min(ch * .92 / q.shape[0], cw * .98 / q.shape[1]); return fit(q, q.shape[1] * f)
S = {n: sym(n) for n in list(box) + ['H2']}; NAMES = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5']
fill = lambda: random.choice(NAMES)
grid = [[fill() for _ in range(5)] for _ in range(6)]; grid2 = [[fill() for _ in range(5)] for _ in range(6)]
for c, r in ((0, 1), (0, 3), (1, 2), (2, 0), (2, 4), (3, 2), (4, 1), (4, 3), (5, 2)): grid2[c][r] = 'H2'
grid2[3][4] = 'S'
def after(gr, n):  # the winners go, the rest fall, new ones drop in: returns new grid and where each came from
    out, src = [], []
    for col in gr: keep = [(s, i) for i, s in enumerate(col) if s != n]; m = 5 - len(keep); out.append([fill() for _ in range(m)] + [s for s, _ in keep]); src.append([i - m for i in range(m)] + [i for _, i in keep])
    return out, src
g3, s3 = after(grid2, 'H2')
for c, r in ((0, 0), (0, 4), (1, 3), (2, 1), (3, 0), (3, 3), (4, 4), (5, 1)): g3[c][r] = 'L4'
g4, s4 = after(g3, 'L4')
for c, r in ((0, 2), (1, 0), (1, 4), (2, 3), (3, 1), (4, 0), (4, 2), (5, 4)): g4[c][r] = 'H1'
g5, s5 = after(g4, 'H1')
out = lambda t: 1 - (1 - min(1, max(0, t))) ** 3
def cells(lay, c, r, n, ry, k=1.0, br=0):
    q = S[n]; q = fit(q, q.shape[1] * k) if k != 1 else q
    if br: q = q.copy(); q[..., :3] = np.clip(q[..., :3].astype(int) + br, 0, 255)
    put(lay, q, ox + (c + .5) * cw - q.shape[1] / 2 - BX, oy + (ry + .5) * ch - q.shape[0] / 2 - BY)
def board(t):
    lay = trail[..., :3].copy(); y0, y1 = round(oy - BY), round(oy - BY + oh); clean = lay.copy()
    def rest(gr, skip=None):
        for c in range(6):
            for r in range(5):
                if gr[c][r] != skip: cells(lay, c, r, gr[c][r], r)
    def tumble(gr, n, nx, src, s):  # s: seconds since the winners lit up
        if s < .75:
            rest(gr, n); k = 1 + .13 * math.sin(min(1, s / .5) * math.pi * 2) ** 2; pop = max(0, (s - .55) / .2)
            for c in range(6):
                for r in range(5):
                    if gr[c][r] == n: cells(lay, c, r, n, r, k * (1 - pop) + .02, 45)
        else:
            for c in range(6):
                for r in range(5): e = out((s - .75 - c * .03) / .32); cells(lay, c, r, nx[c][r], src[c][r] + (r - src[c][r]) * e)
    if t < 2.4: rest(grid)
    elif t < 3.7:
        for c in range(6):
            for r in range(5):
                a = (t - 2.4 - c * .05 - (4 - r) * .025) / .3; b_ = (t - 2.75 - c * .07 - (4 - r) * .03) / .34
                if a < 1: cells(lay, c, r, grid[c][r], r + 6 * max(0, a) ** 2)
                if b_ > 0: cells(lay, c, r, grid2[c][r], r - 6 * (1 - min(1, b_)) ** 1.6)
    elif t < 5.3: tumble(grid2, 'H2', g3, s3, t - 3.9) if t > 3.9 else rest(grid2)
    elif t < 6.8: tumble(g3, 'L4', g4, s4, t - 5.5) if t > 5.5 else rest(g3)
    elif t < 8.3: tumble(g4, 'H1', g5, s5, t - 7.0) if t > 7.0 else rest(g4)
    else: rest(g5)
    lay[:y0] = clean[:y0]; lay[y1:] = clean[y1:]; return lay
# --- words and buttons
FONT = '/tmp/fxh/rye.ttf'
def word(s, px, top=(255, 246, 190), low=(255, 140, 20)):
    f = ImageFont.truetype(FONT, px); w = int(f.getlength(s)) + 40; h = int(px * 1.35) + 30; m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((20, 12), s, 255, f); o = Image.new('L', (w, h)); ImageDraw.Draw(o).text((20, 12), s, 255, f, stroke_width=max(3, px // 14), stroke_fill=255)
    g = np.linspace(0, 1, h)[:, None, None]; col = np.array(top) * (1 - g) + np.array(low) * g; mm = np.array(m)[..., None] / 255.; return np.dstack([(col * mm + np.array([40, 8, 4]) * (1 - mm)).astype(np.uint8), np.array(o)])
GEARS = {'x1': word('x1', 60), 'x2': word('x2', 60), 'x3': word('x3', 60), 'x5': word('x5', 60)}; BIG = {k: word(k, 250) for k in ('x2', 'x3', 'x5')}; NH = word('NIGHT HAUL', 104, (225, 245, 255), (90, 160, 255))
LOGO = rgba('logo.png'); LOGO = fit(LOGO[26:1003, 36:1494], 258)
def hud():
    im = Image.new('RGBA', (W * 2, 300 * 2)); d = ImageDraw.Draw(im)
    d.rectangle((0, 420, W * 2, 600), fill=(18, 8, 12, 225))
    def disc(x, y, r, c, e): d.ellipse((2 * x - 2 * r, 2 * y - 2 * r, 2 * x + 2 * r, 2 * y + 2 * r), fill=c, outline=e, width=7)
    disc(360, 118, 74, (176, 18, 26, 255), (240, 240, 245, 255)); d.arc((2 * 360 - 72, 2 * 118 - 72, 2 * 360 + 72, 2 * 118 + 72), -60, 210, fill=(255, 246, 225, 255), width=17); d.polygon([(2 * 360 + 6, 2 * 118 - 92), (2 * 360 + 70, 2 * 118 - 62), (2 * 360 + 14, 2 * 118 - 20)], fill=(255, 246, 225, 255))
    for x, t in ((236, 'A'), (484, '»')): disc(x, 134, 38, (28, 14, 20, 235), (200, 205, 215, 255)); d.text((2 * x, 2 * 134), t, (255, 236, 190, 255), ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 50), anchor='mm')
    disc(62, 134, 38, (28, 14, 20, 235), (200, 205, 215, 255)); [d.rounded_rectangle((2 * 62 - 34, 268 + o - 4, 2 * 62 + 34, 268 + o + 4), 4, fill=(255, 236, 190, 255)) for o in (-20, 0, 20)]
    d.rounded_rectangle((2 * 578, 2 * 96, 2 * 702, 2 * 172), 30, fill=(255, 176, 30, 255), outline=(255, 244, 210, 255), width=6); d.text((2 * 640, 2 * 134), 'BONUS', (70, 20, 5, 255), ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 46), anchor='mm')
    f1, f2 = (ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', k) for k in (28, 42))
    for x, a, b in ((60, 'BALANCE', '$1,000.00'), (590, 'BET', '$1.00'), (1140, 'WIN', '$0.00')): d.text((x, 452), a, (255, 190, 70, 255), f1); d.text((x, 492), b, (255, 255, 255, 255), f2)
    return np.array(im.resize((W, 300), Image.LANCZOS))
HUD = hud()
_s = np.zeros((130, CW + 60), np.uint8); cv2.ellipse(_s, (CW // 2 + 30, 62), (CW // 2 - 14, 26), 0, 0, 360, 190, -1); SHADE = np.dstack([np.zeros((130, CW + 60, 3), np.uint8), cv2.GaussianBlur(_s, (0, 0), 12)])
def glow(f, x, y, r, col, k):
    x, y, r = int(x), int(y), int(r); a, b, c, d = max(0, x - r), max(0, y - r), min(W, x + r), min(H, y + r)
    if a >= c or b >= d: return
    Y, X = np.ogrid[b:d, a:c]; q = np.clip(1 - np.sqrt((X - x) ** 2 + (Y - y) ** 2) / r, 0, 1) ** 2 * k; f[b:d, a:c] = np.clip(f[b:d, a:c] + q[..., None] * np.array(col), 0, 255).astype(np.uint8)
puffs, flames, lines = [], [], []; STEPS = [(3.95, 'x2', 16), (5.55, 'x3', 24), (7.05, 'x5', 34)]; NT = 9.0; END = 13.5
def smooth(t, a, b): v = min(1, max(0, (t - a) / (b - a))); return v * v * (3 - 2 * v)
def run(frames=None):
    pipe = None if frames else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', 'preview.mp4'], stdin=subprocess.PIPE)
    off, sp = 0., 8.
    for i in range(int(END * FPS)):
        t = i / FPS; goal = 8 if t < 2.4 else 10
        for a_, _, v in STEPS:
            if t >= a_: goal = v
        if t > 8.4: goal = 14
        if t > NT + .6: goal = 26
        sp += (goal - sp) * .09; off += sp
        n = smooth(t, NT - .1, NT + .35); night = n > .5
        for p in puffs: p[0] += p[3]; p[1] += p[4] - sp * .03; p[2] += 1.1; p[5] -= .03
        puffs[:] = [p for p in puffs if p[5] > 0]
        for x, y in st:
            if random.random() < .35 + sp / 60: puffs.append([x + (-14 if x < W / 2 else 14), CY + y + 6, 9, random.uniform(-1, 1) + (-2.4 if x < W / 2 else 2.4), random.uniform(-.2, 1.2), .8])
        if random.random() < sp / 40: d_ = random.uniform(0, 6.283); lines.append([d_, 90, random.uniform(.7, 1.3)])
        for l in lines: l[1] *= 1 + sp / 180
        lines[:] = [l for l in lines if l[1] < 1500]
        if frames and i not in frames: continue
        f = DAY.copy() if n == 0 else NIGHT.copy() if n == 1 else cv2.addWeighted(DAY, 1 - n, NIGHT, n, 0)
        ground(f, off, sp, night); roadside(f, off, night)
        for d_, r_, k in lines:
            c_, s_ = math.cos(d_), math.sin(d_); p = lambda q: (int(W / 2 + c_ * q), int(HOR + s_ * q)); cv2.line(f, p(r_), p(r_ * (1 + .05 + sp / 500)), (255, 240, 205) if not night else (190, 215, 255), 2 if r_ > 500 else 1, cv2.LINE_AA)
        for x, y, r, *_, k in puffs: ov = f.copy(); cv2.circle(ov, (int(x), int(y)), int(r), (238, 220, 205) if not night else (120, 125, 175), -1, cv2.LINE_AA); q = np.s_[max(0, int(y - r) - 2):int(y + r) + 3, max(0, int(x - r) - 2):int(x + r) + 3]; f[q] = cv2.addWeighted(ov[q], .5 * k, f[q], 1 - .5 * k, 0)
        bob = math.sin(t * 13) * (1.2 + sp * .06) + math.sin(t * 31) * sp * .035; roll = math.sin(t * 9) * sp * .012
        put(f, SHADE, CX - 30, CY + cab.shape[0] - 62)
        cb = cv2.warpAffine(cab, cv2.getRotationMatrix2D((CW / 2, cab.shape[0]), roll, 1), (CW, cab.shape[0]), flags=cv2.INTER_LINEAR)
        if n: cb = cb.copy(); cb[..., :3] = (cb[..., :3] * (1 - n * np.array([.36, .34, .1]))).astype(np.uint8)
        put(f, cb, CX, CY + bob)
        k = .35 + .65 * n
        for x, y in hl: glow(f, x, CY + y + bob, 60 + 130 * n, (120, 100, 55), k)
        if n:
            for x, y in st:
                w_ = -1 if x < W / 2 else 1
                for q in range(16): e = (t * 3.2 + q / 16) % 1; j = math.sin(t * 31 + q * 2.1); glow(f, x + w_ * (8 + e * 118), CY + y + 22 + j * 9 * e - e * 8 + bob, 40 * (1 - e) ** .7 + 10, (255, 170 - 110 * e, 70 - 60 * e), n * (1 - e * .45))
        br = board(t); lift = math.sin(t * 6.5) * .8 + math.sin(t * 13) * sp * .02
        if n: br = (br * (1 - n * np.array([.16, .14, .03]))).astype(np.uint8)
        put(f, np.dstack([br, trail[..., 3]]), BX, BY + lift)
        put(f, LOGO, (W - LOGO.shape[1]) / 2, 8 + math.sin(t * 1.7) * 2)
        cur = 'x1'; since = 9
        for a_, g_, _ in STEPS:
            if t >= a_ + .55: cur, since = g_, t - a_ - .55
        if since < .75 and t < 8.4:
            v = smooth(since, 0, .08) * (1 - smooth(since, .55, .75)); q = np.s_[round(oy):round(oy + oh), round(ox):round(ox + ow)]; f[q] = (f[q] * (1 - .55 * v)).astype(np.uint8); b_ = BIG[cur]; z_ = 1.9 - .9 * out(since / .16); b_ = fit(b_, b_.shape[1] * z_); j = max(0, .25 - since) * 40; put(f, b_, W / 2 - b_.shape[1] / 2 + math.sin(t * 90) * j, oy + oh / 2 - b_.shape[0] / 2, v)
        if t > 8.4 and t < NT: cur = 'x5'
        if t >= NT: cur = 'x1'
        tag = GEARS[cur]; cv2.rectangle(f, (14, 118), (138, 186), (24, 10, 14), -1, cv2.LINE_AA); cv2.rectangle(f, (14, 118), (138, 186), (214, 218, 228), 3, cv2.LINE_AA); put(f, tag, 76 - tag.shape[1] / 2, 152 - tag.shape[0] / 2 + 2)
        put(f, HUD, 0, H - 300)
        if NT - .1 < t < NT + 2.2: v = smooth(t, NT + .1, NT + .3) * (1 - smooth(t, NT + 1.8, NT + 2.2)); q = np.s_[round(oy):round(oy + oh), round(ox):round(ox + ow)]; f[q] = (f[q] * (1 - .6 * v)).astype(np.uint8); w_ = min(1, 640 / NH.shape[1]); z_ = w_ * (1.7 - .7 * out((t - NT - .1) / .25)); b_ = fit(NH, NH.shape[1] * z_); put(f, b_, W / 2 - b_.shape[1] / 2, oy + oh / 2 - b_.shape[0] / 2, v)
        if frames: Image.fromarray(f).save(f'/tmp/fxh/pv{i}.png')
        else: pipe.stdin.write(f.tobytes())
    if pipe: pipe.stdin.close(); pipe.wait()
run([int(q) for q in sys.argv[1].split(',')] if len(sys.argv) > 1 else None)
