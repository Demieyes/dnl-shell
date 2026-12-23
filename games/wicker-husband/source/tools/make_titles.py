# Every word in the game, carved from the same gold and silver wood as the logo: win words, feature names, bonus titles.
#   python3 source/tools/make_titles.py [names...]     (from games/wicker-husband). Font: Skranji Bold (OFL, source/fonts).
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
rng = np.random.default_rng(7); F = 'source/fonts/Skranji-Bold.ttf'; Z = 2
SYM = lambda n: Image.open(f'assets/symbols/{n}.png' if n in ('S', 'H3') else f'source/symbols/{n}.png').convert('RGBA')
GOLD = [(255, 236, 120), (255, 196, 32), (244, 138, 8)]; SILVER = [(255, 255, 255), (214, 220, 232), (150, 160, 186)]
FIRE = [(255, 226, 90), (255, 128, 20), (214, 28, 10)]; LIME = [(244, 255, 150), (160, 226, 40), (70, 150, 16)]

def noise(h, w, sx, sy, octaves=4):
    out = np.zeros((h, w), np.float32); amp = 1.
    for o in range(octaves):
        n = rng.random((max(2, int(h / sy * 2 ** o)) + 2, max(2, int(w / sx * 2 ** o)) + 2)).astype(np.float32)
        out += amp * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC); amp *= .55
    return (out - out.min()) / (out.max() - out.min())

def carve(mask, tone):
    """a letter mask (0..1) -> its lit, grained, cracked wooden face"""
    h, w = mask.shape; ys = np.where(mask.max(1) > .5)[0]; y0, y1 = ys[0], ys[-1]
    t = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None]; c = [np.array(x, np.float32) for x in tone]
    face = np.where(t[..., None] < .5, c[0] + (c[1] - c[0]) * (t[..., None] * 2), c[1] + (c[2] - c[1]) * (t[..., None] * 2 - 1)) * np.ones((h, w, 1), np.float32)
    size = y1 - y0; grain = noise(h, w, size * 1.6, size * .045); fine = noise(h, w, size * .9, size * .018, 3); face *= (.80 + .26 * grain + .16 * (fine - .5))[..., None]
    crk = noise(h, w, size * .55, size * .30, 4); line = np.abs(crk - .5); crack = np.clip(1 - line / .010, 0, 1) * (noise(h, w, size * .5, size * .5, 2) > .52); face = face * (1 - .72 * crack[..., None])
    face += 40 * np.roll(crack, 2 * Z, 0)[..., None] * (1 - crack[..., None])
    d = cv2.distanceTransform((mask > .5).astype(np.uint8), cv2.DIST_L2, 5); bev = size * .055; H = np.clip(d / bev, 0, 1).astype(np.float32); H = cv2.GaussianBlur(H, (0, 0), 1.3 * Z)
    gx, gy = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3); k = bev * .5
    lit = np.clip((gx * .45 + gy * .95) * k * .55, -1, 1); face = face * (1 + np.clip(lit, 0, 1)[..., None] * .55) + np.clip(lit, 0, 1)[..., None] * 95; face *= (1 - np.clip(-lit, 0, 1) * .62)[..., None]
    return np.clip(face, 0, 255)

def grow(m, px): return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1)))

def word(text, size, tone, arc=.0, tilt=0., cap=1.24):
    """one line of letters, first letters bigger, each a little askew -> (mask layers) on its own canvas"""
    size *= Z; font, big = ImageFont.truetype(F, size), ImageFont.truetype(F, int(size * cap)); pad = int(size * .7); parts, x = [], 0
    for i, ch in enumerate(text):
        if ch == ' ': x += size * .30; continue
        f = big if i == 0 or text[i - 1] == ' ' else font; parts.append((ch, f, x, rng.uniform(-3.2, 3.2))); x += f.getlength(ch) * 1.0 + size * .035
    W, H = int(x + 2 * pad), int(size * 2.2 + 2 * pad); m = np.zeros((H, W), np.float32); base = pad + size * 1.25
    for ch, f, lx, rot in parts:
        g = Image.new('L', (int(size * 2.4), int(size * 2.4)), 0); ImageDraw.Draw(g).text((size * 1.2, size * 1.62), ch, font=f, fill=255, anchor='ms'); mid = lx + f.getlength(ch) / 2; u = (mid - x / 2) / max(1, x / 2)
        g = np.asarray(g.rotate(rot - u * arc * 34, resample=Image.BICUBIC, center=(size * 1.2, size * 1.2))).astype(np.float32) / 255
        ox, oy = int(pad + mid - size * 1.2), int(base - size * 1.62 + arc * size * 1.1 * u * u); y0, x0 = max(0, oy), max(0, ox); y1, x1 = min(H, oy + g.shape[0]), min(W, ox + g.shape[1])
        m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], g[y0 - oy:y1 - oy, x0 - ox:x1 - ox])
    return m, tone, tilt

