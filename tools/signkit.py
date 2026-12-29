"""signkit: the title screen's three labels as painted things from the game's world, made in code (no generator, no credits).

The studio polish check wants game.titleScreen.signs: a board for "WIN UP TO ...x" (ui/sign-max.webp) and a tag for each
intro film's name (ui/tag-1.webp, ui/tag-2.webp), not outlined pills (Dylan, 28 Dec 2026: "generic"). Cauldron Queen's are
painted by her own script; this is the shared way for the other games: a wooden board on two ropes and smaller boards on
twine, in one of two looks, with the game's own lettering put on by the game's script:

    flat      flat tones and a thick dark outline, for cartoon art (Hot Mess)
    painted   shaded wood with grain and a soft lit edge, for painted art (Wicker Husband)

A game's source/tools/make_signs.py draws its words, calls board()/tag() and saves with save(). Sizes follow Cauldron
Queen's, which the title screen is laid out for: the board 1100 wide with its ropes running to the top edge, a tag 760 wide.
"""
import math
import random

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

Q = 2  # drawn at twice the size and brought down
TITAN = '/home/claude/fonts/TitanOne.ttf'
INK = (40, 12, 10)
WOODS = {
    'flat': dict(ink=INK, tones=[(214, 138, 66), (190, 112, 48), (160, 86, 34)], grain=(120, 58, 22), lit=(244, 178, 100), rope=[(226, 186, 120), (176, 128, 70)]),
    'painted': dict(ink=(34, 16, 8), tones=[(214, 142, 70), (176, 104, 44), (124, 66, 24)], grain=(84, 40, 14), lit=(255, 214, 140), rope=[(232, 196, 132), (160, 112, 58)]),
}
ball = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))


def _noise(h, w, sx, sy, seed, octaves=4):
    r = np.random.default_rng(seed)
    out, amp = np.zeros((h, w), np.float32), 1.0
    for _ in range(octaves):
        g = r.random((max(2, int(h / sy) + 3), max(2, int(w / sx) + 3))).astype(np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        amp *= 0.5
        sx, sy = max(2, sx / 2), max(2, sy / 2)
    return (out - out.min()) / max(1e-6, float(np.ptp(out)))


def _put(canvas, rgb, mask):
    """lay a colour (or a picture of colours) on the canvas through a 0..1 mask"""
    k = np.clip(mask, 0, 1)[..., None]
    canvas[..., :3] = canvas[..., :3] * (1 - k) + np.asarray(rgb, np.float32) * k
    canvas[..., 3:] = canvas[..., 3:] + k * (1 - canvas[..., 3:])


def _rope(canvas, a, b, wide, look):
    w = WOODS[look]
    h, wd = canvas.shape[:2]
    line = lambda k: (lambda m: (cv2.line(m, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), 255, max(1, int(k)), cv2.LINE_AA), m.astype(np.float32) / 255)[1])(np.zeros((h, wd), np.uint8))
    _put(canvas, w['ink'], line(wide + 7 * Q))
    _put(canvas, w['rope'][0], line(wide))
    twist = np.zeros((h, wd), np.uint8)
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    for s in np.arange(0, length, wide * 0.8):
        t = s / length
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        cv2.line(twist, (int(x - wide * 0.6), int(y + wide * 0.4)), (int(x + wide * 0.6), int(y - wide * 0.4)), 255, max(1, int(wide * 0.22)), cv2.LINE_AA)
    _put(canvas, w['rope'][1], twist.astype(np.float32) / 255 * line(wide))


