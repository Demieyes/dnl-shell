"""The board's depth (Dylan, Dec 26 2026: "they need some depth like on goat ... on the game board"): the flat drawn frame becomes
round-edged timber with grain, iron straps with brass rivets, rounded rope and a raised enamel sign, each throwing a shadow on what is
under it; the reels sit in a tray of shallow wells under the frame's own shadow; the high symbols get brass-rimmed plates.
Run from the repo root after make_frame_logo.py frame:   python3 games/hot-mess/source/tools/make_board.py"""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
G = 'games/hot-mess/'; A = G + 'assets/'; rng = np.random.default_rng(7)
WINDOW = (62, 110, 537, 258)  # the plaque's number window
WIN = (150, 161, 1099, 916)  # game.js frameArt.window
lerp = lambda a, b, k: a + (b - a) * k
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def ramp(k, stops):
    ks = [s[0] for s in stops]; cs = np.array([hexc(s[1]) for s in stops]); return np.dstack([np.interp(k, ks, cs[:, c]) for c in range(3)]).astype(np.float32)
def grain(h, w, along_x):
    """long wavy fibres: noise stretched along the timber, cut into a few cartoon tones"""
    a, b = (h, w) if along_x else (w, h); n = np.zeros((a, b), np.float32)
    for fine, amp in ((9, .8), (17, 1), (30, .7)):
        s = rng.random((a // fine + 3, b // (fine * 30) + 3)).astype(np.float32); n += amp * cv2.resize(s, (b + 60, a + 20), interpolation=cv2.INTER_CUBIC)[10:10 + a, 30:30 + b]
    x = np.arange(b)[None] / 120; wave = (5 * np.sin(x + 1) + 3 * np.sin(2.7 * x)).astype(np.float32); yy, xx = np.mgrid[0:a, 0:b].astype(np.float32)
    n = cv2.remap(n, xx, yy + wave, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); n = (n - n.min()) / (n.max() - n.min()); return n if along_x else n.T
def shade_round(mask, radius):
    """how much a rounded edge turns to the light (top left): -1 to 1"""
    d = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5); hgt = np.sqrt(np.clip(1 - (1 - np.clip(d / radius, 0, 1)) ** 2, 0, 1)) * radius
    hgt = cv2.GaussianBlur(hgt, (0, 0), 2.2); gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, scale=1 / 8); gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, scale=1 / 8); return np.clip((gx * .55 + gy) * 1.1, -1, 1) * mask
def cast(mask, dy, blur, dx=0): m = cv2.warpAffine(mask.astype(np.float32), np.float32([[1, 0, dx], [0, 1, dy]]), mask.shape[::-1]); return cv2.GaussianBlur(m, (0, 0), blur)

