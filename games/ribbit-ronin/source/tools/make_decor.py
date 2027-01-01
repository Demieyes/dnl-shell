"""Ribbit Ronin: the lily pad he stands on (cut from the upright painting) and six flat petals with the game's own ink line (free).
    python3 games/ribbit-ronin/source/tools/make_decor.py        (repo root)"""
import cv2, numpy as np
from PIL import Image, ImageDraw
G = 'games/ribbit-ronin/assets/'; INK = (20, 32, 42)
# the big pad: its green, grown by the painted ink line round it
p = cv2.imread(G + 'backgrounds/base.portrait.jpg'); y0, x0 = 2280, 290; c = p[y0:2560, x0:1150]; h = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
green = ((h[..., 0] > 28) & (h[..., 0] < 50) & (h[..., 1] > 120) & (h[..., 2] > 110)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(green); k = 1 + np.argmax(st[1:, 4]); m = (lab == k).astype(np.uint8)
m = np.pad(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), ((40, 60), (40, 40))); c = np.pad(c, ((40, 60), (40, 40), (0, 0))); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = cv2.drawContours(np.zeros_like(m), cs, -1, 1, -1)
# the painting's line meets grass and the picture's edge, so the same thick line is drawn round the green afresh: even at the top, a thick side below
e = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)); rim = cv2.dilate(m, e(13)); a = rim.copy()
for d in range(0, 20, 2): a |= np.roll(rim, d, 0)
o = np.zeros((*a.shape, 4), np.uint8); soft = cv2.GaussianBlur(m.astype(np.float32), (3, 3), 0)[..., None]; o[..., :3] = c[..., ::-1] * soft + np.array((4, 8, 6)) * (1 - soft); o[..., 3] = cv2.GaussianBlur(a.astype(np.float32) * 255, (5, 5), 0)
im = Image.fromarray(o); im = im.crop(im.getbbox()); im.save(G + 'decor/pad.webp', quality=92); print('pad', im.size)
# petals: a cherry petal, notched, two flat tones; six turns of it
S = 4; sheet = Image.new('RGBA', (768, 512))
def petal(wide, bend, tone):
    z = 256 * S; im = Image.new('RGBA', (z, z)); d = ImageDraw.Draw(im)
    bez = lambda p, n=40: [tuple(sum(c * np.array(q) for c, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p)) * z) for t in np.linspace(0, 1, n)]
    def side(k): return bez(((.5, .88), (.5 + k * wide * .9, .74), (.5 + k * wide * 1.35, .36), (.5 + k * wide * .55 + bend, .14))) + [((.5 + bend) * z, .25 * z)]
    shape = side(-1) + side(1)[::-1]; d.polygon(shape, fill=INK); d.line(shape + shape[:1], fill=INK, width=round(z * .075), joint='curve')
    d.polygon(shape, fill=tone[0]); d.polygon(side(1) + [(.5 * z, .88 * z)], fill=tone[1]); return im
for i, (w, b, turn) in enumerate(((.3, .02, 20), (.25, -.04, 75), (.19, .04, 130), (.31, 0, 190), (.22, -.04, 250), (.27, .03, 310))):
    q = petal(w, b, (((255, 190, 190), (244, 148, 156)) if i % 2 else ((255, 206, 198), (248, 164, 164)))).rotate(turn, Image.BICUBIC).resize((256, 256), Image.LANCZOS); sheet.alpha_composite(q, (i % 3 * 256, i // 3 * 256))
sheet.save(G + 'decor/petals.png'); print('petals', sheet.size)
