"""Cartoon smoke as a looping sprite strip, drawn fresh in code, that behaves like smoke: puffs leave the vent one
after another, rise fast and slow down as they cool, drift with the air, swell as they spread and thin out until
they are gone. Soft pale blobs with a lit upper side, like painted cartoon smoke; overlapping puffs merge into one
plume instead of stacking up. Every puff's life is a whole number of loops, so the strip loops without a jump.

Usage:
  python3 tools/fx/smoke.py OUT.webp --frames 36 --size 220x440 [--puffs 14] [--drift 0.25] [--color f3c9cc]
                                    [--light fde8e4] [--seed 2] [--preview sheet.png]"""
import argparse
import math
import random

import numpy as np
from PIL import Image


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--frames', type=int, default=36)
    ap.add_argument('--size', default='220x440')
    ap.add_argument('--puffs', type=int, default=14)
    ap.add_argument('--drift', type=float, default=0.25, help='how far the air carries the smoke sideways, as a part of the width')
    ap.add_argument('--color', default='f1c4c8')
    ap.add_argument('--light', default='fde9e5')
    ap.add_argument('--shade', default='d9a2ad')
    ap.add_argument('--opacity', type=float, default=0.95)
    ap.add_argument('--seed', type=int, default=2)
    ap.add_argument('--quality', type=int, default=88)
    ap.add_argument('--preview')
    a = ap.parse_args()
    W, H = (int(v) for v in a.size.split('x'))
    rnd = random.Random(a.seed)
    base, light, shade = hexrgb(a.color), hexrgb(a.light), hexrgb(a.shade)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    x0, y0 = W * 0.28, H * 0.97
    puffs = [{'k': i / a.puffs, 'ph': rnd.random(), 'size': rnd.uniform(0.85, 1.15), 'side': rnd.uniform(-0.05, 0.05)} for i in range(a.puffs)]

    def disc(cx, cy, r):
        d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
        return np.clip((r - d) / 1.5 + 0.5, 0, 1)

    from PIL import ImageFilter
    blur = lambda m, r: np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
    frames = []
    K = 4  # lumps (puffs) per loop: each is a swelling in the stream that rides up with it
    for n in range(a.frames):
        t = n / a.frames
        body = np.zeros((H, W), np.float32)
        # the stream as many small parcels of air, oldest highest: together they make one continuous plume
        for i in range(a.puffs * 12, -1, -1):
            age = i / (a.puffs * 12)
            born = t - age  # when this parcel left the vent; the lumps ride with it
            rise = 1 - (1 - age) ** 1.7
            cy = y0 - H * 0.86 * rise
            sway = math.sin(math.tau * (born * 2 + 0.15)) * 0.09 + math.sin(math.tau * (born * 3 + 0.6)) * 0.04
            cx = x0 + W * (a.drift * age ** 1.2) + W * sway * age ** 0.8
            lump = 0.5 + 0.5 * math.sin(math.tau * born * K)
            r = W * (0.05 + 0.2 * age ** 0.7) * (0.75 + 0.55 * lump ** 2)
            fade = min(1.0, age / 0.04) * (1 - max(0.0, (age - 0.62) / 0.38)) ** 1.1
            if fade <= 0.01:
                continue
            body = np.maximum(body, disc(cx, cy, r) * fade)
        body = blur(body, 1.6)  # soft edges, no steps between the parcels
        # light from the upper left: a soft lit side and a cooler shaded side, painted over the plume
        lit = np.clip(blur(body, W * 0.05) - np.roll(np.roll(blur(body, W * 0.05), int(W * 0.06), 0), int(W * 0.05), 1), 0, 1)
        dark = np.clip(blur(body, W * 0.06) - np.roll(np.roll(blur(body, W * 0.06), -int(W * 0.07), 0), -int(W * 0.04), 1), 0, 1)
        col = base[None, None] * np.ones((H, W, 1), np.float32)
        col = col + (shade - base) * np.clip(dark * 2.2, 0, 1)[..., None] * 0.7
        col = col + (light - col) * np.clip(lit * 2.5, 0, 1)[..., None] * 0.8
        alpha = body * a.opacity
        frames.append(np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8))

    strip = Image.fromarray(np.concatenate(frames, axis=1), 'RGBA')
    strip.save(a.out, quality=a.quality, method=6, alpha_quality=90) if a.out.endswith('.webp') else strip.save(a.out)
    if a.preview:
        cols = min(12, a.frames)
        rows = math.ceil(a.frames / cols)
        sheet = Image.new('RGBA', (W * cols, H * rows), (190, 60, 50, 255))
        for i, fr in enumerate(frames):
            sheet.alpha_composite(Image.fromarray(fr, 'RGBA'), ((i % cols) * W, (i // cols) * H))
        sheet.convert('RGB').save(a.preview)
    print(f'frames: {a.frames}, size: [{W}, {H}]')


if __name__ == '__main__':
    main()