def frame():
    im = np.array(Image.open(A + 'frame/reels.png').convert('RGBA')) if not FLAT else FLAT_IM.copy(); H, W = im.shape[:2]; rgb = im[..., :3].astype(np.float32); al = im[..., 3].astype(np.float32) / 255; r, g, b = [rgb[..., i] for i in range(3)]
    solid = al > .5; line = (rgb.max(axis=2) < 105) & solid
    red = solid & (r > 170) & (g < 70); yellow = solid & (r > 200) & (g > 190) & (b < 90); rope = solid & (r > 200) & (g > 185) & (b > 110); grey = solid & (abs(r - b) < 26) & (r > 105)
    k3 = np.ones((3, 3), np.uint8); clean = lambda m, n=2: cv2.morphologyEx(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, k3), cv2.MORPH_CLOSE, k3, iterations=n) > 0
    red, yellow, rope, grey = clean(red), clean(yellow), clean(rope, 1), clean(grey)
    rope[:, 220:W - 220] = False; ys, xs = np.nonzero(red); sy0, sy1, sx0, sx1 = ys.min(), ys.max(), xs.min(), xs.max()
    sign = np.zeros((H, W), bool); sign[sy0 - 26:sy1 + 27, sx0 - 26:sx1 + 27] = True
    x0, y0, w, h = WIN; x1, y1 = x0 + w, y0 + h; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); out = np.zeros((H, W, 3), np.float32)
    # ---- timber: four round-edged beams, drawn afresh (the drawn one was flat, with a join showing in it)
    T, O = 98, 9  # a beam's thickness and its outline
    beams = [('x', x0 - 62, y0 - 106, x1 + 62, y0 + 3), ('x', x0 - 62, y1 - 3, x1 + 62, y1 + 106), ('y', x0 - 106, y0 - 40, x0 + 3, y1 + 50), ('y', x1 - 3, y0 - 40, x1 + 106, y1 + 50)]
    alpha = np.zeros((H, W), np.float32); base = np.zeros((H, W), bool)
    stops = [(0, '#5e2c0c'), (.28, '#8f4a14'), (.5, '#bf6c1c'), (.72, '#dd8f2f'), (.9, '#f2b552'), (1, '#ffd98a')]
    for ax, bx0, by0, bx1, by1 in beams:
        m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (bx0, by0), (bx1, by1), 1, -1); inner = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=O) > 0
        t = ((yy - by0) / (by1 - by0)) if ax == 'x' else ((xx - bx0) / (bx1 - bx0)); lit = .58 + .32 * shade_round(inner, 26) - .16 * smooth((t - .45) / .6)
        n = grain(by1 - by0 + 1, bx1 - bx0 + 1, ax == 'x'); full = np.zeros((H, W), np.float32); full[by0:by1 + 1, bx0:bx1 + 1] = n[:H - by0, :W - bx0]
        lit += .05 * (full > .56) - .06 * (full < .36); lit -= .20 * (np.abs(full - .36) < .016) + .13 * (np.abs(full - .58) < .012)
        col = ramp(np.clip(lit, 0, 1), stops); out[m > 0] = hexc('#1d0a08'); out[inner] = col[inner]; alpha = np.maximum(alpha, m.astype(np.float32)); base |= inner
        # a routed groove along the beam's middle third: a dark cut with a bright lower lip
        for f, tone, wd in ((.33, .62, 5), (.33, 1.32, 2.4), (.70, .62, 5), (.70, 1.32, 2.4)):
            c = (by0 + (by1 - by0) * f if ax == 'x' else bx0 + (bx1 - bx0) * f) + (4.6 if tone > 1 else 0); d = np.abs((yy if ax == 'x' else xx) - c); s = np.clip(wd / 2 + .7 - d, 0, 1) * inner; out = out * (1 - s[..., None]) + np.clip(out * tone, 0, 255) * s[..., None]
    # ---- iron straps round the beams, with brass rivets
    straps = []
    for cy in (y0 + h * .27, y0 + h * .73): straps += [(x0 - T - 16, cy - 38, x0 + 8, cy + 38), (x1 - 8, cy - 38, x1 + T + 16, cy + 38)]
    for cx in (x0 + w * .27, x0 + w * .73): straps += [(cx - 38, y1 - 8, cx + 38, y1 + T + 16)]
    sm = np.zeros((H, W), np.uint8)
    for a in straps: q = [int(v) for v in a]; cv2.rectangle(sm, (q[0] + 9, q[1]), (q[2] - 9, q[3]), 1, -1); cv2.rectangle(sm, (q[0], q[1] + 9), (q[2], q[3] - 9), 1, -1); [cv2.circle(sm, c, 9, 1, -1) for c in ((q[0] + 9, q[1] + 9), (q[2] - 9, q[1] + 9), (q[0] + 9, q[3] - 9), (q[2] - 9, q[3] - 9))]
    out *= (1 - .55 * np.clip(cast(sm, 7, 7, 3), 0, 1) * (sm == 0))[..., None]
    inner = cv2.erode(sm, np.ones((3, 3), np.uint8), iterations=8) > 0; lit = .44 + .48 * shade_round(inner, 13); lit += .16 * np.exp(-((yy * .5 + xx) % 220 - 90) ** 2 / 260)
    col = ramp(np.clip(lit, 0, 1), [(0, '#1b2028'), (.35, '#39424f'), (.55, '#566273'), (.8, '#93a2b4'), (1, '#e8f1f8')]); out[sm > 0] = hexc('#120d14'); out[inner] = col[inner]; alpha = np.maximum(alpha, sm.astype(np.float32))
    def rivet(cx, cy, rad, brass=True):
        d = np.hypot(xx - cx, yy - cy); sh = np.clip((rad + 7 - np.hypot(xx - cx - 2, yy - cy - 5)) / 7, 0, 1) * .5; out[:] = out * (1 - sh[..., None]); e = np.clip(rad + 3.5 - d, 0, 1)[..., None]; out[:] = out * (1 - e) + hexc('#1d0a08') * e
        nx, ny = (xx - cx) / rad, (yy - cy) / rad; z = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1)); l = np.clip(.12 + .8 * (z * .62 - ny * .62 - nx * .48), 0, 1) ** 1.1
        c = ramp(l, [(0, '#5a2a06'), (.35, '#b8700f'), (.65, '#ffc02e'), (.88, '#fff0a8'), (1, '#ffffff')] if brass else [(0, '#2a2f38'), (.5, '#8b98a8'), (1, '#ffffff')]); e = np.clip(rad - d, 0, 1)[..., None]; out[:] = out * (1 - e) + c * e
    for a in straps:
        cx, cy = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2; far = (a[2] - a[0]) / 2 - 29, (a[3] - a[1]) / 2 - 29
        for s in (-1, 1): rivet(cx + (s * far[0] if far[0] > far[1] else 0), cy + (s * far[1] if far[1] >= far[0] else 0), 13)
    # ---- rope at the corners: each turn rounded, warm shadow side, on top of the beams with a shadow under it
    corner = np.zeros((H, W), bool); 
    for cx in (0, W - 230):
        for cy in (0, H - 230): corner[cy:cy + 230, cx:cx + 230] = True
    rope = cv2.GaussianBlur((rope & corner).astype(np.float32), (0, 0), 1.6) > .5; body = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(rope.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8), iterations=5), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))).astype(np.float32), (0, 0), 3) > .5
    out *= (1 - .6 * np.clip(cast(body, 9, 9, 4), 0, 1) * ~body)[..., None]
    lit = .66 + .40 * shade_round(rope, 20); strands = np.sin((xx + yy * np.where((xx < W / 2) == (yy < H / 2), -1, 1)) * .30); lit -= .05 * (strands > .8)
    col = ramp(np.clip(lit, 0, 1), [(0, '#7a4a1c'), (.3, '#b67f3c'), (.55, '#e3bd74'), (.78, '#fbe6ad'), (1, '#fffbe6')]); out[body] = hexc('#1d0a08'); out[rope & corner] = col[rope & corner]; alpha = np.maximum(alpha, body.astype(np.float32))
    # ---- the sign: a thick gold rim round sunken red enamel, standing proud of the beam
    outer = np.zeros((H, W), np.uint8); R = 34
    def rr(m, a, b, c, d, rad): cv2.rectangle(m, (a + rad, b), (c - rad, d), 1, -1); cv2.rectangle(m, (a, b + rad), (c, d - rad), 1, -1); [cv2.circle(m, p, rad, 1, -1) for p in ((a + rad, b + rad), (c - rad, b + rad), (a + rad, d - rad), (c - rad, d - rad))]; return m
    sy0 = max(sy0, 30); a, b2, c, d2 = sx0 - 26, sy0 - 28, sx1 + 26, sy1 + 28; rr(outer, a, max(b2, 0), c, d2, R); rim = rr(np.zeros((H, W), np.uint8), a + 9, max(b2, 0) + 9, c - 9, d2 - 9, R - 8) > 0; lip = rr(np.zeros((H, W), np.uint8), sx0 - 3, sy0 - 3, sx1 + 3, sy1 + 3, 17) > 0; face = rr(np.zeros((H, W), np.uint8), sx0 + 3, sy0 + 3, sx1 - 3, sy1 - 3, 13) > 0
    out *= (1 - .6 * np.clip(cast(outer, 11, 10), 0, 1) * (outer == 0))[..., None]; out[outer > 0] = hexc('#1d0a08'); alpha = np.maximum(alpha, outer.astype(np.float32))
    ring = rim & ~lip; col = ramp(np.clip(.52 + .52 * shade_round(ring, 9), 0, 1), [(0, '#6e3606'), (.3, '#c27a10'), (.55, '#ffbe2a'), (.8, '#ffe886'), (1, '#fffbe0')]); out[ring] = col[ring]; out[lip] = hexc('#3a0606')
    t = (yy - sy0) / (sy1 - sy0); shadow = np.clip(1 - cv2.distanceTransform(face.astype(np.uint8), cv2.DIST_L2, 5) / 16, 0, 1) * np.clip(1.15 - t, 0, 1); lit = .72 - .34 * t - .42 * shadow; col = ramp(np.clip(lit, 0, 1), [(0, '#4a0505'), (.35, '#9c0f0c'), (.6, '#d8231a'), (.85, '#f5483a'), (1, '#ff8a70')])
    gloss = rr(np.zeros((H, W), np.uint8), sx0 + 16, sy0 + 13, sx1 - 16, sy0 + 13 + int((sy1 - sy0) * .30), 13).astype(np.float32); col += cv2.GaussianBlur(gloss, (0, 0), 1.2)[..., None] * (30 * np.clip(1 - t * 2, 0, 1) + 10)[..., None]; out[face] = np.clip(col, 0, 255)[face]
    for cx in (sx0 + 33, sx1 - 33): rivet(cx, (sy0 + sy1) / 2, 15)
    alpha = cv2.GaussianBlur(alpha, (0, 0), .8); alpha = np.clip((alpha - .3) / .4, 0, 1); alpha[y0 + 4:y1 - 4, x0 + 4:x1 - 4] *= (sm | body)[y0 + 4:y1 - 4, x0 + 4:x1 - 4] > 0
    Image.fromarray(np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8)).save(A + 'frame/reels.png'); return alpha