def build(lines, gap=.86, tilt=3.0):
    """stacks the words, then outline, red edge and depth round all of them, so the title is one carved piece"""
    ms = [word(*l[:3], **(l[3] if len(l) > 3 else {})) for l in lines]; W = max(m.shape[1] for m, *_ in ms); y = 0; at = []
    for (m, *_), l in zip(ms, lines): at.append(int(y)); y += l[1] * Z * 1.24 * gap + l[1] * Z * .12
    H = int(at[-1] + ms[-1][0].shape[0]); full = np.zeros((H, W), np.float32); face = np.zeros((H, W, 3), np.float32)
    for (m, tone, _), oy in zip(ms, at):
        ox = (W - m.shape[1]) // 2; c = carve(m, tone); s = (slice(oy, oy + m.shape[0]), slice(ox, ox + m.shape[1])); a = m[..., None]; face[s] = face[s] * (1 - a) + c * a; full[s] = np.maximum(full[s], m)
    size = max(l[1] for l in lines) * Z; thin, rim, out, deep = int(size * .028), int(size * .072), int(size * .105), int(size * .085)
    rgb = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    def lay(mask, colour):
        nonlocal rgb, al
        mask = np.clip(cv2.GaussianBlur(mask, (0, 0), .8 * Z), 0, 1); rgb = rgb * (1 - mask[..., None]) + np.array(colour, np.float32) * mask[..., None]; al = al + mask * (1 - al)
    o = grow(full, out); d = o.copy()
    for k in range(1, deep + 1, 2): d = np.maximum(d, np.roll(o, k, 0))
    lay(d, (22, 7, 4)); r = grow(full, rim + int(size * .012)); shade = np.linspace(1.15, .75, H)[:, None, None]
    lay(r, (205, 24, 14)); rgb = np.where((r > .5)[..., None], rgb * shade, rgb); lay(grow(full, rim - int(size * .012)), (48, 8, 6)); lay(grow(full, thin), (255, 244, 214)); 
    rgb = rgb * (1 - full[..., None]) + face * full[..., None]
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al * 255, 0, 255)]).astype(np.uint8)); im = im.rotate(tilt, resample=Image.BICUBIC, expand=True)
    return im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())

def fit(im, w, h): k = min(w / im.width, h / im.height); return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)

def make(path, size, lines, side=None, back=None, top=None, spread=.93, tilt=3.0, share=.98):
    """side: symbols either side; back: one big behind; top: one peeking over the words"""
    W, H = size; t = build(lines, tilt=tilt); cut = lambda n, s: fit((lambda q: q.crop(q.getbbox()))(SYM(n)), s, s); t = fit(t, W * share - (1.5 * max(cut(n, H * .66).width for n in side) if side else 0), H * (.66 if top else .82 if back else .94)); c = Image.new('RGBA', size)
    cy = H / 2 + (H * .17 if top else 0); shadow = lambda im: (lambda a: Image.merge('RGBA', (Image.new('L', im.size, 14), Image.new('L', im.size, 5), Image.new('L', im.size, 2), a.point(lambda v: int(v * .55)))))(im.getchannel('A').filter(ImageFilter.GaussianBlur(6)))
    def put(im, x, y):
        im2 = im; c.alpha_composite(shadow(im2), (max(0, int(x - im2.width / 2)), max(0, int(y - im2.height / 2) + 6))) if y - im2.height / 2 >= 0 else None; c.alpha_composite(im2, (max(0, int(x - im2.width / 2)), max(0, int(y - im2.height / 2))))
    if back: put(cut(back, H * .98), W / 2, H / 2)
    if side:
        for sgn, n in zip((-1, 1), side if len(side) == 2 else side * 2):
            q = cut(n, H * .66); q = q.transpose(Image.FLIP_LEFT_RIGHT) if sgn > 0 and n not in ('H3', 'L5', 'W') else q; q = q.rotate(-sgn * 9, resample=Image.BICUBIC, expand=True); put(q, W / 2 + sgn * (t.width / 2 + q.width * .22), cy)
    if top: q = cut(top, H * .74); put(q, W / 2, q.height / 2 + 2)
    c.alpha_composite(t, (int((W - t.width) / 2), int(min(H - t.height, cy - t.height / 2)))); c.save(path); return c

