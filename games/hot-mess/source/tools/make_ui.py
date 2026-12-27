"""Lettering (win titles, menu titles, bonus names), the multiplier sign and the menu cards, all from the game's own
art and Titan One, in the logo's look: golden letters, hot sauce running over the tops, one thick dark outline.
Run from the repo root: python3 games/hot-mess/source/tools/make_ui.py"""
import math, random
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
A, S = 'games/hot-mess/assets/', 'games/hot-mess/source/'
FONT = '/home/claude/fonts/TitanOne.ttf'
DARK, GOLD, AMBER, RED, DEEP, WHITE = (52, 6, 4), (255, 211, 26), (247, 140, 10), (240, 36, 16), (178, 12, 14), (255, 255, 255)
NP = lambda m: np.array(m)

def lettering(text, size, out, red=False, seed=1, drip=True):
    """Two lines at most (split with |). Drawn at twice the size, then shrunk."""
    W, H = size[0] * 2, size[1] * 2; lines = text.split('|'); rnd = random.Random(seed)
    fs = 760
    while True:
        f = ImageFont.truetype(FONT, fs); lh = fs * 0.86
        if max(f.getlength(l) for l in lines) <= W * 0.93 and lh * len(lines) + fs * 0.12 <= H * 0.86: break
        fs -= 6
    base = Image.new('L', (W, H)); tops = np.zeros((H, W), bool); sauce = Image.new('L', (W, H)); sd = ImageDraw.Draw(sauce)
    y0 = (H - lh * len(lines)) / 2 + lh * 0.5
    for n, l in enumerate(lines):
        x = (W - f.getlength(l)) / 2; cy = y0 + n * lh
        for i, ch in enumerate(l):
            w = f.getlength(ch)
            if ch != ' ':
                g = Image.new('L', (int(w + fs), int(fs * 1.7))); ImageDraw.Draw(g).text((fs / 2, fs * 0.85), ch, font=f, fill=255, anchor='lm')
                g = g.rotate(rnd.uniform(-4, 4), Image.BICUBIC); bob = rnd.uniform(-.02, .02) * fs
                base.paste(255, (int(x - fs / 2), int(cy - fs * 0.85 + bob)), g)
                if drip:  # the sauce: down to about a third of the letter, with one or two runs
                    top = cy - fs * 0.36 + bob; lo = top + fs * 0.1
                    pts = [(x - 10, top - fs * .08)] + [(x - 10 + t * (w + 20) / 24, lo + math.sin(t / 24 * math.pi * 3 + i) * fs * 0.035) for t in range(25)] + [(x + w + 10, top - fs * .08)]
                    sd.polygon(pts, fill=255)
                    for d in range(rnd.choice([1, 1, 2])):
                        dx = x + w * (rnd.uniform(.2, .45) if d == 0 else rnd.uniform(.6, .85)); r = fs * rnd.uniform(.035, .05); L = fs * rnd.uniform(.08, .26)
                        sd.rectangle((dx - r, lo - r, dx + r, lo + L), fill=255); sd.ellipse((dx - r * 1.25, lo + L - r * 1.25, dx + r * 1.25, lo + L + r * 1.25), fill=255)
            x += w
    m = NP(base) > 127; k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    fat = lambda q, r: cv2.dilate(q.astype(np.uint8), k(max(1, r))) > 0
    shift = lambda q, dx, dy: np.roll(np.roll(q, dy, 0), dx, 1)
    out_r, in_r = int(fs * .075), int(fs * .02)
    img = np.zeros((H, W, 4), np.uint8); rim = fat(m, out_r) | shift(fat(m, out_r), 0, int(fs * .04)); img[rim] = (*DARK, 255)
    a, b = (RED, DEEP) if red else (GOLD, AMBER)
    img[m] = (*b, 255); face = m & shift(m, -int(fs * .012), -int(fs * .045)); img[face] = (*a, 255)
    if drip:
        s = (NP(sauce) > 127) & m; line = fat(s, in_r) & m & ~s; img[line] = (*DARK, 255); c, e = ((255, 140, 10), (225, 84, 6)) if red else ((255, 66, 16), (204, 24, 12))
        img[s] = (*e, 255); img[s & shift(s, 0, -int(fs * .03))] = (*c, 255)
        hi = s & shift(s, int(fs * .05), int(fs * .05)) & ~shift(s, int(fs * .075), int(fs * .07)); hi = cv2.morphologyEx(hi.astype(np.uint8), cv2.MORPH_OPEN, k(max(2, int(fs * .009)))) > 0
        img[hi] = (*WHITE, 255)
    im = Image.fromarray(img).resize(size, Image.LANCZOS); im.save(out); return im

def sign():  # (the board's own sign is made by make_board.py since Dec 26)
    """The multiplier sign: the frame's red plank with its yellow edge, a dark window for the number."""
    W, H, q = 600, 300, 3; im = Image.new('RGBA', (W * q, H * q)); d = ImageDraw.Draw(im); R = lambda a, r, f: d.rounded_rectangle([v * q for v in a], r * q, fill=f)
    R((8, 14, 592, 292), 34, DARK); R((20, 26, 580, 280), 25, (255, 201, 51)); R((32, 38, 568, 268), 17, DARK); R((38, 44, 562, 262), 13, (178, 12, 14)); R((38, 44, 562, 252), 13, (226, 24, 20))
    R((70, 108, 530, 250), 26, DARK); f = ImageFont.truetype(FONT, 46 * q)
    d.text((W / 2 * q, 77 * q), 'TOTAL MULTI', font=f, fill=(255, 225, 92), stroke_width=6 * q, stroke_fill=DARK, anchor='mm')
    for x in (58, 542): d.ellipse([(x - 11) * q, 66 * q, (x + 11) * q, 88 * q], fill=DARK); d.ellipse([(x - 7) * q, 70 * q, (x + 7) * q, 84 * q], fill=(176, 176, 186))
    im.resize((W, H), Image.LANCZOS).save(A + 'frame/plaque.png')

