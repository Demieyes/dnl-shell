"""Painted win numbers for a game (assets/ui/digits.png) and their cuts (`digits` in game.js), in flat colours with a hand-cut pattern.
  python3 tools/make-digits.py <id>      reads games/<id>/source/deck.json: "letters" [light, dark, ink] and "pattern": gold | weave | chrome"""
import json, re, sys
import cv2, numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont
G = f'games/{sys.argv[1]}/'; r = json.load(open(G + 'source/deck.json')); top, foot, ink = [np.array(ImageColor.getrgb(c)) for c in r['letters']]; pat = r.get('pattern', 'gold')
H, S = 150, 4; f = ImageFont.truetype('/home/claude/fonts/TitanOne.ttf', 150 * S * 68 // 100); el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
def glyph(ch, i):
    W = 240 * S; m = Image.new('L', (W, H * S)); ImageDraw.Draw(m).text((W / 2, H * S * .46), ch, font=f, fill=255, anchor='mm' if ch not in '.,x+' else 'mm') if ch not in '.,x' else ImageDraw.Draw(m).text((W / 2, H * S * .46 + f.size * .36), ch, font=f, fill=255, anchor='ms')
    m = np.array(m.rotate(((i * 37) % 7 - 3) * .8, Image.BICUBIC, center=(W / 2, H * S / 2))) > 127; y, x = np.mgrid[:H * S, :W]
    fat = cv2.dilate(m.astype(np.uint8), el(8 * S)) > 0; block = fat.copy()
    for k in range(1, 8 * S, 2): block |= np.roll(fat, k, 0)
    o = np.zeros((H * S, W, 4), np.uint8); o[block] = (*ink, 255); mid = H * S * .5
    if pat == 'chrome': o[m] = (*foot, 255); a = m & (y < mid + np.sin(x / 38) * 14); o[a] = (*top, 255); o[m & (abs(y - mid - np.sin(x / 38) * 14) < 2.2 * S)] = (*ink, 255)
    elif pat == 'weave':  # straw: over and under, each strand with its own dark side
        c = 15 * S; o[m] = (*foot, 255); u, v = (x + y) % c, (x - y) % c; over = ((x + y) // c + (x - y) // c) % 2 == 0
        o[m & over & (u > c * .22)] = (*top, 255); o[m & ~over & (v > c * .3)] = (*(top * .45 + foot * .55).astype(int), 255); o[m & ((u < 1.5 * S) | (v < 1.5 * S))] = (*(foot * .62).astype(int), 255)
    else: o[m] = (*foot, 255); o[m & np.roll(m, -7 * S, 0) & np.roll(m, -3 * S, 1)] = (*(top * .35 + np.array((255, 206, 40)) * .65).astype(int), 255)
    lip = m & ~np.roll(m, 3 * S, 0); o[lip] = (255, 250, 226, 255)
    e = cv2.erode(m.astype(np.uint8), el(int(3.2 * S))) > 0; hi = e & ~np.roll(np.roll(e, 5 * S, 0), 4 * S, 1) & (y < mid); hi = cv2.morphologyEx(hi.astype(np.uint8), cv2.MORPH_OPEN, el(S)) > 0
    if pat != 'weave': o[hi] = (255, 255, 255, 255)
    return Image.fromarray(o).resize((240, H), Image.LANCZOS)
x, parts, cuts = 4, [], {}
for i, ch in enumerate('0123456789.,x+$€£¥ACXMRSGUDTB'):
    im = glyph(ch, i); l, t, q, b = im.getbbox(); parts.append((im.crop((l, t, q, b)), x, t)); cuts[ch] = [x, t, q - l, b - t]; x += q - l + 4
s = Image.new('RGBA', (x, H)); [s.paste(c, (a, t)) for c, a, t in parts]; s.save(G + 'assets/ui/digits.png')
line = f"	digits: {{ width: {x}, height: {H}, glyphs: {{ " + ', '.join(f"{k if k.isalnum() else repr(k)}: {v}" for k, v in cuts.items()) + ' } },\n'
p = G + 'game.js'; t = open(p).read(); t = re.sub(r"\tdigits: \{ width.*\n", '', t); t = t.replace('\thud: {', '\t// the painted win numbers (tools/make-digits.py)\n' * ('painted win numbers' not in t) + line + '\thud: {', 1); assert 'digits: {' in t; open(p, 'w').write(t); print(sys.argv[1], x)