def plank(W, H, box, look, seed=1, ropes=(), rope_wide=13, holes=True):
    """A canvas W x H (final pixels) with a wooden board in box (x0, y0, x1, y1) hung on ropes that run from the top edge at
    the given x places down into the board. Returns a float RGBA array at Q times the size, to draw on and then save()."""
    w = WOODS[look]
    h, wd = H * Q, W * Q
    c = np.zeros((h, wd, 4), np.float32)
    x0, y0, x1, y1 = [v * Q for v in box]
    for x in ropes:
        _rope(c, (x * Q + (6 if x < W / 2 else -6) * Q, 0), (x * Q, y0 + 26 * Q), rope_wide * Q, look)
    r = random.Random(seed)
    # the board's outline wanders a little, so it reads as sawn wood and not as a box
    pts = []
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        n = max(3, int(math.hypot(bx - ax, by - ay) / (70 * Q)))
        for i in range(n):
            t = i / n
            wob = 0 if i == 0 else r.uniform(-3, 3) * Q
            nx, ny = (by - ay), -(bx - ax)
            ln = math.hypot(nx, ny)
            pts.append((ax + (bx - ax) * t + nx / ln * wob, ay + (by - ay) * t + ny / ln * wob))
    m8 = np.zeros((h, wd), np.uint8)
    cv2.fillPoly(m8, [np.round(np.array(pts)).astype(np.int32)], 255, cv2.LINE_AA)
    m8 = cv2.GaussianBlur(m8, (0, 0), 5 * Q)
    m8 = ((m8 > 127) * 255).astype(np.uint8)  # rounded corners
    m = cv2.GaussianBlur(m8, (0, 0), 0.7 * Q).astype(np.float32) / 255
    outline = cv2.GaussianBlur(cv2.dilate(m8, ball(6 * Q)), (0, 0), 0.7 * Q).astype(np.float32) / 255
    yy, xx = np.mgrid[:h, :wd].astype(np.float32)
    if look == 'painted':
        shadow = cv2.GaussianBlur(np.roll(outline, (10 * Q, 4 * Q), (0, 1)), (0, 0), 7 * Q)
        _put(c, (16, 8, 6), shadow * 0.55)
    _put(c, w['ink'], outline)
    mid = (y0 + y1) / 2 + 6 * Q
    if look == 'flat':
        wood = np.zeros((h, wd, 3), np.float32) + np.asarray(w['tones'][0], np.float32)
        wood[yy > mid] = w['tones'][1]
        wood[yy > y1 - 16 * Q] = w['tones'][2]
        _put(c, wood, m)
        g = np.zeros((h, wd), np.uint8)
        for _ in range(int((x1 - x0) / (46 * Q))):
            gx, gy, gl = r.uniform(x0 + 30 * Q, x1 - 90 * Q), r.uniform(y0 + 18 * Q, y1 - 18 * Q), r.uniform(40, 130) * Q
            cv2.line(g, (int(gx), int(gy)), (int(gx + gl), int(gy + r.uniform(-3, 3) * Q)), 255, 3 * Q, cv2.LINE_AA)
        _put(c, w['grain'], g.astype(np.float32) / 255 * m * 0.55)
        top = np.zeros((h, wd), np.uint8)
        cv2.line(top, (int(x0 + 22 * Q), int(y0 + 10 * Q)), (int(x1 - 22 * Q), int(y0 + 10 * Q)), 255, 5 * Q, cv2.LINE_AA)
        _put(c, w['lit'], top.astype(np.float32) / 255 * m)
        seam = np.zeros((h, wd), np.uint8)
        cv2.line(seam, (int(x0), int(mid)), (int(x1), int(mid)), 255, 3 * Q, cv2.LINE_AA)
        _put(c, w['ink'], seam.astype(np.float32) / 255 * m * 0.7)
    else:
        bend = _noise(h, wd, 700 * Q, 150 * Q, seed + 5, 3) * 150 * Q
        ring = 0.5 + 0.5 * np.sin((yy + bend) / (8.5 * Q) + 2.4 * _noise(h, wd, 420 * Q, 30 * Q, seed + 6))
        fine = _noise(h, wd, 260 * Q, 5 * Q, seed + 7, 3)
        tone = np.clip(0.26 + 0.3 * ring + 0.44 * fine - 0.1, 0, 0.999)
        stops = np.array([w['grain'], w['tones'][2], w['tones'][1], w['tones'][0]], np.float32)
        v = tone * 2.999
        i = v.astype(int)
        wood = stops[i] + (stops[i + 1] - stops[i]) * (v - i)[..., None]
        wood *= (np.where(yy > mid, 0.9, 1.04) + 0.16 * (_noise(h, wd, 500 * Q, 260 * Q, seed + 8) - 0.5))[..., None]
        b = cv2.GaussianBlur(m, (0, 0), 9 * Q)
        light = np.roll(b, (9 * Q, 5 * Q), (0, 1)) - np.roll(b, (-9 * Q, -5 * Q), (0, 1))
        wood += light[..., None] * 95
        _put(c, np.clip(wood, 0, 255), m)
        seam = np.zeros((h, wd), np.uint8)
        pts2 = np.array([(x, mid + 5 * Q * math.sin(x / (170 * Q)) + 3 * Q * math.sin(x / (61 * Q))) for x in range(int(x0), int(x1) + 1, 20)], np.int32)
        cv2.polylines(seam, [pts2], False, 255, 4 * Q, cv2.LINE_AA)
        s = seam.astype(np.float32) / 255
        _put(c, (30, 14, 8), s * m * 0.9)
        _put(c, w['lit'], np.roll(s, 4 * Q, 0) * m * 0.28)
    if holes:
        for x in ropes:  # the rope comes through the board and is knotted in front
            k = np.zeros((h, wd), np.uint8)
            cv2.circle(k, (int(x * Q), int(y0 + 30 * Q)), int(rope_wide * Q * 1.25), 255, -1, cv2.LINE_AA)
            _put(c, w['ink'], k.astype(np.float32) / 255)
            _rope(c, (x * Q - rope_wide * Q, y0 + 22 * Q), (x * Q + rope_wide * Q, y0 + 40 * Q), rope_wide * Q, look)
            _rope(c, (x * Q + rope_wide * Q, y0 + 20 * Q), (x * Q - rope_wide * Q * 0.8, y0 + 42 * Q), rope_wide * Q * 0.9, look)
    return c