B, T = 'assets/banners/', 'assets/titles/'
JOBS = {
    'nice': lambda: make(B + 'nice.png', (1400, 500), [('NICE WIN', 200, GOLD, dict(arc=.10))], side=['L5']),
    'amazing': lambda: make(B + 'amazing.png', (1400, 500), [('AMAZING WIN', 190, GOLD, dict(arc=.12))], side=['L4']),
    'epic': lambda: make(B + 'epic.png', (1400, 500), [('EPIC', 190, FIRE), ('WIN', 190, GOLD)], side=['H3']),
    'mega': lambda: make(B + 'mega.png', (1400, 500), [('MEGA', 190, FIRE), ('WIN', 190, SILVER)], side=['H2']),
    'insane': lambda: make(B + 'insane.png', (1400, 500), [('INSANE', 190, LIME), ('WIN', 190, GOLD)], side=['W']),
    'max': lambda: make(B + 'max.png', (1400, 500), [('MAX WIN', 200, FIRE, dict(arc=.08))]),  # he stands behind it himself (shell/WinShow.svelte)
    'total-win': lambda: make(T + 'total-win.png', (1000, 300), [('BONUS WIN', 180, GOLD, dict(arc=.10))], share=.96),
    'feature-1': lambda: make(T + 'feature-1.png', (1000, 300), [('COOKOUT BOOST', 150, GOLD)]),
    'feature-2': lambda: make(T + 'feature-2.png', (1000, 300), [('BACKYARD', 150, GOLD), ('LEGEND', 150, SILVER)]),
    'feature-3': lambda: make(T + 'feature-3.png', (1000, 300), [('YARD KING', 170, FIRE)]),
    'feature-4': lambda: make(T + 'feature-4.png', (1000, 300), [('WICKER DROP', 160, GOLD)]),
    'feature-5': lambda: make(T + 'feature-5.png', (1000, 300), [('WICKER STORM', 160, FIRE)]),
    'feature-6': lambda: make(T + 'feature-6.png', (1000, 300), [('MAX', 160, FIRE), ('WICKER', 170, GOLD)]),
    'feature-7': lambda: make(T + 'feature-7.png', (1000, 300), [('STICKY WICKER', 160, GOLD)]),
    'feature-8': lambda: make(T + 'feature-8.png', (1000, 300), [('SUPER', 120, SILVER), ('STICKY WICKER', 160, GOLD)]),
    'feature-9': lambda: make(T + 'feature-9.png', (1000, 300), [('MYSTERY', 150, LIME), ('COOLER', 150, SILVER)]),
    'tier-3': lambda: make(T + 'tier-3.png', (1000, 460), [('STICKY', 170, GOLD), ('WICKER', 180, GOLD)]),
    'tier-4': lambda: make(T + 'tier-4.png', (1000, 460), [('SUPER STICKY', 130, SILVER), ('WICKER', 200, GOLD)]),
    'tier-5': lambda: make(T + 'tier-5.png', (1000, 460), [('KING OF', 150, SILVER), ('THE YARD', 170, FIRE)]),
}
if __name__ == '__main__':
    for n in sys.argv[1:] or JOBS: JOBS[n](); print(n, end=' ', flush=True)
