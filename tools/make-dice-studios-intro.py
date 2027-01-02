"""Dice Studios' intro film, still logo and menu mark, from the client's own animated logo (498 x 281 GIF, 28 Dec 2026).

  python3 tools/make-dice-studios-intro.py
Takes the first 4 s of his animation, redrawn four times as large (tools/upscale-dice-logo.py), and sets STUDIOS under it. When he sends a bigger
file, save it as studios/dice-studios/brand/logo-animated.* and change SRC.
"""
import glob, os, shutil, subprocess, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
d = os.path.join(root, 'studios/dice-studios'); SRC = os.path.join(d, 'brand/logo-animated-x4.mp4')
tmp = tempfile.mkdtemp()
subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, f'{tmp}/s%04d.png'], check=True)
f = TTFont(glob.glob(os.path.join(root, 'node_modules/.pnpm/@fontsource+titan-one*/node_modules/@fontsource/titan-one/files/titan-one-latin-400-normal.woff2'))[0])
f.flavor = None; f.save(f'{tmp}/t.ttf'); font = ImageFont.truetype(f'{tmp}/t.ttf', 84)

def big(n, w):
    im = cv2.imread(f'{tmp}/s{n:04d}.png'); h = round(im.shape[0] * w / im.shape[1])
    return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)

def words():
    im = Image.new('RGBA', (900, 150)); dr = ImageDraw.Draw(im); x = 60
    for c in 'STUDIOS':
        dr.text((x, 20), c, font=font, fill=(255, 171, 10, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255)); x += dr.textlength(c, font=font) + 20
    x = 60
    for c in 'STUDIOS':
        dr.text((x, 20), c, font=font, fill=(255, 171, 10, 255)); x += dr.textlength(c, font=font) + 20
    im = im.crop(im.getbbox()); return np.array(im)[..., [2, 1, 0, 3]].astype(np.float32)
W = words()
def put(fr, im, cx, cy, s):
    im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h, w = im.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2)
    a = im[..., 3:] / 255; fr[y:y + h, x:x + w] = fr[y:y + h, x:x + w] * (1 - a) + im[..., :3] * a
FW, FH = 2560, 1440; K = FW / 1920   # large enough for sharp phone and desktop screens
N = 135; SIZE = .56   # of the old, screen-filling size: enlarged 3.9 times it looked pixelated (Dylan, 1 Jan 2027)
for i in range(N):
    fr = np.zeros((FH, FW, 3), np.float32); w = round(FW * SIZE); b = big(i + 6, w); h = b.shape[0]; x0, y0 = (FW - w) // 2, round(560 * K) - h // 2; fr[y0:y0 + h, x0:x0 + w] = b
    p = min(1, max(0, (i - 76) / 10))
    if p: put(fr, W, 960 * K, 760 * K, K * SIZE * max(.05, 1 + 2.7 * (p - 1) ** 3 + 1.7 * (p - 1) ** 2))
    fr *= 1 - max(0, (i - 122) / 12)
    cv2.imwrite(f'{tmp}/o{i:04d}.png', fr)
os.makedirs(f'{d}/assets/titles', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{tmp}/o%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'slow', '-crf', '19', '-movflags', '+faststart', f'{d}/assets/titles/studio-intro.mp4'], check=True)

def cut(im):
    """His logo off its black: everything inside the gold outline is solid, outside is clear."""
    g = (im.max(2) > 60).astype(np.uint8); cs, _ = cv2.findContours(g, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    m = np.zeros(g.shape, np.uint8); cv2.drawContours(m, [max(cs, key=cv2.contourArea)], -1, 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), 1.2); y, x = np.nonzero(m > 8)
    return np.dstack([im, m])[y.min():y.max() + 1, x.min():x.max() + 1]
logo = cut(big(83, 1920))
h, w = logo.shape[:2]; full = np.zeros((h + 130, max(w, W.shape[1]), 4), np.float32); x = (full.shape[1] - w) // 2; full[:h, x:x + w] = logo
x = (full.shape[1] - W.shape[1]) // 2; full[h + 20:h + 20 + W.shape[0], x:x + W.shape[1]] = W
cv2.imwrite(f'{d}/brand/logo.png', full)
def sheet(im, w, h, bw, bh, out):
    s = min(bw / im.shape[1], bh / im.shape[0]); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    c = np.zeros((h, w, 4), np.float32); y, x = (h - im.shape[0]) // 2, (w - im.shape[1]) // 2; c[y:y + im.shape[0], x:x + im.shape[1]] = im; cv2.imwrite(out, c)
sheet(full, 600, 300, 236, 288, f'{d}/assets/titles/studio.png')
sheet(logo, 320, 320, 312, 312, f'{d}/assets/ui/dnl-mark.png')
shutil.rmtree(tmp); print('wrote', d)
