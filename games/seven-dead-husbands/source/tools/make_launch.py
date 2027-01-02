"""Seven Dead Husbands: every picture Engine's Media page asks for, from the game's own paintings, into release/seven-dead-husbands/media/.
    python3 games/seven-dead-husbands/source/tools/make_launch.py <poses folder> <LLM2D folder>      (repo root; poses as for make_cards.py)
The tile pictures go through Engine's own tile editor and carry no words or multipliers: each husband's plaque is under a black rose there."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
P, TOOL = sys.argv[1], sys.argv[2]; G, OUT = 'games/seven-dead-husbands/assets/', 'release/seven-dead-husbands/media/'; os.makedirs(OUT, exist_ok=True)
op = lambda p: Image.open(p).convert('RGBA')
def trim(i): return i.crop(i.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox())
def fit(i, w=None, h=None): k = w / i.width if w else h / i.height; return i.convert('RGBa').resize((round(i.width * k), round(i.height * k)), Image.LANCZOS).convert('RGBA')
def put(c, i, x, y, turn=0):
    """its middle at x, y"""
    if turn: i = i.convert('RGBa').rotate(turn, Image.BICUBIC, expand=True).convert('RGBA')
    l = Image.new('RGBA', c.size); l.paste(i, (round(x - i.width / 2), round(y - i.height / 2))); c.alpha_composite(l)
def scene(name, size, x=.5, y=.5, zoom=1.0):
    i = op(G + f'backgrounds/{name}.jpg'); k = max(size[0] / i.width, size[1] / i.height) * zoom; i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); l, t = round((i.width - size[0]) * x), round((i.height - size[1]) * y); return i.crop((l, t, l + size[0], t + size[1]))
pose = {n: trim(op(f'{P}/{n}.png')) for n in ('idle', 'pour', 'laugh')}; sym = lambda n: trim(op(G + f'symbols/{n}.png')); logo, sign, rose = trim(op(G + 'titles/logo.png')), trim(op(G + 'ui/sign-max.webp')), sym('L2')
def man(n, h):
    """a husband in his frame, a black rose laid over the empty plaque"""
    m = trim(op(f'{TOOL}/subjects/widow_symbols/layers/W{n}/body.png')); c = Image.new('RGBA', (m.width + 40, m.height + 60)); c.paste(m, (20, 0)); put(c, fit(rose, w=m.width * .46), c.width / 2, m.height * .89); return fit(trim(c), h=h)
def jpg(c, n): c.convert('RGB').save(f'{OUT}SevenDeadHusbands-{n}.jpg', quality=94, subsampling=0); print(n, c.size)
def png(c, n): c.save(f'{OUT}SevenDeadHusbands-{n}.png'); print(n, c.size)
empty = lambda s: Image.new('RGBA', s)
# the lobby tile: she laughs under the green moon, her husbands round her
def bright(i, aim=.47):
    """Engine's tile editor wants a background at 40% brightness or more: lifted in the middle tones, the colour kept rich (not its own grey Lighten)"""
    a = np.asarray(i.convert('RGB'), float) / 255; L = np.array([.2126, .7152, .0722]); lo, hi = .2, 1
    for _ in range(30): g = (lo + hi) / 2; lo, hi = (lo, g) if (a ** g @ L).mean() < aim else (g, hi)
    b = a ** g; l = (b @ L)[..., None]; b = np.clip(l + (b - l) * 1.45, 0, 1); return Image.fromarray((np.clip((b - .5) * 1.08 + .52, 0, 1) * 255).astype('uint8'))
