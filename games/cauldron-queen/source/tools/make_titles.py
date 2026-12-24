"""Every word in the game in the logo's own manner: puffy glossy letters, plum outline, pink potion running off them.
   python3 source/tools/make_titles.py [names...]   Font: Titan One (OFL, source/fonts)."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
F = 'source/fonts/TitanOne.ttf'
GOLD = [(255, 246, 120), (255, 190, 24), (226, 104, 6)]; PINK = [(255, 150, 224), (246, 42, 170), (150, 6, 104)]
GREEN = [(226, 255, 120), (110, 224, 34), (22, 122, 24)]; VIOLET = [(226, 186, 255), (160, 74, 255), (78, 20, 170)]
GOO = [(255, 158, 226), (247, 52, 176), (168, 12, 116)]; SLIME = [(228, 255, 130), (120, 226, 36), (34, 136, 22)]
disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)

def gloss(mask, tone, puff):
    """a flat shape as a blown-up shiny one: domed sides, light from the upper left, a hard shine on top, warm light below"""
    h, w = mask.shape; ys = np.flatnonzero(mask.max(1) > .5); y0, y1 = ys[0], ys[-1]
    t = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]; c = [np.array(x, np.float32) for x in tone]
    face = np.where(t < .5, c[0] + (c[1] - c[0]) * t * 2, c[1] + (c[2] - c[1]) * (t * 2 - 1)) * np.ones((h, w, 1), np.float32)
    d = cv2.distanceTransform((mask > .5).astype(np.uint8), cv2.DIST_L2, 5); u = np.clip(d / puff, 0, 1); dome = blur(np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1)).astype(np.float32), puff * .10)
    gx, gy = cv2.Sobel(dome, cv2.CV_32F, 1, 0, ksize=5) / 64 * puff, cv2.Sobel(dome, cv2.CV_32F, 0, 1, ksize=5) / 64 * puff
    n = np.dstack([-gx * 1.6, -gy * 1.6, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    dot = lambda *v: np.clip((n * (np.array(v, np.float32) / np.linalg.norm(v))).sum(2), 0, 1)[..., None]
    face = face * (.62 + .62 * dot(-.35, -.62, .72)) + np.array(c[0]) * dot(.3, .9, .25) ** 3 * .35
    shine = np.clip((dot(-.42, -.70, .58) - .94) / .025, 0, 1); return np.clip(face + 215 * blur(shine[..., 0], 1.2)[..., None], 0, 255)

def letters(text, size, rng):
    """one line, every letter a little askew and up or down"""
    font = ImageFont.truetype(F, size); pad = size; x, parts = 0, []
    for ch in text:
        if ch == ' ': x += size * .30; continue
        parts.append((ch, x + font.getlength(ch) / 2, rng.uniform(-5, 5), rng.uniform(-.045, .045) * size)); x += font.getlength(ch) + size * .045
    m = np.zeros((int(size * 2.2), int(x + 2 * pad)), np.float32)
    for ch, mid, rot, up in parts:
        s = int(size * 2.2); g = Image.new('L', (s, s)); ImageDraw.Draw(g).text((s / 2, s * .66), ch, font=font, fill=255, anchor='ms')
        g = np.asarray(g.rotate(rot, resample=Image.BICUBIC, translate=(0, int(up)))).astype(np.float32) / 255; ox = int(pad + mid - s / 2); a, b = max(0, ox), min(m.shape[1], ox + s); m[:, a:b] = np.maximum(m[:, a:b], g[:, a - ox:b - ox])
    return m

def drips(m, size, rng, many):
    """potion hanging off the underside of the letters"""
    h, w = m.shape; g = np.zeros((h, w), np.float32); low = np.where(m.max(0) > .5, h - 1 - np.argmax(m[::-1] > .5, 0), 0); cols = np.flatnonzero(low > np.max(low) - size * .22)
    if not len(cols): return g
    last = -1e9
    for x in cols:
        if x - last < size * rng.uniform(.30, .80) / many: continue
        r = size * rng.uniform(.034, .056); L = size * rng.choice([.07, .11, .17, .27]); y = low[x]; q = int(r * 1.5)
        if min(low[max(0, x - q)], low[min(w - 1, x + q)]) < y - size * .035: continue  # not off a letter's corner
        last = x
        for k in range(int(L + r * 2)):  # wide where it leaves the letter, thin, then a round drop
            u = k / (L + r * 2); g[min(h - 1, int(y - r * .6 + k)), max(0, int(x - r * (.62 + 1.7 * (1 - u) ** 5))):int(x + r * (.62 + 1.7 * (1 - u) ** 5)) + 1] = 1
        cv2.circle(g, (int(x), int(y + L)), int(r * 1.12), 1., -1, cv2.LINE_AA)
    k = int(size * .05); under = np.zeros_like(m); under[:-k] = m[k:]; edge = np.clip(m - under, 0, 1); edge[:int(np.max(low) - size * .22)] = 0; g = np.maximum(g, edge)  # and a skin of it along the bottoms
    return np.clip((blur(g, size * .012) - .35) * 3.4, 0, 1)

def build(lines, seed=1, goo=GOO, gap=.92, tilt=3., drip=1.):
    """lines = (text, size, tone), stacked into one piece"""
    rng = np.random.default_rng(seed); ms = [letters(t, s * 2, rng) for t, s, _ in lines]; W = max(m.shape[1] for m in ms); at, y = [], 0
    for m, (_, s, _) in zip(ms, lines): at.append(int(y)); y += s * 2 * gap
    top = max(l[1] for l in lines) * 2; H = int(max(a + m.shape[0] for a, m in zip(at, ms)) + top * .3); full = np.zeros((H, W), np.float32); face = np.zeros((H, W, 3), np.float32); wet = np.zeros((H, W), np.float32); liquid = face.copy()
    for m, a, (_, s, tone) in zip(ms, at, lines):
        ox = (W - m.shape[1]) // 2; box = (slice(a, a + m.shape[0]), slice(ox, ox + m.shape[1])); k = m[..., None]; face[box] = face[box] * (1 - k) + gloss(m, tone, s * 2 * .105) * k; full[box] = np.maximum(full[box], m)
        if drip: g = drips(m, s * 2, rng, drip); k = g[..., None]; liquid[box] = liquid[box] * (1 - k) + gloss(g, goo, s * 2 * .042) * k; wet[box] = np.maximum(wet[box], g)
    both = np.maximum(full, wet); rgb = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    def lay(mask, colour):
        nonlocal rgb, al
        mask = np.clip(mask, 0, 1); k = mask[..., None]; rgb = rgb * (1 - k) + np.array(colour, np.float32) * k; al = al + mask * (1 - al)
    o = np.maximum(blur(cv2.dilate(full, disc(int(top * .070))), 1.5), blur(cv2.dilate(wet, disc(int(top * .020))), 1.5)); deep = o.copy()
    for k in range(2, int(top * .055), 2): deep = np.maximum(deep, np.roll(o, k, 0))
    lay(deep, (40, 4, 44)); lay(o, (96, 14, 108)); lay(blur(cv2.dilate(full, disc(int(top * .030))), 1.5), (34, 2, 40)); lay(blur(cv2.dilate(wet, disc(int(top * .010))), 1.2), (96, 6, 74) if goo is GOO else (20, 70, 10))
    lay(full, face); lay(wet, liquid)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), 'RGBA').rotate(tilt, resample=Image.BICUBIC, expand=True); return im.crop(im.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox())

def fit(im, w, h): k = min(w / im.width, h / im.height); return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
box = lambda im: im.crop(im.getchannel('A').point(lambda v: 255 * (v > 24)).getbbox())
sym = lambda n: box(Image.open(f'assets/effects/{n}.webp' if n in ('frog0', 'broom') else f'assets/symbols/{n}.png').convert('RGBA'))
def make(path, size, lines, side=(), share=.98, **k):
    W, H = size; c = Image.new('RGBA', size); q = [fit(sym(n), H * .62, H * .62) for n in side]; t = fit(build(lines, **k), W * share - sum(i.width for i in q) * .80, H * .96)
    for sgn, i in zip((-1, 1), q):
        i = i.rotate(-sgn * 9, resample=Image.BICUBIC, expand=True); x, y = int(W / 2 + sgn * (t.width / 2 + i.width * .24) - i.width / 2), int(H / 2 - i.height / 2); c.alpha_composite(i, (min(W - i.width, max(0, x)), max(0, y)))
    c.alpha_composite(t, ((W - t.width) // 2, (H - t.height) // 2)); c.save(path)
B, T, S, R, V = 'assets/banners/', 'assets/titles/', (1000, 300), (1000, 460), (1400, 500)
JOBS = {
    'nice': (B, V, [('NICE WIN', 200, GOLD)], dict(side=('L2', 'L2'), seed=2)), 'amazing': (B, V, [('AMAZING', 190, GOLD), ('WIN', 190, VIOLET)], dict(side=('L1', 'L1'), seed=3)),
    'epic': (B, V, [('EPIC', 190, PINK), ('WIN', 190, GOLD)], dict(side=('H3', 'H3'), seed=4)), 'mega': (B, V, [('MEGA', 190, VIOLET), ('WIN', 190, GOLD)], dict(side=('H2', 'H2'), seed=5)),
    'insane': (B, V, [('INSANE', 190, GREEN), ('WIN', 190, GOLD)], dict(side=('H1', 'H1'), seed=6, goo=SLIME)), 'max': (B, V, [('MAX WIN', 200, PINK)], dict(seed=7)),
    'total-win': (T, S, [('BONUS WIN', 180, GOLD)], dict(seed=8)),
    'feature-1': (T, S, [('MOONLIT', 150, VIOLET), ('BREW', 150, GOLD)], dict(seed=9)), 'feature-2': (T, S, [('WITCHING', 150, GOLD), ('HOUR', 150, PINK)], dict(seed=10)), 'feature-3': (T, S, [("QUEEN'S", 150, PINK), ('CALL', 150, GOLD)], dict(seed=11)),
    'feature-4': (T, S, [('POTION', 150, GOLD), ('SPLASH', 150, PINK)], dict(seed=12)), 'feature-5': (T, S, [('POTION', 150, GOLD), ('STORM', 150, GREEN)], dict(seed=13, goo=SLIME)), 'feature-6': (T, S, [('MAX', 150, PINK), ('BREW', 150, GOLD)], dict(seed=14)),
    'feature-7': (T, S, [("WITCH'S", 150, GOLD), ('BREW', 150, PINK)], dict(seed=15)), 'feature-8': (T, S, [('BUBBLING', 150, GREEN), ('BREW', 150, GOLD)], dict(seed=16, goo=SLIME)), 'feature-9': (T, S, [('MYSTERY', 150, VIOLET), ('CAULDRON', 150, GOLD)], dict(seed=17)),
    'tier-3': (T, R, [("WITCH'S", 170, GOLD), ('BREW', 180, PINK)], dict(seed=18)), 'tier-4': (T, R, [('BUBBLING', 170, GREEN), ('BREW', 180, GOLD)], dict(seed=19, goo=SLIME)), 'tier-5': (T, R, [("QUEEN'S", 170, PINK), ('BREW', 180, GOLD)], dict(seed=20)),
}
def digits():
    """assets/ui/digits.png, the counting numbers, and its cuts for game.js"""
    chars, S = '0123456789$€£¥.,x', 200; x, cuts, row = 6, {}, []
    font = ImageFont.truetype(F, S); H = int(S * 1.15)
    for ch in chars:
        w = int(font.getlength(ch)) + 36; m = Image.new('L', (w, H)); ImageDraw.Draw(m).text((w / 2, S * .92), ch, font=font, fill=255, anchor='ms'); m = np.asarray(m).astype(np.float32) / 255
        o = blur(cv2.dilate(m, disc(11)), 1.4); d = np.maximum(o, np.roll(o, 7, 0)); k = blur(cv2.dilate(m, disc(5)), 1.2); rgb = np.zeros((H, w, 3), np.float32)
        for a, c in ((d, (40, 4, 44)), (o, (96, 14, 108)), (k, (34, 2, 40)), (m, gloss(m, GOLD, S * .1))): rgb = rgb * (1 - a[..., None]) + np.array(c, np.float32) * a[..., None]
        im = Image.fromarray(np.dstack([rgb, np.clip(d, 0, 1) * 255]).astype(np.uint8), 'RGBA').resize((w // 2, H // 2), Image.LANCZOS); row.append((x, im)); cuts[ch] = [x, im.width]; x += im.width + 6
    c = Image.new('RGBA', (x, H // 2))
    for a, im in row: c.paste(im, (a, 0))
    c.save('assets/ui/digits.png'); print(c.size, cuts)
if __name__ == '__main__':
    if sys.argv[1:] == ['digits']: digits(); sys.exit()
    for n in sys.argv[1:] or JOBS: d, s, l, k = JOBS[n]; make(f'{d}{n}.png', s, l, **k); print(n, end=' ', flush=True)
