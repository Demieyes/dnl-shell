"""Dumpster Fire's two intro films (cards/intro-1.mp4, intro-2.mp4) for the title screen, drawn in code from the
game's own art and the realistic fire strip (tools/fx/realfire.py), so they loop without a seam:

  1  Fire Multiplier: the FIRE MULTI sign over a wall of real fire, its number climbing x1 -> x12, each step popping
     with a flare behind it.
  2  Max Burn: the petrol can floating over a roaring column of fire, "x2,650" pulsing under it.

768 x 480, 24 fps, 4 s (the fire strip loops three times in that, the can bobs twice).

  python3 games/dumpster-fire/source/tools/make_intro_films.py
"""
import os
import subprocess
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, '..', '..'))
A = os.path.join(GAME, 'assets')
FONT = os.environ.get('TITAN_ONE', '/home/claude/fonts/TitanOne.ttf')
W, H, FPS, N = 768, 480, 24, 96


def rgba(path):
    return np.asarray(Image.open(path).convert('RGBA')).astype(np.float32) / 255


def strip_frames(path, frames):
    s = rgba(path)
    w = s.shape[1] // frames
    return [s[:, i * w:(i + 1) * w] for i in range(frames)]


def over(dst, src, x, y, scale=1.0, alpha=1.0, screen=False):
    """Composite src (RGBA float) onto dst (RGB float) with its centre-bottom... top-left at (x, y)."""
    if scale != 1.0:
        src = cv2.resize(src, (max(1, int(src.shape[1] * scale)), max(1, int(src.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = src.shape[:2]
    x, y = int(round(x)), int(round(y))
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    s = src[Y0 - y:Y1 - y, X0 - x:X1 - x]
    a = s[..., 3:4] * alpha
    d = dst[Y0:Y1, X0:X1]
    if screen:   # fire adds light
        dst[Y0:Y1, X0:X1] = 1 - (1 - d) * (1 - s[..., :3] * a)
    else:
        dst[Y0:Y1, X0:X1] = d * (1 - a) + s[..., :3] * a


def text_img(text, size, fill=(255, 207, 58), stroke=(122, 18, 6)):
    font = ImageFont.truetype(FONT, size)
    sw = max(2, size // 9)
    box = font.getbbox(text, stroke_width=sw)
    im = Image.new('RGBA', (box[2] - box[0] + 8, box[3] - box[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - box[0], 4 - box[1]), text, font=font, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
    return np.asarray(im).astype(np.float32) / 255


def background(crop_x):
    bg = cv2.imread(os.path.join(A, 'backgrounds', 'base.jpg'))[..., ::-1].astype(np.float32) / 255
    h = bg.shape[0]
    w = int(h * W / H)
    x0 = int((bg.shape[1] - w) * crop_x)
    bg = cv2.resize(bg[:, x0:x0 + w], (W, H), interpolation=cv2.INTER_AREA)
    bg = cv2.GaussianBlur(bg, (0, 0), 6)
    return bg * 0.55     # dimmed, so the fire and the sign carry the card


def encode(frames, out):
    tmp = tempfile.mkdtemp()
    for i, f in enumerate(frames):
        cv2.imwrite(f'{tmp}/{i:04d}.png', np.clip(f[..., ::-1] * 255, 0, 255).astype(np.uint8))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                    '-crf', '20', '-preset', 'veryfast', '-movflags', '+faststart', out], check=True)


def embers(fr, t, rng_seed, n=40):
    rng = np.random.default_rng(rng_seed)
    pts = rng.random((n, 4))
    for (u, v, s, ph) in pts:
        y = H - ((v + t * (0.6 + s)) % 1.0) * H * 1.1          # whole cycles per loop: seamless
        x = u * W + np.sin((t * 2 + ph) * 2 * np.pi) * 12
        cv2.circle(fr, (int(x), int(y)), 1 + int(s * 2), (1.0, 0.75 + 0.2 * s, 0.3), -1, cv2.LINE_AA)


def film_multiplier(fire):
    bg = background(0.35)
    plaque = rgba(os.path.join(A, 'frame', 'plaque.png'))
    pw = 470
    plaque_s = cv2.resize(plaque, (pw, pw // 2), interpolation=cv2.INTER_AREA)
    label = text_img('FIRE MULTIPLIER', 34, fill=(255, 236, 190), stroke=(60, 14, 4))
    nums = [text_img(f'x{k}', 96) for k in range(1, 13)]
    flare = cv2.resize(fire[0], (220, 440))
    out = []
    for f in range(N):
        t = f / N
        fr = bg.copy()
        # the wall of fire: five flames, each on its own phase of the same loop
        for i, x in enumerate([-90, 70, 230, 390, 550, 680]):
            fi = (f * 1 + i * 7) % len(fire)
            over(fr, fire[fi], x, H - 384 * 1.7 + 40 + (i % 2) * 40, scale=1.7, screen=True)
        step = int(t * 12)                      # x1 .. x12 over the loop
        local = t * 12 - step
        pop = 1 + 0.25 * max(0, 1 - local / 0.25)
        # a flare behind the sign as the number steps up
        fl = fire[(f * 2) % len(fire)]
        over(fr, fl, W / 2 - 192, -60, scale=2.0, alpha=0.35 + 0.65 * max(0, 1 - local / 0.4), screen=True)
        cx, cy = W / 2, 230
        over(fr, plaque_s, cx - pw / 2, cy - pw / 4)
        n = nums[step]
        over(fr, n, cx - n.shape[1] * pop / 2, cy + pw * 0.06 - n.shape[0] * pop / 2, scale=pop)
        over(fr, label, cx - label.shape[1] / 2, 40)
        embers(fr, t, 3)
        out.append(fr)
    return out


def film_maxburn(fire):
    bg = background(0.75)
    can = rgba(os.path.join(A, 'symbols', 'M.png'))
    tag = text_img('x2,650', 86)
    label = text_img('MAX BURN', 40, fill=(255, 236, 190), stroke=(60, 14, 4))
    out = []
    for f in range(N):
        t = f / N
        fr = bg.copy()
        # a roaring column: three big flames under the can, two smaller at the sides
        for i, (x, s) in enumerate([(130, 1.6), (270, 1.9), (420, 1.6), (-30, 1.3), (590, 1.3)]):
            fi = (f + i * 9) % len(fire)
            over(fr, fire[fi], x, H - 384 * s + 20, scale=s, screen=True)
        bob = np.sin(t * 2 * np.pi * 2) * 10              # two bobs a loop
        tilt = np.sin(t * 2 * np.pi * 2 + 1) * 6
        c = cv2.warpAffine(can, cv2.getRotationMatrix2D((256, 256), tilt, 1.0), (512, 512), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        over(fr, c, W / 2 - 160, 50 + bob, scale=0.62)
        pulse = 1 + 0.06 * np.sin(t * 2 * np.pi * 4)
        over(fr, tag, W / 2 - tag.shape[1] * pulse / 2, 330 - tag.shape[0] * pulse / 2, scale=pulse)
        over(fr, label, W / 2 - label.shape[1] / 2, 22)
        embers(fr, t, 7)
        out.append(fr)
    return out


if __name__ == '__main__':
    fire = strip_frames(os.path.join(A, 'decor', 'fire_real.webp'), 32)
    encode(film_multiplier(fire), os.path.join(A, 'cards', 'intro-1.mp4'))
    encode(film_maxburn(fire), os.path.join(A, 'cards', 'intro-2.mp4'))
    print('wrote cards/intro-1.mp4 and cards/intro-2.mp4')