def backing():
    """six columns of shallow wells in a dark tray; the frame's shadow falls on its top and left"""
    W, H = 1200, 1000; C = 200; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); k = .60 - .16 * yy / H - .10 * np.hypot(xx / W - .5, yy / H - .45); u, v = (xx % C) - C / 2, (yy % C) - C / 2
    q = np.hypot(np.maximum(np.abs(u) - 62, 0), np.maximum(np.abs(v) - 62, 0)) - 27  # a rounded square, minus inside
    well = smooth(-q / 7); k -= .15 * well; k += .13 * well * smooth((v + 20) / 110); edge = np.exp(-(q / 4.2) ** 2); k += edge * np.clip(v * .55 + u * .25, -90, 90) / 90 * .32
    col = ramp(np.clip(k, 0, 1), [(0, '#090512'), (.2, '#150b22'), (.4, '#251437'), (.6, '#3a2150'), (1, '#6a4488')])
    fall = np.clip(1 - yy / 70, 0, 1) ** 1.6 * .8 + np.clip(1 - xx / 46, 0, 1) ** 1.6 * .55 + np.clip(1 - (W - xx) / 30, 0, 1) ** 1.6 * .45 + np.clip(1 - (H - yy) / 22, 0, 1) ** 1.6 * .4; col *= (1 - np.clip(fall, 0, .92))[..., None]
    Image.fromarray(np.dstack([col, np.full((H, W), 246, np.float32)]).astype(np.uint8)).save(A + 'frame/backing.png')