def paste(c, im, cx, cy):
    """put a picture (PIL RGBA, final-size pixels) on the canvas with its middle at (cx, cy)"""
    im = im.resize((im.width * Q, im.height * Q), Image.LANCZOS)
    q = np.asarray(im).astype(np.float32)
    x, y = int(cx * Q - im.width / 2), int(cy * Q - im.height / 2)
    sub = c[max(0, y):y + im.height, max(0, x):x + im.width]
    q = q[max(0, -y):max(0, -y) + sub.shape[0], max(0, -x):max(0, -x) + sub.shape[1]]
    _put(sub, q[..., :3], q[..., 3] / 255)


def drips(c, x0, x1, y, runs, rgb, look, lit=(255, 150, 130)):
    """something poured over the board's top edge between x0 and x1 (final pixels), running down in drops: runs = (x, length, radius)"""
    h, wd = c.shape[:2]
    q = np.zeros((h, wd), np.uint8)
    cv2.ellipse(q, (int((x0 + x1) / 2 * Q), int((y + 3) * Q)), (int((x1 - x0) / 2 * Q), 15 * Q), 0, 0, 360, 255, -1, cv2.LINE_AA)
    for x, length, r in runs:
        cv2.line(q, (int(x * Q), int(y * Q)), (int(x * Q), int((y + length) * Q)), 255, int(r * 1.5 * Q), cv2.LINE_AA)
        cv2.circle(q, (int(x * Q), int((y + length) * Q)), int(r * Q), 255, -1, cv2.LINE_AA)
    m = q.astype(np.float32) / 255
    _put(c, WOODS[look]['ink'], cv2.dilate(q, ball(5 * Q)).astype(np.float32) / 255)
    _put(c, rgb, m)
    hi = np.zeros((h, wd), np.uint8)
    cv2.ellipse(hi, (int((x0 + x1) / 2 * Q - (x1 - x0) * 0.2 * Q), int((y - 3) * Q)), (int((x1 - x0) * 0.16 * Q), 4 * Q), 0, 0, 360, 255, -1, cv2.LINE_AA)
    _put(c, lit, hi.astype(np.float32) / 255 * m)


