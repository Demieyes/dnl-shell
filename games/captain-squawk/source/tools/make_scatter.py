"""The bonus chest with a big FS across its front (Dylan, Dec 27 2026).  Run from the repo root, after tools/cut-symbols.py; then tools/make-mobile.mjs."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
Q = 3; N = 512 * Q; INK, CREAM, SHADE = (38, 12, 10), (255, 246, 220), (240, 196, 110)
f = ImageFont.truetype('/home/claude/fonts/TitanOne.ttf', 262 * Q); m = Image.new('L', (N, N)); d = ImageDraw.Draw(m)
d.text((N * .285, N * .725), 'F', font=f, fill=255, anchor='mm'); d.text((N * .665, N * .735), 'S', font=f, fill=255, anchor='mm')
m = np.array(m.rotate(-3, Image.BICUBIC)) > 127; el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2)
fat = cv2.dilate(m.astype(np.uint8), el(13 * Q)) > 0; block = fat.copy()
for k in range(1, 9 * Q, 2): block |= np.roll(fat, k, 0)
o = np.zeros((N, N, 4), np.uint8); o[block] = (*INK, 255); o[m] = (*CREAM, 255); o[m & ~np.roll(m, -14 * Q, 0)] = (*SHADE, 255)
s = Image.open('games/captain-squawk/source/S-clean.png').convert('RGBA'); s.alpha_composite(Image.fromarray(o).resize((512, 512), Image.LANCZOS)); s.save('games/captain-squawk/assets/symbols/S.png')
