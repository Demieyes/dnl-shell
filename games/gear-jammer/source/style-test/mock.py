"""The style test put together: the test symbols cut out and set on the trailer. python3 mock.py"""
import random, numpy as np, cv2
from PIL import Image, ImageFilter
s = np.array(Image.open('symbols.png').convert('RGB')).astype(np.int16); g = s[..., 1] - np.maximum(s[..., 0], s[..., 2])
a = np.clip((150 - g) / 90, 0, 1); spill = np.maximum(g, 0); a[450:592, 880:1018] = 1  # the green gem is not background
near = cv2.dilate((a < .9).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; s[..., 1] -= np.where(near, spill, 0).astype(np.int16)
im = Image.fromarray(np.dstack([s.clip(0, 255), a * 255]).astype(np.uint8), 'RGBA')
box = {'H1': (40, 15, 385, 375), 'H2': (415, 15, 760, 375), 'H3': (800, 15, 1110, 375), 'H4': (1145, 15, 1500, 375), 'L1': (70, 395, 350, 655), 'L2': (440, 395, 720, 655), 'L3': (810, 395, 1095, 655), 'L4': (1180, 395, 1465, 655), 'L5': (60, 700, 355, 965), 'W': (405, 670, 720, 1005), 'S': (770, 670, 1135, 1005)}
TINT = {'L1': (255, 120, 120), 'L2': (255, 178, 96), 'L3': (120, 240, 130), 'L4': (125, 205, 255), 'L5': (208, 140, 255)}
def sym(n, k=88):
    q = im.crop(box[n])
    if n in TINT: v = np.array(q).astype(np.float32); v[..., :3] = np.clip(v[..., :3] * np.array(TINT[n]) / 255 * 1.08, 0, 255); q = Image.fromarray(v.astype(np.uint8), 'RGBA')
    q = q.crop(q.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox()); f = min(k / q.height, (k + 22) / q.width); return q.resize((round(q.width * f), round(q.height * f)), Image.LANCZOS)
o = Image.open('scene.png').convert('RGBA'); random.seed(7)
grid = ['H1 L2 L3 H4 L1 H2'.split(), 'L5 H3 W L4 H1 L2'.split(), 'L1 L4 H2 S L3 H4'.split(), 'H4 H1 L5 L2 H3 L1'.split(), 'L3 L2 H4 L1 L5 H1'.split()]
x0, y0, W, H = 58, 206, 846, 478
for r, row in enumerate(grid):
    for c, n in enumerate(row):
        q = sym(n); x, y = x0 + (c + .5) * W / 6, y0 + (r + .5) * H / 5; sh = Image.new('RGBA', o.size); p = (round(x - q.width / 2), round(y - q.height / 2)); sh.paste((0, 0, 10, 150), (p[0] + 2, p[1] + 5), q.getchannel('A')); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3))); o.alpha_composite(q, p)
o.convert('RGB').save('mock.jpg', quality=92)