RAISED = {
    'gold': dict(face=[(255, 236, 120), (255, 206, 56), (247, 170, 28)], lit=(255, 251, 214), low=(196, 104, 14), side=[(168, 74, 14), (122, 44, 12)]),
    'cream': dict(face=[(255, 255, 250), (255, 244, 214), (246, 222, 170)], lit=(255, 255, 255), low=(206, 160, 98), side=[(170, 112, 60), (120, 70, 34)]),
    'red': dict(face=[(255, 120, 84), (238, 54, 32), (204, 30, 22)], lit=(255, 196, 170), low=(150, 16, 14), side=[(128, 14, 14), (84, 8, 12)]),
    'green': dict(face=[(214, 255, 120), (140, 220, 50), (86, 176, 30)], lit=(240, 255, 200), low=(46, 120, 20), side=[(36, 98, 18), (20, 62, 14)]),
}


def raised(text, size, tones='gold', font=TITAN, deep=0.11, ink=0.085, track=0.02):
    """Chunky raised lettering in flat steps with a dark outline (the look of tools/letters.py, for a whole line): a PIL RGBA picture."""
    t = RAISED[tones] if isinstance(tones, str) else tones
    f = ImageFont.truetype(font, size * Q)
    pad = int(size * Q * 0.4)
    wide = int(sum(f.getlength(ch) + size * Q * track for ch in text)) + 2 * pad
    high = int(size * Q * 1.5) + 2 * pad
    m = Image.new('L', (wide, high), 0)
    d = ImageDraw.Draw(m)
    x = pad
    for ch in text:
        d.text((x, pad + size * Q * 1.05), ch, font=f, fill=255, anchor='ls')
        x += f.getlength(ch) + size * Q * track
    m = cv2.dilate((np.asarray(m) > 127).astype(np.uint8), ball(max(1, int(size * Q * 0.012)))) > 0
    dp, ik = max(2, int(size * Q * deep)), max(2, int(size * Q * ink))
    block, half = m.copy(), m.copy()
    for k in range(1, dp):
        block |= np.roll(m, k, 0)
        if k < dp // 2:
            half |= np.roll(m, k, 0)
    o = np.zeros((high, wide, 4), np.uint8)
    o[cv2.dilate(block.astype(np.uint8), ball(ik)) > 0] = (*INK, 255)
    o[block] = (*t['side'][1], 255)
    o[half] = (*t['side'][0], 255)
    ys = np.where(m.any(1))[0]
    yy = (np.arange(high)[:, None] - ys[0]) / max(1, ys[-1] - ys[0])
    o[m] = (*t['face'][2], 255)
    o[m & (yy < 0.74)] = (*t['face'][1], 255)
    o[m & (yy < 0.4)] = (*t['face'][0], 255)
    dist = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    sm = cv2.GaussianBlur(dist, (0, 0), size * Q * 0.012 + 1)
    gy, gx = cv2.Sobel(sm, cv2.CV_32F, 0, 1), cv2.Sobel(sm, cv2.CV_32F, 1, 0)
    light = (gx * 0.45 + gy * 0.9) / (np.hypot(gx, gy) + 1e-3)
    edge = m & (dist < size * Q * 0.05)
    o[edge & (light > 0.35)] = (*t['lit'], 255)
    o[edge & (light < -0.35)] = (*t['low'], 255)
    im = Image.fromarray(o, 'RGBA')
    im = im.crop(im.getbbox())
    return im.resize((max(1, im.width // Q), max(1, im.height // Q)), Image.LANCZOS)


def fit(im, w, h):
    k = min(w / im.width, h / im.height)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def save(c, path, wide, turn=0.0):
    im = Image.fromarray(np.dstack([np.clip(c[..., :3], 0, 255), np.clip(c[..., 3], 0, 1) * 255]).astype(np.uint8), 'RGBA')
    if turn:
        im = im.rotate(turn, resample=Image.BICUBIC, expand=True)
    box = im.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox()
    im = im.crop((box[0], 0, box[2], box[3]))  # the ropes keep running to the top edge, where the sign hangs from
    im = im.resize((wide, round(im.height * wide / im.width)), Image.LANCZOS)
    im.save(path, 'WEBP', quality=95, method=6)
    return im
