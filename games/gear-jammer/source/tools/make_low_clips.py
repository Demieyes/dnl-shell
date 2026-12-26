"""Clips for the low symbols and the two wilds, drawn by code from their own pictures (free): python3 source/tools/make_low_clips.py
36 frames of 256 px, the symbol at 560 of 768 as tools/make-live-symbols.py lays them out. Each ends as it began."""
import cv2, math, numpy as np, os
from PIL import Image
K, S, F, N = 768, 560, 256, 36; OUT = 'assets/symbols/live/'; os.makedirs(OUT, exist_ok=True); rng = np.random.RandomState(7)
def load(p, size=S):
    im = Image.open(p).convert('RGBA'); im = im.resize((size, round(size * im.height / im.width)), Image.LANCZOS); o = Image.new('RGBA', (K, K)); o.alpha_composite(im, ((K - im.width) // 2, (K - im.height) // 2)); q = np.array(o).astype(np.float32); q[..., :3] *= q[..., 3:] / 255; return q
def warp(q, fn):
    """fn(x, y) of the picture shown at each place, all in 768 px"""
    y, x = np.mgrid[0:K, 0:K].astype(np.float32); mx, my = fn(x, y); return cv2.remap(q, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
def pose(q, rot=0, sx=1, sy=1, dx=0, dy=0, at=(384, 660), bend=0):
    """turned, squashed and moved about a point; bend leans the top over, the foot stays"""
    c, s = math.cos(rot), math.sin(rot)
    def fn(x, y):
        u, v = x - at[0] - dx, y - at[1] - dy; u, v = c * u + s * v, -s * u + c * v; v = v / sy; u = u / sx - bend * (np.maximum(0, -v) / 500) ** 2 * 100; return u + at[0], v + at[1]
    return warp(q, fn)
over = lambda a, b: b + a * (1 - b[..., 3:] / 255)
def glow(a, x, y, r, col, k):
    yy, xx = np.mgrid[0:K, 0:K]; g = np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1) ** 2 * k; o = a.copy(); o[..., :3] = np.minimum(255, o[..., :3] + g[..., None] * np.array(col)); o[..., 3] = np.maximum(o[..., 3], np.minimum(255, g * 255)); return o
def star(a, x, y, r, col=(255, 250, 220), k=1.):
    o = glow(a, x, y, r * .5, col, k); L = np.zeros((K, K), np.uint8)
    for t in (0, math.pi / 2): p = np.array([[x + math.cos(t) * r, y + math.sin(t) * r], [x - math.sin(t) * r * .07, y + math.cos(t) * r * .07], [x - math.cos(t) * r, y - math.sin(t) * r], [x + math.sin(t) * r * .07, y - math.cos(t) * r * .07]], np.int32); cv2.fillConvexPoly(L, p, 255, cv2.LINE_AA)
    m = cv2.GaussianBlur(L, (0, 0), 1.5).astype(np.float32)[..., None] / 255 * k; w = np.dstack([np.full((K, K), c, np.float32) for c in (*col, 255)]) * m; return over(o, w)
ease = lambda t: t * t * (3 - 2 * t)
bump = lambda t, a, b: math.sin(math.pi * min(1, max(0, (t - a) / (b - a))))
def save(name, frames, ms):
    o = Image.new('RGBA', (6 * F, 6 * F))
    for i, q in enumerate(frames):
        a = np.maximum(q[..., 3:], 1); r = np.dstack([q[..., :3] * 255 / a, q[..., 3:]]).clip(0, 255).astype(np.uint8); o.paste(Image.fromarray(r, 'RGBA').resize((F, F), Image.LANCZOS), (i % 6 * F, i // 6 * F))
    o.save(f'{OUT}{name}.webp', quality=86, method=5); print(name, ms)
T = [i / (N - 1) for i in range(N)]
# L1, the fuel can: jumps, tips forward and glugs, drops flying from its spout
q = load('assets/symbols/L1.png'); fr = []
for t in T:
    tip = -.38 * ease(min(1, max(0, (t - .16) / .16))) * (1 - ease(min(1, max(0, (t - .72) / .18)))); glug = .06 * math.sin(t * 40) * (abs(tip) > .3); sq = .16 * bump(t, 0, .14) + .14 * bump(t, .88, 1); hop = -70 * bump(t, .1, .34)
    f = pose(q, tip + glug, 1 + sq * .7, 1 - sq, 0, hop, (420, 655)); sx, sy = 384 - 235, 384 - 125
    for j in range(7):
        u = (t - .3 - j * .055) / .26
        if 0 < u < 1:
            x, y = 118 - 60 * u - 8 * (j % 3), 400 + 330 * u * u + 10 * (j % 2); r = int(17 * (1 - u * .5)); d = np.zeros((K, K, 4), np.float32); cv2.circle(d, (int(x), int(y)), r + 5, (40, 14, 4, 255), -1, cv2.LINE_AA); cv2.circle(d, (int(x), int(y)), r, (255, 176, 30, 255), -1, cv2.LINE_AA); cv2.circle(d, (int(x - r * .3), int(y - r * .35)), max(2, r // 3), (255, 244, 190, 255), -1, cv2.LINE_AA); f = over(d, f) if u < .12 else over(f, d)
    fr.append(f)
save('L1', fr, 1700)
# L2, the cone: crouches, springs, whips from side to side like rubber
q = load('assets/symbols/L2.png'); fr = []
for t in T:
    sq = .34 * bump(t, .02, .2) - .1 * bump(t, .2, .4) + .24 * bump(t, .42, .56); sway = math.sin((t - .5) * math.pi * 6) * 1.5 * max(0, 1 - (t - .5) / .46) * (t > .5)
    fr.append(pose(q, 0, 1 + sq * .55, 1 - sq, 0, -84 * bump(t, .19, .45), (384, 655), sway))
save('L2', fr, 1700)
# L3, the CB: buzzes, its button lights and the voice comes out in rings
q = load('assets/symbols/L3.png'); fr = []
for t in T:
    talk = 1 if .12 < t < .42 or .52 < t < .84 else 0; f = pose(q, -.12 * bump(t, 0, .9) + .035 * math.sin(t * 95) * talk, 1 + .05 * abs(math.sin(t * 40)) * talk, 1 - .05 * abs(math.sin(t * 40)) * talk, 0, -26 * bump(t, .05, .95), (384, 600)); r_ = np.zeros((K, K, 4), np.float32)
    for a in (.14, .22, .3, .54, .62, .7):
        u = (t - a) / .2
        if 0 < u < 1:
            L = np.zeros((K, K), np.uint8)
            for ang in (150, -30): cv2.ellipse(L, (330, 270), (int(190 + 170 * u),) * 2, 0, ang, ang + 60, 255, int(20 * (1 - u) + 5), cv2.LINE_AA)
            r_ = np.maximum(r_, np.dstack([L.astype(np.float32) / 255 * c * (1 - u) for c in (170, 255, 120, 255)]))
    f = over(r_, f)
    fr.append(glow(f, 352, 470, 90, (255, 90, 40), .9 * talk * (.6 + .4 * math.sin(t * 60))))
save('L3', fr, 1700)
# L4, the dice: swing on their string and knock together, fur flying
q = load('assets/symbols/L4.png'); L = q.copy(); R = q.copy(); yy, xx = np.mgrid[0:K, 0:K]; cut = 384 + 4 - np.maximum(0, yy - 330) * .02; top = np.hypot(xx - 384, yy - 150) < 48; mL = np.clip(cut - xx + .5, 0, 1); L *= np.where(top, 0, mL)[..., None]; R *= np.where(top, 0, 1 - mL)[..., None]; ball = q * top[..., None]; fr = []
for t in T:
    k = 1 - t; s = math.sin(t * math.pi * 5) * k; a = .5 * max(0, s) + .1 * s; b = -.5 * max(0, -s) + .1 * s; whole = .16 * math.sin(t * math.pi * 2.5) * k
    f = over(over(pose(R, b + whole, at=(384, 150)), pose(L, a + whole, at=(384, 150))), ball); hit = max(0, 1 - abs(s) * 5) * k * (t > .1); fr.append(star(f, 392, 470, 170 * hit + 1, k=min(1, hit * 1.2)) if hit > .1 else f)
save('L4', fr, 1800)
# L5, the glove: cranks the wrench three times, a spark at the jaw each time
q = load('assets/symbols/L5.png'); fr = []
for t in T:
    k = ease(min(1, t / .1)) * (1 - ease(min(1, max(0, (t - .84) / .16)))); w = (t * 3.4) % 1; a = (-.42 + .84 * (ease(w / .35) if w < .35 else 1 - ease((w - .35) / .65))) * k; f = pose(q, a, 1 + .1 * bump(w, .2, .5) * k, 1 + .1 * bump(w, .2, .5) * k, 0, 0, (384, 430)); h = bump(w, .28, .55) * k
    x, y = 610 - 384, 215 - 430; fr.append(star(f, 384 + x * math.cos(a) - y * math.sin(a), 430 + x * math.sin(a) + y * math.cos(a), 190 * h + 1, k=min(1, h * 1.3)) if h > .1 else f)
save('L5', fr, 1700)
# W and P: the hook swings hard on its plate and bites
plate = load('source/live/plate.png')
for name, grow, dy in (('W', .66, -58), ('P', .8, 0)):
    h = Image.open('source/live/hook.png').convert('RGBA'); f_ = min(512 * grow / h.width, 512 * grow / h.height); h = h.resize((round(h.width * f_), round(h.height * f_)), Image.LANCZOS); o = Image.new('RGBA', (512, 512)); o.alpha_composite(h, ((512 - h.width) // 2, (512 - h.height) // 2 + dy)); o.save('/tmp/hook512.png'); q = load('/tmp/hook512.png'); at = (384 - 90, 384 - 210 if name == 'P' else 384 - 235); fr = []
    for t in T:
        a = .55 * math.sin(t * math.pi * 4) * (1 - t) ** 1.1; hk = pose(q, a, 1 + .1 * bump(t, .3, .6), 1 + .1 * bump(t, .3, .6), 0, 0, at); sd = cv2.GaussianBlur(cv2.warpAffine(hk[..., 3], np.float32([[1, 0, 14], [0, 1, 31]]), (K, K)), (0, 0), 12) * .745; f = over(over(plate, np.dstack([sd * c / 255 for c in (10, 3, 0, 255)]).astype(np.float32)), hk); inside = plate[..., 3:] / 255; f = f * np.maximum(inside, 0); g = bump(t, .05, .32) + bump(t, .4, .7); sx = -200 + t * 1500
        yy_, xx_ = np.mgrid[0:K, 0:K]; sh = np.clip(1 - np.abs(xx_ + yy_ * .5 - 200 - sx) / 60, 0, 1) * .5; f[..., :3] = np.minimum(f[..., 3:], f[..., :3] + sh[..., None] * 210 * inside)
        fr.append(star(f, 505, 300 if name == 'W' else 350, 150 * g + 1, (255, 236, 150), min(1, g)) if g > .1 else f)
    save(name, fr, 1500)
