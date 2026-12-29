"""The board's frame (frame/reels.png) and the menu's nine-slice (ui/deck-frame.webp), drawn flat to match the symbols (Dec 27 2026):
plank beams with a gold inner lip, rope ties, and gold corner plates with the skull of the new flag.  Run from the repo root."""
import math
from PIL import Image, ImageDraw
A = 'games/captain-squawk/assets/'; Q = 3
INK, WOOD, SHADE, LIGHT, GOLD, DEEP, PALE, CREAM = (38, 12, 10), (176, 84, 34), (140, 60, 24), (206, 110, 48), (255, 196, 32), (224, 140, 16), (255, 226, 120), (255, 240, 206)
# the skull and bones, cut out of the new flag: the light parts only
# (29 Dec 2026: taken from source/frame-skull.png, the plate as first drawn, since the flag symbol now carries the word WILD)
w = Image.open('games/captain-squawk/source/frame-skull.png').convert('RGB'); w = w.resize((w.width * 4, w.height * 4), Image.LANCZOS); sk = Image.new('RGBA', w.size); px, out = w.load(), sk.load()
for y in range(w.height):
    for x in range(w.width):
        r, g, b = px[x, y]
        if min(r, g, b) > 170: out[x, y] = (*CREAM, 255)
sk = sk.crop(sk.getbbox())
def beam(d, x0, y0, x1, y1, side, seed):
    """a plank from (x0,y0) to (x1,y1); side = where the board is: 'b','t','l','r'"""
    flat = side in 'tb'; R = lambda a, f: d.rectangle([v * Q for v in a], fill=f)
    R((x0, y0, x1, y1), INK); o = 5; R((x0 + o, y0 + o, x1 - o, y1 - o), WOOD); L = (x1 - x0) if flat else (y1 - y0); T = (y1 - y0) if flat else (x1 - x0)
    P = (lambda u, v: ((x0 + u) * Q, (y0 + v) * Q)) if flat else (lambda u, v: ((x0 + v) * Q, (y0 + u) * Q))
    near = side in 'bl' and flat or side == 'r'; near = {'t': True, 'b': False, 'l': True, 'r': False}[side]  # the gold lip is on the board's side
    a, b = (T - 17, T - 5) if near else (5, 17); wood = (5, T - 21) if near else (21, T - 5)
    for q, (u, k) in enumerate([(i * 190 + 60 + (seed * 53 + i * 31) % 70, (i + seed) % 3) for i in range(int(L // 190) + 1)]):  # long flat splinters of shade and light
        v = wood[0] + (wood[1] - wood[0]) * (.25 + .28 * k); d.polygon([P(u - 58, v), P(u, v - 4), P(u + 70, v + 1), P(u + 4, v + 5)], fill=SHADE if q % 2 else LIGHT)
    lo = (wood[1] - 6, wood[1]); d.polygon([P(5, lo[0]), P(L - 5, lo[0]), P(L - 5, lo[1]), P(5, lo[1])], fill=SHADE)
    d.polygon([P(5, a - 4 if near else b), P(L - 5, a - 4 if near else b), P(L - 5, a if near else b + 4), P(5, a if near else b + 4)], fill=INK)
    d.polygon([P(5, a), P(L - 5, a), P(L - 5, b), P(5, b)], fill=DEEP); d.polygon([P(5, a), P(L - 5, a), P(L - 5, a + 7), P(5, a + 7)], fill=GOLD)
    mid = (wood[0] + wood[1]) / 2; return P, L, mid, wood
def nail(d, p, r=9): x, y = p; d.ellipse([x - (r + 4) * Q, y - (r + 4) * Q, x + (r + 4) * Q, y + (r + 4) * Q], fill=INK); d.ellipse([x - r * Q, y - r * Q, x + r * Q, y + r * Q], fill=DEEP); d.ellipse([x - r * Q, y - (r + 1) * Q, x + (r - 3) * Q, y + (r - 5) * Q], fill=GOLD)
def tie(d, P, u, T):
    """three turns of rope round the beam"""
    for k in (-1, 0, 1):
        c = [P(u + k * 17 - 11, -7), P(u + k * 17 + 11, -7), P(u + k * 17 + 11, T + 7), P(u + k * 17 - 11, T + 7)]; xs, ys = [p[0] for p in c], [p[1] for p in c]; box = [min(xs), min(ys), max(xs), max(ys)]
        d.rounded_rectangle(box, 9 * Q, fill=INK); i = 4 * Q; d.rounded_rectangle([box[0] + i, box[1] + i, box[2] - i, box[3] - i], 6 * Q, fill=(222, 178, 104))
        flat = P(1, 0)[0] != P(0, 0)[0]
        for t in range(1, 5):
            f = t / 5; y = box[1] + (box[3] - box[1]) * f; x = box[0] + (box[2] - box[0]) * f
            d.line([(box[0] + i, y + 9), (box[2] - i, y - 9)] if flat else [(x - 9, box[1] + i), (x + 9, box[3] - i)], fill=(150, 100, 44), width=3 * Q)
def plate(im, cx, cy, r):
    d = ImageDraw.Draw(im); ring = lambda k, f: d.polygon([((cx + (r * k + r * .07 * math.cos(6 * t)) * math.cos(t)) * Q, (cy + (r * k + r * .07 * math.cos(6 * t)) * math.sin(t)) * Q) for t in [i * math.tau / 180 for i in range(180)]], fill=f)
    ring(1, INK); ring(.91, DEEP); cy -= r * .03; ring(.87, GOLD); cy += r * .03; ring(.7, INK); ring(.63, (122, 26, 26)); s = sk.resize((round(r * 1.12 * Q), round(r * 1.12 * Q * sk.height / sk.width)), Image.LANCZOS); im.alpha_composite(s, (round(cx * Q - s.width / 2), round(cy * Q - s.height / 2)))
def frame(W, H, l, t, r, b, th, rad, extras=True):
    """opening l,t,r,b; beams th thick; corner plates rad"""
    im = Image.new('RGBA', (W * Q, H * Q)); d = ImageDraw.Draw(im)
    for n, (box, side) in enumerate((((l - th, t - th * .5, l, b + th * .5), 'l'), ((r, t - th * .5, r + th, b + th * .5), 'r'), ((l - th * .6, t - th, r + th * .6, t), 't'), ((l - th * .6, b, r + th * .6, b + th), 'b'))):
        P, L, mid, wood = beam(d, *box, side, n)
        if extras:
            for f in (.14, .86): nail(d, P(L * f, mid))
            for f in ((.3, .7) if side in 'tb' else (.5,)): tie(d, P, L * f, th)
    # nothing sticks out past the beams except the corner plates (a wood splinter used to poke out under the bottom corners)
    keep = Image.new('L', im.size, 0); k = ImageDraw.Draw(keep); k.rectangle([(l - th - 8) * Q, (t - th - 8) * Q, (r + th + 8) * Q, (b + th + 8) * Q], fill=255)
    im.putalpha(Image.composite(im.getchannel('A'), keep, keep))
    for x in (l - th / 2, r + th / 2):
        for y in (t - th / 2, b + th / 2): plate(im, x, y, rad)
    return im.resize((W, H), Image.LANCZOS)
# 29 Dec 2026: 20 px more room each side and 8 below, so the corner plates are whole (they were cut flat by the picture's edge)
frame(1360, 1132, 104, 102, 1258, 1024, 62, 62).save(A + 'frame/reels.png')
frame(400, 400, 108, 108, 292, 292, 66, 62, extras=False).save(A + 'ui/deck-frame.webp', lossless=True)
