#!/usr/bin/env python3
"""Scene-life art for Dumpster Fire, made from art we already have or drawn here in code.
- decor/flame.png: the six painted fire frames side by side, for a CSS flipbook.
- decor/steam.png: a soft cartoon steam puff (drawn here, no AI).
- frame/reels.png: the two painted corner flames are taken off the frame; animated ones stand there instead.
"""
import os, numpy as np
from PIL import Image, ImageFilter, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'source', 'llm2d-subject', 'flames')
OUT = os.path.join(ROOT, 'assets')

frames = [Image.open(os.path.join(SRC, f'fire_{i:02d}.png')).convert('RGBA') for i in range(6)]
w, h = frames[0].size
strip = Image.new('RGBA', (w * 6, h), (0, 0, 0, 0))
for i, f in enumerate(frames):
    strip.alpha_composite(f, (i * w, 0))
strip.save(os.path.join(OUT, 'decor', 'flame.png'))

# steam: overlapping soft circles, a pale lavender rim like the painted puff on the wall
S = 256
rng = np.random.default_rng(7)
mask = Image.new('L', (S, S), 0)
d = ImageDraw.Draw(mask)
for _ in range(14):
    r = rng.uniform(34, 62)
    cx = S / 2 + rng.normal(0, 30)
    cy = S / 2 + rng.normal(0, 22)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(7))
a = np.asarray(mask).astype(np.float32) / 255
yy, xx = np.mgrid[0:S, 0:S] / S
shade = 0.86 + 0.14 * (1 - yy)  # lighter on top
rgb = np.stack([248 * shade, 232 * shade, 246 * shade], -1)
alpha = np.clip(a * 1.25, 0, 1) * 0.9
img = np.dstack([rgb, alpha * 255]).astype(np.uint8)
Image.fromarray(img, 'RGBA').save(os.path.join(OUT, 'decor', 'steam.png'))

# the frame: keep the original, clear the flames above the two top hazard plates
orig = os.path.join(ROOT, 'source', 'art', 'frame_with_flames.png')
fr_path = os.path.join(OUT, 'frame', 'reels.png')
if not os.path.exists(orig):
    Image.open(fr_path).save(orig)
fr = np.array(Image.open(orig).convert('RGBA'))
H, W = fr.shape[:2]
# everything above the top bar's outline (row 95) in the two corner zones is the painted flame
for x0, x1 in ((0, 200), (W - 200, W)):
    fr[:95, x0:x1, 3] = 0
Image.fromarray(fr, 'RGBA').save(fr_path)
print('ok', strip.size)
