"""The big pictures of the bonus menu (cards/deck-N.jpg): one hero from the game's own art on flat two-colour sun rays
with print dots. The lettering (titles/feature-N.png) is laid over them by the menu.
Run from the repo root: python3 games/hot-mess/source/tools/make_deck.py"""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A, S = 'games/hot-mess/assets/', 'games/hot-mess/source/'
W, H, Q = 720, 760, 2
FONT, DARK = '/home/claude/fonts/TitanOne.ttf', (52, 6, 4)

def ground(a, b, dot, cx=.5, cy=.5):
    im = Image.new('RGB', (W * Q, H * Q), a); d = ImageDraw.Draw(im); x, y = W * Q * cx, H * Q * cy
    for i in range(14):
        t = i * math.tau / 14 + .1; n = t + math.tau / 28
        d.polygon([(x, y), (x + 2600 * math.cos(t), y + 2600 * math.sin(t)), (x + 2600 * math.cos(n), y + 2600 * math.sin(n))], fill=b)
    for j in range(40):  # print dots, growing toward the foot
        r = max(0, (j - 16) / 24) * 11
        if r > 1:
            for i in range(-1, 40): px, py = i * 38 + (j % 2) * 19, j * 38; d.ellipse((px - r, py - r, px + r, py + r), fill=dot)
    return im.convert('RGBA')

def art(n, h, text=None):
    s = Image.open(f'{A}symbols/{n}.png').convert('RGBA'); s = s.crop(s.getbbox()); s = s.resize((round(s.width * h * Q / s.height), h * Q), Image.LANCZOS)
    if text:
        f = ImageFont.truetype(FONT, int(h * Q * (.26 if len(text) < 4 else .22 if len(text) < 5 else .165)))
        ImageDraw.Draw(s).text((s.width * .42, s.height * .66), text, font=f, fill='white', stroke_width=int(h * Q * .022), stroke_fill=DARK, anchor='mm')
    return s

def put(im, s, x, y, turn=0):
    """A white cut-out line round the piece and a flat shadow, as a sticker."""
    pad = 60; c = Image.new('RGBA', (s.width + pad * 2, s.height + pad * 2)); c.alpha_composite(s, (pad, pad)); c = c.rotate(turn, Image.BICUBIC, expand=True)
    al = c.getchannel('A').point(lambda v: 255 if v > 90 else 0); fat = al.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(1.6))
    at = (round(x * Q - c.width / 2), round(y * Q - c.height / 2))
    lay = Image.new('RGBA', im.size); lay.paste(Image.new('RGBA', c.size, (40, 4, 2, 110)), (at[0] + 14, at[1] + 18), fat); im.alpha_composite(lay)
    lay = Image.new('RGBA', im.size); lay.paste(Image.new('RGBA', c.size, (255, 250, 236, 255)), at, fat); im.alpha_composite(lay)
    lay = Image.new('RGBA', im.size); lay.paste(c, at, c); im.alpha_composite(lay)

def save(im, n): im.convert('RGB').resize((W, H), Image.LANCZOS).save(f'{A}cards/deck-{n}.jpg', quality=90)

im = ground((255, 122, 26), (255, 176, 46), (240, 84, 16)); put(im, art('L4', 190), 130, 175, 20); put(im, art('L2', 190), 600, 165, -18); put(im, art('L5', 180), 96, 480, 16); put(im, art('L1', 190), 628, 470, -14); put(im, art('S', 400), 360, 330); save(im, 1)
im = ground((242, 52, 30), (255, 112, 34), (206, 26, 18)); put(im, art('M', 270, 'x25'), 135, 180, 12); put(im, art('M', 270, 'x100'), 590, 185, -8); put(im, art('M', 400, 'x250'), 350, 390, 2); save(im, 4)
im = ground((20, 146, 132), (46, 196, 158), (12, 112, 110)); put(im, art('M', 200, 'x10'), 632, 470, -8); put(im, art('L2', 180), 606, 165, -14); put(im, art('L3', 180), 118, 170, 14); put(im, art('M', 200, 'x5'), 112, 470, 12); put(im, art('H3', 420), 365, 335, 3); save(im, 7)
im = ground((255, 184, 20), (255, 218, 70), (246, 140, 12)); put(im, art('L1', 230), 120, 240, 22); put(im, art('L1', 230), 606, 240, -22); put(im, art('M', 210, 'x50'), 110, 480, 8); put(im, art('M', 200, 'x100'), 628, 480, -6); put(im, art('H1', 500), 362, 345); save(im, 8)
im = ground((96, 30, 158), (142, 58, 214), (66, 14, 120)); g = Image.open(S + 'gator.png').convert('RGBA'); g = g.crop(g.getbbox()); g = g.crop((0, 0, g.width, round(g.height * .66))); g = g.resize((round(g.width * 590 * Q / g.height), 590 * Q), Image.LANCZOS)
put(im, art('L4', 210), 110, 180, 16); put(im, art('L4', 190), 632, 170, -14); put(im, g, 350, 475); put(im, art('M', 220, 'x2,500'), 605, 500, -8); save(im, 9)
