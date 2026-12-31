"""The win numbers (assets/ui/digits.png, `digits` in game.js): polished gold with a chrome edge and a dark outline, shaded as solid
metal so they belong with the painted win titles.      python3 games/full-service/source/tools/make_digits.py      (repo root)"""
import re, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
G = 'games/full-service/'; H, S = 200, 3; f = ImageFont.truetype('/home/claude/fonts/TitanOne.ttf', int(H * S * .68)); el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2)
def ramp(stops, v): xs = [s[0] for s in stops]; return np.stack([np.interp(v, xs, [s[1][k] for s in stops]) for k in range(3)], -1)
GOLD = [(0, (255, 251, 205)), (.22, (255, 224, 96)), (.47, (255, 190, 34)), (.5, (176, 92, 8)), (.62, (232, 142, 14)), (.85, (255, 206, 60)), (1, (255, 240, 160))]
def glyph(ch):
    W = 330 * S; h = H * S; m = Image.new('L', (W, h)); d = ImageDraw.Draw(m)
    if ch in '.,x': d.text((W / 2, h * .45 + f.size * .36), ch, font=f, fill=255, anchor='ms')
    else: d.text((W / 2, h * .45), ch, font=f, fill=255, anchor='mm')
    m = (np.array(m) > 127).astype(np.uint8); rim = cv2.dilate(m, el(4 * S)); block = rim.copy()
    for k in range(1, 9 * S): block |= np.roll(rim, k, 0)
    o = np.zeros((h, W, 3)); a = cv2.GaussianBlur((cv2.dilate(block, el(4 * S)) * 255).astype(np.uint8), (0, 0), S * .5) / 255
    o[:] = (52, 14, 12); o[block > 0] = (128, 30, 22); y = np.arange(h)[:, None] * np.ones((1, W)); top, foot = h * .45 - f.size * .36, h * .45 + f.size * .36; v = np.clip((y - top) / (foot - top), 0, 1)
    def metal(mask, deep, tone):
        dist = np.minimum(cv2.distanceTransform(mask, cv2.DIST_L2, 5), deep) / deep; z = cv2.GaussianBlur((np.sin(dist * np.pi / 2) * deep).astype(np.float32), (0, 0), S * .9)
        gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1) / 8; n = np.sqrt(gx ** 2 + gy ** 2 + 1); light = (gx * .45 + gy * .85 + .35) / n
        shade = np.clip(.62 + light * .75, .25, 1.5)[..., None]; spark = np.clip((light - .72) / .25, 0, 1)[..., None]; c = tone * shade; return np.clip(c + (255 - c) * spark * .85, 0, 255)
    chrome = metal(rim, 4 * S, ramp([(0, (255, 255, 255)), (.45, (190, 205, 215)), (.55, (92, 108, 124)), (1, (214, 226, 232))], v)); face = metal(m, 9 * S, ramp(GOLD, v))
    e = cv2.GaussianBlur(m.astype(np.float32), (0, 0), S * .4)[..., None]; r = cv2.GaussianBlur(rim.astype(np.float32), (0, 0), S * .4)[..., None]
    groove = cv2.GaussianBlur((cv2.dilate(m, el(S)) - cv2.erode(m, el(S // 2))).astype(np.float32), (0, 0), S * .4)[..., None] * .75
    o = o * (1 - r) + chrome * r; o = o * (1 - e) + face * e; o = o * (1 - groove) + np.array((96, 40, 10)) * groove
    return Image.fromarray(np.dstack([o, a * 255]).clip(0, 255).astype(np.uint8)).resize((330, H), Image.LANCZOS)
x, parts, cuts = 4, [], {}
for ch in '0123456789.,x+$€£¥ACXMRSGUDTB':
    im = glyph(ch); l, t, q, b = im.getbbox(); parts.append((im.crop((l, t, q, b)), x, t)); cuts[ch] = [x, t, q - l, b - t]; x += q - l + 4
s = Image.new('RGBA', (x, H)); [s.paste(c, (a, t)) for c, a, t in parts]; s.save(G + 'assets/ui/digits.png')
line = f"	digits: {{ width: {x}, height: {H}, glyphs: {{ " + ', '.join(f"{k if k.isalnum() else repr(k)}: {v}" for k, v in cuts.items()) + ' } },\n'
p = G + 'game.js'; t = open(p).read(); t, n = re.subn(r"\tdigits: \{ width.*\n", lambda _: line, t); assert n == 1; t = t.replace('(tools/make-digits.py)', '(source/tools/make_digits.py)'); open(p, 'w').write(t); print(x)
