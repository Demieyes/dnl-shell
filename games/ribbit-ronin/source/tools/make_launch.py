"""Ribbit Ronin: every picture Engine's Media page asks for, from the game's own art (free), into release/ribbit-ronin/media/.
    python3 tools/make-media.py ribbit-ronin && python3 games/ribbit-ronin/source/tools/make_launch.py <folder with the cut-out frames: sl, id>      (repo root)
The four tile pictures (tools/make-media.py) go through Engine's own tile editor; these are uploaded as they are."""
import sys, os, runpy
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
SRC, G, OUT = sys.argv[1], 'games/ribbit-ronin/assets/', 'release/ribbit-ronin/media/'; os.makedirs(OUT, exist_ok=True); op = lambda p: Image.open(p).convert('RGBA'); trim = lambda i: i.crop(i.getbbox())
frog = trim(op('release/ribbit-ronin/media-source/character.png')); pad = op(G + 'decor/pad.webp'); logo = trim(op(G + 'titles/logo.png')); sign = trim(op(G + 'ui/sign-max.webp'))
def fit(i, w=None, h=None): k = w / i.width if w else h / i.height; return i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS)
def put(c, i, x, foot, edge=0):
    """i with its middle at x and its foot at `foot`; edge: a hard ink line round it"""
    lay = Image.new('RGBA', c.size); lay.paste(i, (round(x - i.width / 2), round(foot - i.height))); c.alpha_composite(lay)
def scene(name, size, x=.5, y=.5, zoom=1.0):
    i = op(G + f'backgrounds/{name}.jpg'); k = max(size[0] / i.width, size[1] / i.height) * zoom; i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); l, t = round((i.width - size[0]) * x), round((i.height - size[1]) * y); return i.crop((l, t, l + size[0], t + size[1]))
def him(c, x, foot, tall, wide=1.45):
    """he stands on his pad"""
    f = fit(frog, h=tall); p = fit(pad, w=f.width * wide); put(c, p, x, foot + p.height * .46); put(c, f, x, foot)
def jpg(c, n): c.convert('RGB').save(f'{OUT}RibbitRonin-{n}.jpg', quality=94, subsampling=0); print(n, c.size)
def png(c, n): c.save(f'{OUT}RibbitRonin-{n}.png'); print(n, c.size)
# the scene with nobody in it
jpg(scene('base', (1920, 1080)), 'Background')
# him, whole, on nothing
c = Image.new('RGBA', (1080, 1080)); put(c, fit(frog, h=1020), 540, 1050); png(c, 'Character')
c = Image.new('RGBA', (1920, 640)); put(c, fit(logo, h=620), 960, 630); png(c, 'Logo')
c = scene('base.portrait', (1080, 1080), y=.42); him(c, 735, 990, 620); put(c, fit(logo, w=570), 320, 425); jpg(c, 'Square')
c = scene('base', (1920, 640), y=.62); him(c, 1490, 600, 590); jpg(c, 'Promo-banner')
# every symbol on its own (the high ones on the plate they have in the game)
for n, name in {'W': 'Wild', 'S': 'Bonus', 'H1': 'Helmet', 'H2': 'Sword', 'H3': 'Fan', 'H4': 'Gourd', 'L1': 'Fox', 'L2': 'Crane', 'L3': 'Carp', 'L4': 'Rabbit', 'L5': 'Turtle'}.items():
    c = Image.new('RGBA', (1080, 1080)); i = trim(op(G + f'symbols/{n}.png')); m = 760 if n[0] == 'H' else 1000
    if n[0] == 'H': d = ImageDraw.Draw(c); d.rounded_rectangle((30, 30, 1049, 1049), 175, (240, 180, 58)); d.rounded_rectangle((78, 78, 1001, 1001), 140, (74, 20, 24))
    i = fit(i, w=m) if i.width > i.height else fit(i, h=m); put(c, i, 540, 540 + i.height / 2); png(c, f'Symbol-{name}')
# the six things one can buy, 2:1: the menu cards' own pictures (make_cards.py) drawn again at three times the size, a little smaller in a wider scene
src = open('games/ribbit-ronin/source/tools/make_cards.py').read().replace('W, H, Q = 640, 400, 2', 'W, H, Q = 640, 320, 3').replace('\ncards()\n', '\n'); m = {'__name__': 'cards'}; argv, sys.argv = sys.argv, ['x', SRC]; exec(compile(src, 'cards', 'exec'), m); sys.argv = argv
K, DX = .8, 64; P, CB, NB = m['put'], m['cutboard'], m['num']
m['put'] = lambda c, i, x, foot, tall, turn=0: P(c, i, DX + x * K, foot * K, tall * K, turn)
m['cutboard'] = lambda c, n, cols, s, x, y, lines, **k: CB(c, n, cols, round(s * K), DX + x * K, y * K, [tuple((DX + a * K, b * K) for a, b in l) for l in lines], **k)
m['num'] = lambda c, t, x, y, tall: NB(c, t, DX + x * K, y * K, tall * K)
NAMES = {'feature-4': 'Triple-Cut', 'feature-5': 'Five-Blades', 'feature-6': 'Max-Ribbit', 'feature-7': 'Swamp-Duel', 'feature-8': 'Double-Edge', 'feature-9': 'Mystery-Scroll'}
def save(c, name, size=None):
    if name in NAMES: png(c.convert('RGB'), 'Buy-' + NAMES[name])
m['save'] = save; m['cards']()
# the trailer's last picture, lying and standing
c = scene('base', (1920, 1080)); him(c, 1440, 950, 800); put(c, fit(logo, w=900), 640, 690); put(c, fit(sign, w=640), 640, 890); jpg(c, 'End-card')
c = scene('base.portrait', (1080, 1920)); him(c, 560, 1690, 840); put(c, fit(logo, w=880), 540, 640); put(c, fit(sign, w=640), 540, 820); jpg(c, 'End-card-tall')
# the wide tile's own figure (tools/make-media.py) stands on the pad too
f = op(OUT + 'RibbitRonin-Wide-FG.png')
if not os.path.exists(OUT + 'pad-done'):
    b = f.getbbox(); c = Image.new('RGBA', f.size); q = fit(pad, w=(b[2] - b[0]) * 1.25); put(c, q, (b[0] + b[2]) / 2, min(f.height - 4, b[3] + q.height * .46)); c.alpha_composite(f); c.save(OUT + 'RibbitRonin-Wide-FG.png'); open(OUT + 'pad-done', 'w').write('')
