"""The big pictures of the card menu (cards/deck-N.jpg) for any game, from its own symbols and character: one hero on
flat two-colour sun rays with print dots, every piece cut out with a white line like a sticker (Dec 27 2026, from Hot Mess).
The recipe is games/<id>/source/deck.json:  { "<slot>": { "rays": ["#a", "#b", "#dots"], "art": [[name, height, x, y, turn], ...] } }
name is a symbol id, or "hero" (the character's poster; "hero:0.6" keeps the top 60 %). The canvas is 720 x 760; the
lettering covers the bottom quarter.   python3 tools/make-deck.py <id> [slot ...]"""
import json, math, sys
from PIL import Image, ImageColor, ImageDraw, ImageFilter
G = f'games/{sys.argv[1]}/'; A = G + 'assets/'; W, H, Q = 720, 760, 2

def ground(a, b, dot):
    im = Image.new('RGB', (W * Q, H * Q), a); d = ImageDraw.Draw(im); x, y = W * Q / 2, H * Q / 2
    for i in range(14):
        t = i * math.tau / 14 + .1; n = t + math.tau / 28
        d.polygon([(x, y), (x + 2600 * math.cos(t), y + 2600 * math.sin(t)), (x + 2600 * math.cos(n), y + 2600 * math.sin(n))], fill=b)
    for j in range(40):
        r = max(0, (j - 16) / 24) * 11
        if r > 1:
            for i in range(-1, 40): px, py = i * 38 + (j % 2) * 19, j * 38; d.ellipse((px - r, py - r, px + r, py + r), fill=dot)
    return im.convert('RGBA')

def art(name, h):
    n, _, keep = name.partition(':')
    # ("source/art/x.png": any picture of the game's own folder)
    s = Image.open(G + n if '/' in n else A + ('character/poster.png' if n == 'hero' else f'symbols/{n}.png')).convert('RGBA')
    s = s.crop(s.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    if keep: s = s.crop((0, 0, s.width, round(s.height * float(keep)))); s = s.crop(s.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    return s.resize((round(s.width * h * Q / s.height), h * Q), Image.LANCZOS)

def put(im, s, x, y, turn=0):
    pad = 60; c = Image.new('RGBA', (s.width + pad * 2, s.height + pad * 2)); c.alpha_composite(s, (pad, pad)); c = c.rotate(turn, Image.BICUBIC, expand=True)
    al = c.getchannel('A').point(lambda v: 255 if v > 90 else 0); fat = al.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(1.6))
    at = (round(x * Q - c.width / 2), round(y * Q - c.height / 2))
    for off, colour in (((14, 18), (20, 4, 12, 110)), ((0, 0), (255, 250, 236, 255))):
        lay = Image.new('RGBA', im.size); lay.paste(Image.new('RGBA', c.size, colour), (at[0] + off[0], at[1] + off[1]), fat); im.alpha_composite(lay)
    lay = Image.new('RGBA', im.size); lay.paste(c, at, c); im.alpha_composite(lay)

def words(lines, top, foot, ink):
    """The name in chunky letters: a light-to-dark face, a dark block under it, a light lip and a wet shine."""
    from PIL import ImageFont
    TW, TH, S = 800, 320, 2; n = len(lines); size = 400
    F = lambda z: ImageFont.truetype('/home/claude/fonts/TitanOne.ttf', z)
    while max(F(size).getlength(l) for l in lines) > (TW - 70) * S or size * .82 * n > (TH - 60) * S: size -= 4
    f = F(size); face = Image.new('L', (TW * S, TH * S)); d = ImageDraw.Draw(face); step = size * .84
    y0 = TH * S / 2 - step * (n - 1) / 2 - 6
    for i, l in enumerate(lines): d.text((TW * S / 2, y0 + i * step), l, font=f, fill=255, anchor='mm')
    grow = lambda im, r: im.filter(ImageFilter.GaussianBlur(r / 2)).point(lambda v: min(255, v * 9)) if r else im
    fat = grow(face, 17); block = Image.new('L', face.size)
    from PIL import ImageChops
    for k in range(0, 20, 2): block = ImageChops.lighter(block, ImageChops.offset(fat, 0, k))
    im = Image.new('RGBA', face.size); im.paste(ink + (255,), (0, 0), block)
    mid = tuple(round(top[c] * .45 + (255, 206, 40)[c] * .55) for c in range(3)); grad = Image.new('RGB', face.size); g = ImageDraw.Draw(grad)
    for y in range(face.height):  # each line has the whole run of colour
        k = min(1, max(0, ((y - (y0 - step / 2)) % step) / step)); g.line((0, y, face.width, y), fill=mid if k < .56 else foot)  # two flat tones with a hard edge, no fade
    im.paste(grad, (0, 0), face)
    inner = ImageChops.subtract(face, ImageChops.offset(face, 0, 7)); im.paste((255, 255, 255, 255), (0, 0), inner.point(lambda v: round(v * .75)))
    low = ImageChops.subtract(face, ImageChops.offset(face, 0, -8)); im.paste(ink + (255,), (0, 0), low.point(lambda v: round(v * .28)))
    return im.resize((TW, TH), Image.LANCZOS)

recipe = json.load(open(G + 'source/deck.json')); only = sys.argv[2:]; look = recipe.pop('letters', None); recipe.pop('pattern', None)
for slot, r in recipe.items():
    if only and slot not in only: continue
    if look and r.get('name'): words(r['name'], *[ImageColor.getrgb(c) for c in look]).save(f'{A}titles/deck-{slot}.png')
    im = ground(*[ImageColor.getrgb(c) for c in r['rays']])
    for name, h, x, y, *turn in r['art']: put(im, art(name, h), x, y, turn[0] if turn else 0)
    im.convert('RGB').resize((W, H), Image.LANCZOS).save(f'{A}cards/deck-{slot}.jpg', quality=90)
