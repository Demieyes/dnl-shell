"""Ribbit Ronin: the menu cards, put together from the game's own art (free).
    python3 games/ribbit-ronin/source/tools/make_cards.py <folder with sl, id: the cut-out frames>     (repo root)"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw
SRC, G = sys.argv[1], 'games/ribbit-ronin/assets/'; W, H, Q = 640, 400, 2; INK = (20, 32, 42)
sc = {n: Image.open(G + f'backgrounds/{n}.jpg').convert('RGB') for n in ('base', 'bonus')}
sym = {n: Image.open(G + f'symbols/{n}.png').convert('RGBA') for n in ('H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'W', 'S')}
def frog(f): i = Image.open(f'{SRC}/{f}.png').convert('RGBA'); return i.crop(i.getbbox())
REST, HIT, UP = frog('id/000'), frog('sl/027'), frog('sl/036')
def scene(n, x=.5, y=.5, zoom=1.0):
    im = sc[n]; w = im.width / zoom; h = w * H / W; l, t = (im.width - w) * x, (im.height - h) * y; return im.crop((round(l), round(t), round(l + w), round(t + h))).resize((W * Q, H * Q), Image.LANCZOS).convert('RGBA')
def put(c, im, cx, foot, tall, turn=0):
    im = im.resize((round(im.width * tall * Q / im.height), round(tall * Q)), Image.LANCZOS); im = im.rotate(turn, Image.BICUBIC, expand=True) if turn else im; c.alpha_composite(im, (0, 0)) if False else c.paste(im, (round(cx * Q - im.width / 2), round(foot * Q - im.height)), im)
def tile(name, s):
    """a symbol on the board's own plate"""
    c = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(c)
    if name[0] == 'H': d.rounded_rectangle((2, 2, s - 3, s - 3), s * .17, (240, 180, 58)); d.rounded_rectangle((s * .05, s * .05, s * .95, s * .95), s * .14, (74, 20, 24))
    m = round(s * .9); c.alpha_composite(sym[name].resize((m, m), Image.LANCZOS), ((s - m) // 2,) * 2); return c
def board(names, cols, s):
    rows = len(names) // cols; p = round(s * .12); c = Image.new('RGBA', (cols * s + 2 * p, rows * s + 2 * p)); ImageDraw.Draw(c).rounded_rectangle((0, 0, c.width - 1, c.height - 1), s * .2, (16, 12, 18)); ImageDraw.Draw(c).rounded_rectangle((p * .45, p * .45, c.width - p * .45, c.height - p * .45), s * .16, (14, 36, 48), (190, 40, 36), max(2, round(p * .3)))
    for i, n in enumerate(names): c.alpha_composite(tile(n, s), (p + i % cols * s, p + i // cols * s))
    return c
def cut(c, a, b, wide=13, apart=7):
    """the picture falls in two along a line, a white blade between"""
    a, b = [(x * Q, y * Q) for x, y in (a, b)]; L = np.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; n = np.array((nx, ny)); far = 4000; d = np.array((b[0] - a[0], b[1] - a[1])) / L
    p0, p1 = np.array(a) - d * far, np.array(b) + d * far; out = Image.new('RGBA', c.size)
    for s in (1, -1):
        m = Image.new('L', c.size); ImageDraw.Draw(m).polygon([tuple(p0), tuple(p1), tuple(p1 + n * s * far), tuple(p0 + n * s * far)], fill=255); h = Image.new('RGBA', c.size); h.paste(c, (0, 0), Image.fromarray((np.array(m) / 255. * np.array(c.split()[3])).astype(np.uint8))); out.alpha_composite(h.transform(c.size, Image.AFFINE, (1, 0, -n[0] * s * apart * Q / 2, 0, 1, -n[1] * s * apart * Q / 2)))
    return out, (a, b, n)
import json, subprocess
GLYPHS = json.loads(subprocess.run(['node', '-e', "import('./games/ribbit-ronin/game.js').then(m=>console.log(JSON.stringify(m.default.digits.glyphs)))"], capture_output=True, text=True, check=True).stdout); SHEET = Image.open(G + 'ui/digits.png').convert('RGBA')
def number(text, tall):
    g = [GLYPHS[ch] for ch in text]; im = Image.new('RGBA', (sum(x[2] - 5 for x in g) + 5, 200)); at = 0
    for x, y, w, h in g: im.alpha_composite(SHEET.crop((x, y, x + w, y + h)), (at, y)); at += w - 5
    im = im.crop(im.getbbox()); return im.resize((round(im.width * tall * Q / im.height), round(tall * Q)), Image.LANCZOS)
def num(c, text, x, y, tall): i = number(text, tall); c.alpha_composite(i, (round(x * Q - i.width / 2), round(y * Q - i.height / 2)))
def blade(c, a, b, n, wide=13, gold=False):
    d = ImageDraw.Draw(c); t = np.linspace(0, 1, 40)
    for w, col in (((wide * 1.6 + 5, INK), (wide * 1.6, (246, 176, 33)), (wide * .7, (255, 246, 207))) if gold else ((wide + 5, INK), (wide, (255, 255, 255)))):
        e = np.sin(np.pi * t) * w * Q / 2; mid = np.array(a)[None] + (np.array(b) - np.array(a))[None] * t[:, None]; d.polygon([tuple(v) for v in np.concatenate([mid + n * e[:, None], (mid - n * e[:, None])[::-1]])], fill=col)
def cutboard(c, names, cols, s, x, y, lines, turn=0, gold=False):
    b = board(names, cols, s * Q); lay = Image.new('RGBA', c.size); lay.paste(b, (round(x * Q - b.width / 2), round(y * Q - b.height / 2)), b); marks = []
    for l in lines: lay, m = cut(lay, *l); marks.append(m)
    sh = Image.new('RGBA', c.size); sh.paste((10, 14, 20, 120), (0, round(7 * Q)), lay); c.alpha_composite(sh); c.alpha_composite(lay); [blade(c, *m, gold=gold and m is marks[-1]) for m in marks]
def save(c, name, size=(W, H)): os.makedirs(G + 'cards', exist_ok=True); c.convert('RGB').resize(size, Image.LANCZOS).save(G + f'cards/{name}.jpg', quality=92)
B = ['L4', 'L1', 'H3', 'L2', 'L5', 'H4', 'L3', 'L1', 'H2', 'L5', 'L2', 'L3']
def cards():
    c = scene('base', .5, .9, 1.5); [put(c, sym['S'], x, 330 + d, t, a) for x, d, t, a in ((112, 0, 190, 5), (528, 0, 190, -5), (320, 30, 240, 0))]; save(c, 'feature-1')
    c = scene('bonus', .25, .3, 1.35); put(c, REST, 470, 412, 350); [put(c, sym['S'], x, y, t, a) for x, y, t, a in ((92, 195, 158, 4), (262, 195, 158, -4), (92, 380, 158, -4), (262, 380, 158, 4))]; save(c, 'feature-2')
    c = scene('bonus', .8, .3, 1.35); put(c, UP, 470, 440, 440); [put(c, sym['S'], x, y, t, a) for x, y, t, a in ((75, 180, 128, 4), (215, 180, 128, -4), (75, 385, 128, -4), (215, 385, 128, 4), (345, 285, 128, 0))]; save(c, 'feature-3')
    c = scene('base', .9, .8, 1.4); cutboard(c, B[:12], 4, 88, 205, 200, [((400, 70), (10, 170)), ((400, 150), (10, 260)), ((400, 240), (10, 340))], gold=True); [num(c, t, x, y, 50) for t, x, y in (('x3', 95, 318), ('x5', 300, 268))]; put(c, HIT, 510, 405, 290); save(c, 'feature-4')
    c = scene('base', .9, .8, 1.4); cutboard(c, (B * 2)[:20], 5, 78, 220, 200, [((430, 20 + i * 76), (10, 76 + i * 76)) for i in range(5)], gold=True); [num(c, t, x, y, 50) for t, x, y in (('x2', 75, 372), ('x5', 215, 358), ('x10', 360, 342))]; put(c, HIT, 535, 405, 270); save(c, 'feature-5')
    c = scene('base', .9, .3, 1.3); cutboard(c, ['H1'] * 12, 4, 92, 205, 200, []); put(c, UP, 505, 440, 440); save(c, 'feature-6')
    c = scene('bonus', .6, .5, 1.3); cutboard(c, ['L4', 'L1', 'H3', 'L2', 'L5', 'H4', 'L3', 'L1', 'H2'], 3, 104, 185, 200, [((370, 90), (5, 310))]); put(c, HIT, 490, 405, 310); save(c, 'feature-7')
    c = scene('bonus', .6, .5, 1.3); cutboard(c, ['H1', 'L1', 'H3', 'L2', 'H1', 'H4', 'L3', 'L1', 'H1'], 3, 104, 185, 200, [((370, 60), (5, 330)), ((370, 335), (5, 90))]); put(c, UP, 500, 440, 430); save(c, 'feature-8')
    d = Image.open(G + 'decor/doors.webp').convert('RGBA'); c = d.crop((392, 80, 1528, 790)).resize((W * Q, H * Q), Image.LANCZOS); put(c, sym['S'], 82, 385, 150, 6); put(c, sym['S'], 558, 385, 150, -6); save(c, 'feature-9')
    c = scene('base', .9, .8, 1.4); cutboard(c, B[:12], 4, 88, 205, 200, [((400, 70), (10, 330))]); put(c, HIT, 510, 405, 300); save(c, 'callout-1')
    c = scene('bonus', .25, .3, 1.3); put(c, UP, 470, 440, 440); [put(c, sym['S'], x, y, t, a) for x, y, t, a in ((82, 250, 140, 5), (212, 350, 170, 0), (335, 235, 140, -5))]; save(c, 'callout-2')
cards()
