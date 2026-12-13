"""Dumpster Fire's painted numbers (assets/ui/digits.png) in the game's own lettering: Titan One, the
face of the logo and the menus, filled like the logo's FIRE (yellow top, orange, red-orange foot) with a red
inner edge and a dark outer edge. Prints the glyph cuts for game.js `digits`.

Usage: python3 make_digits.py <TitanOne.ttf> <out.png>
(Titan One is under the SIL Open Font License; @fontsource/titan-one ships it as .woff, which fontTools converts.)"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CHARS = '0123456789.,x$€¥'
SIZE = 120  # font size in px
OUT_EDGE, IN_EDGE = 9, 4  # dark outer and red inner outline widths
PAD = OUT_EDGE + 3

font = ImageFont.truetype(sys.argv[1], SIZE)
ascent, descent = font.getmetrics()
H = ascent + descent + 2 * PAD


def glyph(char):
    left, top, right, bottom = font.getbbox(char)
    w = right - left + 2 * PAD
    mask = Image.new('L', (w, H), 0)
    ImageDraw.Draw(mask).text((PAD - left, PAD), char, font=font, fill=255)
    m = np.asarray(mask, dtype=np.float32) / 255
    grow = lambda img, r: np.asarray(Image.fromarray((img * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1)), dtype=np.float32) / 255
    outer = grow(m, OUT_EDGE)
    inner = grow(m, IN_EDGE)
    ys = np.linspace(0, 1, H)[:, None]
    # the fill: pale yellow at the top, gold, orange, a red-orange foot (the logo's FIRE)
    stops = [(0.0, (255, 250, 170)), (0.32, (255, 214, 40)), (0.62, (255, 140, 20)), (1.0, (226, 58, 18))]
    fill = np.zeros((H, 1, 3), np.float32)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        k = np.clip((ys - a) / (b - a), 0, 1)[..., None]
        band = (ys >= a)[..., None] & (ys <= b)[..., None]
        fill = np.where(band, np.array(ca) * (1 - k) + np.array(cb) * k, fill)
    fill = np.broadcast_to(fill, (H, w, 3)).copy()
    # a soft shine across the upper third of each glyph
    shine = np.clip(1 - np.abs(ys - 0.3) / 0.12, 0, 1)[..., None] * 0.35
    fill = fill + (255 - fill) * shine
    # darker just inside the edge, so the letters read as rounded
    soft = np.asarray(mask.filter(ImageFilter.GaussianBlur(6)), dtype=np.float32) / 255
    fill *= (0.78 + 0.22 * np.clip(soft * 1.6, 0, 1))[..., None]
    rgb = np.zeros((H, w, 3), np.float32)
    rgb[:] = (58, 10, 4)  # dark outer edge
    rgb = np.where(inner[..., None] > 0.5, np.array((196, 32, 10), np.float32), rgb)  # red inner edge
    rgb = rgb * (1 - m[..., None]) + fill * m[..., None]
    alpha = np.clip(outer, 0, 1)
    out = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


images = [glyph(c) for c in CHARS]
width = sum(im.width for im in images) + 4 * (len(images) + 1)
sheet = Image.new('RGBA', (width, H + 4), (0, 0, 0, 0))
x = 4
cuts = {}
for char, im in zip(CHARS, images):
    a = np.asarray(im)[..., 3]
    rows = np.where(a.max(axis=1) > 0)[0]
    top, bottom = int(rows[0]), int(rows[-1]) + 1
    piece = im.crop((0, top, im.width, bottom))
    sheet.paste(piece, (x, 2 + top))
    cuts[char] = [x, 2 + top, im.width, bottom - top]
    x += im.width + 4
# trim the empty band above the tallest glyph and below the lowest
lo = min(c[1] for c in cuts.values()) - 2
hi = max(c[1] + c[3] for c in cuts.values()) + 2
sheet = sheet.crop((0, lo, sheet.width, hi))
cuts = {c: [v[0], v[1] - lo, v[2], v[3]] for c, v in cuts.items()}
sheet.save(sys.argv[2], optimize=False)
print(f'width: {sheet.width}, height: {sheet.height}')
print('glyphs: {' + ', '.join(f"{repr(c) if not c.isdigit() else c}: {v}" for c, v in cuts.items()) + '}')