def sym(n, h): i = Image.open(f'{A}symbols/{n}.png').convert('RGBA'); i = i.crop(i.getbbox()); return i.resize((round(i.width * h / i.height), h), Image.LANCZOS)

def card(out, bg, parts, rays=None):
    """640 x 400: a piece of the scene, flat sun rays, then symbols (name, height, x, y, turn) back to front."""
    im = bg.resize((1280, 800), Image.LANCZOS).convert('RGBA')
    if rays:
        r = Image.new('RGBA', im.size); d = ImageDraw.Draw(r)
        for i in range(12):
            t = i * math.pi / 6; d.polygon([(640, 420), (640 + 1200 * math.cos(t), 420 + 1200 * math.sin(t)), (640 + 1200 * math.cos(t + .26), 420 + 1200 * math.sin(t + .26))], fill=rays)
        im.alpha_composite(r)
    for n, h, x, y, turn, *txt in parts:
        s = n if isinstance(n, Image.Image) else sym(n, h * 2)
        if isinstance(n, Image.Image): s = n.resize((round(n.width * h * 2 / n.height), h * 2), Image.LANCZOS)
        if txt:
            f = ImageFont.truetype(FONT, int(h * (.5 if len(txt[0]) < 5 else .42 if len(txt[0]) < 6 else .32))); ImageDraw.Draw(s).text((s.width * .42, s.height * .66), txt[0], font=f, fill=WHITE, stroke_width=10, stroke_fill=DARK, anchor='mm')
        s = s.rotate(turn, Image.BICUBIC, expand=True); im.alpha_composite(s, (max(0, int(x * 2 - s.width / 2)), max(0, int(y * 2 - s.height / 2))))
    im.convert('RGB').resize((640, 400), Image.LANCZOS).save(out, quality=90)

for i, (n, t) in enumerate([('nice', 'NICE!'), ('amazing', 'AMAZING!'), ('epic', 'EPIC!'), ('mega', 'MEGA HOT!'), ('insane', 'INSANE HEAT!'), ('max', 'MAX WIN!')]):
    lettering(t, (1400, 500), f'{A}banners/{n}.png', red=n in ('max', 'insane'), seed=i + 3)
for slot, t in {1: 'EXTRA|SPICY', 4: 'BOMB|BITE', 7: 'MEDIUM|HEAT', 8: 'EXTRA|HOT', 9: 'GHOST|PEPPER'}.items():
    lettering(t.replace('|', ' '), (1000, 300), f'{A}titles/feature-{slot}.png', red=slot == 9, seed=slot)
for tier, t in {4: 'MEDIUM|HEAT', 5: 'EXTRA|HOT', 6: 'GHOST|PEPPER'}.items(): lettering(t, (1000, 460), f'{A}titles/tier-{tier}.png', red=tier == 6, seed=tier + 3)
lettering('TOTAL WIN', (1000, 300), f'{A}titles/total-win.png', seed=5)
# sign() is off: the board's own sign comes from make_board.py
day, night = Image.open(S + 'scene-sunset.png').convert('RGB'), Image.open(S + 'scene-night.png').convert('RGB')
mid, stall = (368, 330, 1168, 830), (0, 380, 800, 880)
def face():
    g = Image.open(S + 'gator.png').convert('RGBA'); g = g.crop(g.getbbox()); return g.crop((0, 0, g.width, round(g.height * .62)))
R1, R2 = (255, 240, 150, 70), (170, 70, 255, 80)
card(A + 'cards/feature-1.jpg', day.crop(stall), [('L4', 130, 150, 120, 24), ('L2', 130, 500, 110, -18), ('S', 250, 325, 220, 0), ('L1', 150, 130, 300, -10), ('L5', 150, 530, 300, 14)], R1)
card(A + 'cards/feature-4.jpg', day.crop(mid), [('H2', 150, 80, 170, 10), ('H4', 150, 572, 160, -8), ('M', 185, 205, 205, 10, 'x25'), ('M', 185, 455, 205, -8, 'x100'), ('M', 215, 328, 215, 0, 'x8')], R1)
card(A + 'cards/feature-7.jpg', night.crop(mid), [('L3', 140, 110, 110, 12), ('L5', 140, 540, 110, -16), ('H3', 240, 210, 235, 6), ('M', 230, 450, 240, -6, 'x50')], R2)
card(A + 'cards/feature-8.jpg', night.crop(mid), [('L1', 170, 100, 110, 16), ('L1', 170, 550, 110, -16), ('H1', 330, 320, 205, 0), ('M', 180, 130, 290, 8, 'x15'), ('M', 180, 520, 290, -8, 'x250')], R2)
card(A + 'cards/feature-9.jpg', night.crop(mid), [('L4', 180, 90, 100, 12), ('L4', 180, 560, 100, -12), (face(), 350, 300, 225, 0), ('M', 200, 545, 290, -8, 'x2,500')], R2)
# (the intro films' stills stand here now, make_films.py) card(A + 'cards/callout-1.jpg', day.crop(mid), [('M', 200, 130, 250, 10, 'x50'), ('M', 200, 515, 250, -10, 'x500'), ('M', 270, 325, 200, 0, 'x2,500')], R1)
# (the intro films' stills stand here now, make_films.py) card(A + 'cards/callout-2.jpg', night.crop(mid), [('L4', 320, 325, 195, 0), ('M', 170, 120, 280, 8, 'x10'), ('M', 170, 530, 280, -8, 'x100')], R2)
