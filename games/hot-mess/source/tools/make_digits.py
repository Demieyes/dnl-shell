"""The painted numbers for every win amount (ui/digits.png): the bonus names' own sauce lettering, flat colours, no fades. Prints the cuts for game.js `digits`.
Run from the repo root: python3 games/hot-mess/source/tools/make_digits.py"""
from PIL import Image
src = open('games/hot-mess/source/tools/make_ui.py').read(); g = {}; exec(src[:src.index('def sign()')], g)
H, PAD, x, parts, cuts = 150, 4, 4, [], {}
for i, ch in enumerate('0123456789.,x+$€£¥ACXMRSGUDTB'):
    im = g['lettering'](ch, (300, H), '/tmp/glyph.png', seed=40 + i, drip=ch not in '.,x+')
    if ch == ',': im = Image.fromarray(__import__('numpy').roll(__import__('numpy').array(im), -14, 0))  # its tail runs past the foot
    l, t, r, b = im.getbbox(); c = im.crop((l, t, r, b))
    parts.append((c, x, t)); cuts[ch] = [x, t, c.width, c.height]; x += c.width + PAD
W = x; s = Image.new('RGBA', (W, H))
for c, px, t in parts: s.paste(c, (px, t))
s.save('games/hot-mess/assets/ui/digits.png'); print('width', W); print('{ ' + ', '.join(f"{k if k.isalnum() else repr(k)}: {v}" for k, v in cuts.items()) + ' }')