jpg(bright(scene('bonus.portrait', (1200, 1600), y=.06, zoom=1.12)), 'Tile-BG')
c = empty((1200, 1600))
# (all seven in an arch round her; the lower two fifths are left to the title that Engine's editor writes there)
w = fit(pose['laugh'], h=2000); put(c, w, 590, 265 + w.height / 2)
for n, h, x, y, t in ((6, 290, 135, 190, 8), (3, 290, 425, 148, 3), (2, 290, 765, 148, -3), (1, 290, 1060, 190, -8), (5, 290, 130, 500, -4), (7, 290, 140, 810, -6), (4, 290, 1065, 825, 6)): put(c, man(n, h), x, y, t)
c = c.crop((0, 0, 1200, 1600)); png(c, 'Tile-FG')
jpg(bright(scene('bonus', (1920, 1080))), 'Wide-BG')
c = empty((1920, 1080))
# (Engine's editor marks the middle square as the focus: she stands there, the seven to either side)
for n, h, x, y, t in ((6, 340, 180, 215, 7), (3, 340, 505, 200, 3), (5, 340, 185, 600, -5), (2, 340, 1420, 215, -3), (1, 340, 1740, 215, -7), (7, 340, 1420, 610, 4), (4, 340, 1740, 615, 5)): put(c, man(n, h), x, y, t)
w = fit(pose['laugh'], h=1450); put(c, w, 890, 60 + w.height / 2); c = c.crop((0, 0, 1920, 1080))
png(c, 'Wide-FG')
# one by one
jpg(scene('base', (1920, 1080)), 'Background')
c = empty((1080, 1080)); put(c, fit(pose['idle'], h=1040), 540, 540); png(c, 'Character')
c = empty((1920, 640)); put(c, fit(logo, h=620), 960, 320); png(c, 'Logo')
c = scene('bonus.portrait', (1080, 1080), y=.05); w = fit(pose['laugh'], h=1240); put(c, w, 690, 110 + w.height / 2); put(c, fit(logo, w=470), 250, 280); put(c, man(7, 300), 170, 830, 7); put(c, man(1, 300), 430, 880, -4); jpg(c, 'Square')
c = scene('bonus', (1920, 640), y=.35)
for n, x, y, t in ((5, 830, 190, 5), (3, 1050, 350, -3), (4, 1270, 200, 4), (7, 1490, 370, -4), (2, 1730, 220, 5)): put(c, man(n, 300), x, y, t)
w = fit(pose['laugh'], h=1000); put(c, w, 420, 30 + w.height / 2); jpg(c, 'Promo-banner')
for n, name in {'S': 'Coffin-Bonus', 'H1': 'Emerald-Ring', 'H2': 'Poison', 'H3': 'Martini', 'H4': 'Pocket-Watch', 'L1': 'Pearls', 'L2': 'Black-Rose', 'L3': 'Cigar', 'L4': 'Love-Letter'}.items():
    i = sym(n); c = empty((1080, 1080)); put(c, fit(i, w=1000) if i.width > i.height else fit(i, h=1000), 540, 540); png(c, f'Symbol-{name}')
for n, name in {1: 'Banker', 2: 'Hunter', 3: 'Dancer', 4: 'Driver', 5: 'Magician', 6: 'Strongman', 7: 'Captain'}.items(): c = empty((1080, 1080)); put(c, man(n, 1000), 540, 540); png(c, f'Wild-{name}')
# the six things one can buy, 2:1, as on the menu's cards
def buy(name, bg, items, x=.5, y=.5, zoom=1.0):
    c = scene(bg, (1920, 960), x, y, zoom)
    for i, a, b, t in items: put(c, i, a, b, t)
    png(c.convert('RGB'), 'Buy-' + name)
her = lambda p, h, x, top: (fit(pose[p], h=h), x, top + h / 2, 0)
buy('Extra-Coffins', 'base', [(fit(sym('S'), h=520), 560, 540, 12), (fit(sym('S'), h=520), 1380, 540, -12), (fit(sym('S'), h=700), 960, 470, 0)])
buy('One-for-the-Road', 'base', [her('pour', 1500, 700, 60), (man(1, 560), 1290, 470, -5), (man(4, 430), 1660, 590, 6)])
buy('Last-Call', 'base', [(man(2, 480), 330, 360, 7), (man(3, 480), 1590, 360, -7), (man(5, 500), 600, 600, 4), (man(7, 500), 1320, 600, -4), (man(6, 680), 960, 470, 0)])
buy('The-Funeral', 'bonus', [her('idle', 1500, 620, 60), (man(7, 600), 1330, 480, -5)])
buy('The-Wake', 'bonus', [her('laugh', 1500, 960, 60), (man(5, 480), 330, 420, 7), (man(3, 480), 1480, 330, -6), (man(2, 480), 1680, 640, 5)])
buy('The-Will', 'base', [(fit(sym('L4'), h=560), 960, 470, 5), (fit(sym('H2'), h=420), 470, 600, 9), (fit(sym('H1'), h=400), 1470, 610, -8)])
# the trailer's last picture, lying and standing
c = scene('bonus', (1920, 1080)); w = fit(pose['laugh'], h=1330); put(c, w, 480, 90 + w.height / 2); put(c, fit(logo, h=600), 1330, 350); put(c, fit(sign, w=640), 1330, 810); jpg(c, 'End-card')
c = scene('bonus.portrait', (1080, 1920)); w = fit(pose['laugh'], h=1250); put(c, fit(logo, w=760), 540, 390); put(c, fit(sign, w=560), 540, 860); put(c, w, 540, 1010 + w.height / 2); jpg(c, 'End-card-tall')