def plate():
    """the high symbols' plate: a brass rim round dark lacquer, sunk in the middle"""
    S = 320; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); u, v = xx - S / 2 + .5, yy - S / 2 + .5; q = lambda half, rad: np.hypot(np.maximum(np.abs(u) - (half - rad), 0), np.maximum(np.abs(v) - (half - rad), 0)) - rad
    ring = (q(146, 40) < 0) & (q(129, 27) > 0); m = q(129, 27) <= 0; out = np.zeros((S, S, 3), np.float32) + hexc('#1d0a08'); rim = ramp(np.clip(.52 + .55 * shade_round(ring, 8.5), 0, 1), [(0, '#5c2c06'), (.3, '#b26c10'), (.55, '#f5ae26'), (.8, '#ffe07a'), (1, '#fffbe0')]); out[ring] = rim[ring]
    d = np.clip(-q(125, 24) / 26, 0, 1); k = .30 + .30 * smooth((v + 60) / 210) - .26 * (1 - d) * smooth((60 - v) / 150) + .10 * np.exp(-(u ** 2 + (v - 10) ** 2) / 5200); col = ramp(np.clip(k, 0, 1), [(0, '#160406'), (.3, '#3b0c0e'), (.55, '#6b1a14'), (.8, '#96301c'), (1, '#c4532a')]); inn = q(125, 24) <= 0; out[inn] = col[inn]
    al = np.clip(-q(153, 45) + .5, 0, 1); Image.fromarray(np.dstack([out, al * 255]).astype(np.uint8)).save(A + 'ui/plate-high.png')

def plaque():
    """the TOTAL MULTI sign that hangs over the board in the bonus: the same gold rim and enamel, with a sunken window for the number"""
    W, H = 600, 300; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    q = lambda x0, y0, x1, y1, rad: np.hypot(np.maximum(np.abs(xx - (x0 + x1) / 2) - ((x1 - x0) / 2 - rad), 0), np.maximum(np.abs(yy - (y0 + y1) / 2) - ((y1 - y0) / 2 - rad), 0)) - rad
    a = q(4, 6, 595, 293, 34); rim = q(14, 16, 585, 283, 26); lip = q(33, 35, 566, 264, 15); face = q(38, 40, 561, 259, 12); wl, win = q(*WINDOW, 18), q(WINDOW[0] + 11, WINDOW[1] + 11, WINDOW[2] - 11, WINDOW[3] - 11, 10)
    out = np.zeros((H, W, 3), np.float32) + hexc('#1d0a08'); gold = [(0, '#6e3606'), (.3, '#c27a10'), (.55, '#ffbe2a'), (.8, '#ffe886'), (1, '#fffbe0')]
    m = (rim < 0) & (lip >= 0); out[m] = ramp(np.clip(.52 + .52 * shade_round(m, 9.5), 0, 1), gold)[m]; out[lip < 0] = hexc('#3a0606')
    t = (yy - 40) / 219; k = .74 - .30 * t - .40 * np.clip(1 + face / 15, 0, 1) * np.clip(1.1 - t, 0, 1); m = face < 0; out[m] = ramp(np.clip(k, 0, 1), [(0, '#4a0505'), (.35, '#9c0f0c'), (.6, '#d8231a'), (.85, '#f5483a'), (1, '#ff8a70')])[m]
    m = (wl < 0) & (win >= 0); out[m] = ramp(np.clip(.50 + .5 * shade_round(m, 5.5), 0, 1), gold)[m]; e = (np.abs(wl) < 2.5) | (np.abs(win) < 2); out[e] = hexc('#2a0705')
    m = win < -1; d = np.clip(-win / 22, 0, 1); k = .30 + .34 * smooth((yy - WINDOW[1]) / 170) - .26 * (1 - d) * (yy < (WINDOW[1] + WINDOW[3]) / 2 + 20); out[m] = ramp(np.clip(k, 0, 1), [(0, '#0d0304'), (.35, '#2a090a'), (.7, '#4d1210'), (1, '#7a2317')])[m]
    im = Image.fromarray(np.dstack([np.clip(out, 0, 255), np.clip(-a + .5, 0, 1) * 255]).astype(np.uint8)).resize((1800, 900), Image.LANCZOS); f = ImageFont.truetype('/home/claude/fonts/TitanOne.ttf', 141)
    for dy, col, st, ed in ((9, (60, 6, 6), 21, (60, 6, 6)), (0, (255, 214, 74), 18, (42, 7, 5))): ImageDraw.Draw(im).text((900, 216 + dy), 'TOTAL MULTI', font=f, fill=col, stroke_width=st, stroke_fill=ed, anchor='mm')
    im.resize((W, H), Image.LANCZOS).save(A + 'frame/plaque.png')

if __name__ == '__main__':
    import os
    keep = G + 'source/frame-flat.png'
    if not os.path.exists(keep): Image.open(A + 'frame/reels.png').save(keep)
    FLAT = True; FLAT_IM = np.array(Image.open(keep).convert('RGBA')); frame(); backing(); plate(); plaque()
    p = Image.new('RGBA', (1400, 1217), (232, 90, 90, 255)); bk = Image.open(A + 'frame/backing.png').resize((1099, 916)); p.alpha_composite(bk, (150, 161)); p.alpha_composite(Image.open(A + 'frame/reels.png')); pl = Image.open(A + 'ui/plate-high.png').resize((176, 176)); p.alpha_composite(pl, (340, 350)); p.convert('RGB').save('/tmp/gf/board.jpg', quality=92)
