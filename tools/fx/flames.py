"""Cartoon fire as a looping sprite strip, drawn fresh in code (no AI, no copied art), for any game of the studio.

A fire is a row of flame tongues. Each tongue is a soft teardrop whose tip sways and stretches on its own rhythm;
four nested layers (red-orange, orange, yellow, a pale core) give the painted, layered look of cartoon fire, a
few magenta licks sit behind, and small licks break off the top and burn out as they rise. Every movement is made
of whole cycles of the loop, so the last frame runs into the first without a jump.

The strip is one row of frames; the shell plays it with a stepped transform (cheap: no repaint per frame).

Usage:
  python3 tools/fx/flames.py OUT.webp --frames 24 --size 320x480 --tongues 6 [--seed 3] [--palette fire]
                                   [--spread 0.8] [--height 0.86] [--licks 4] [--preview sheet.png]
Prints the frame count and size for the game's config."""
import argparse
import math
import random

import cairocffi as cairo
import numpy as np
from PIL import Image, ImageFilter

PALETTES = {
    # outer, mid, inner, core, accent (licks behind), glow
    'fire': ['#ff4f16', '#ff9a1c', '#ffe03a', '#fff6bf', '#ff3aa0', '#ff7a18'],
    'hot': ['#ff3a12', '#ff8a14', '#ffd21e', '#fffbe0', '#ff2f8f', '#ff6010'],
    'toxic': ['#2fbf3a', '#7be33b', '#d8ff5a', '#f6ffd0', '#18a8a0', '#62e030'],
}
LAYERS = [  # width and height of each nested layer, as a part of the tongue
    (1.0, 1.0), (0.8, 0.78), (0.62, 0.54), (0.4, 0.3),
]


def rgb(hex_):
    return tuple(int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5))


def tongue(ctx, cx, base, width, height, tip, mid):
    """A flame tongue from a flat base up to a hooked tip: a full body low down, a waist bent by `mid`, and a point
    led further by `tip`, so each tongue is an S like a painted flame, not a spike."""
    w, h = width, height
    ctx.move_to(cx - w / 2, base + 4)
    ctx.curve_to(cx - w * 0.72 + mid * 0.2, base - h * 0.12, cx - w * 0.52 + mid * 0.8, base - h * 0.42,
                 cx - w * 0.22 + mid, base - h * 0.56)
    ctx.curve_to(cx - w * 0.06 + mid * 1.1, base - h * 0.7, cx + tip * 0.55 - w * 0.04, base - h * 0.9,
                 cx + tip, base - h)
    ctx.curve_to(cx + tip * 0.5 + w * 0.08, base - h * 0.84, cx + w * 0.22 + mid * 1.15, base - h * 0.66,
                 cx + w * 0.2 + mid * 0.95, base - h * 0.5)
    ctx.curve_to(cx + w * 0.46 + mid * 0.7, base - h * 0.36, cx + w * 0.72 + mid * 0.2, base - h * 0.12,
                 cx + w / 2, base + 4)
    ctx.line_to(cx + w / 2, base + 400)
    ctx.line_to(cx - w / 2, base + 400)
    ctx.close_path()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--frames', type=int, default=24)
    ap.add_argument('--size', default='320x480')
    ap.add_argument('--tongues', type=int, default=5)
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--palette', default='fire', choices=PALETTES)
    ap.add_argument('--spread', type=float, default=0.62, help='how much of the width the base of the fire covers')
    ap.add_argument('--height', type=float, default=0.86, help='tallest tongue, as a part of the frame height')
    ap.add_argument('--licks', type=int, default=4, help='small licks that break off and burn out, per loop')
    ap.add_argument('--fade', type=float, default=0.16, help='part of the height at the foot that fades out')
    ap.add_argument('--glow', type=float, default=0.5)
    ap.add_argument('--quality', type=int, default=88)
    ap.add_argument('--outline', type=float, default=0, help='a dark cartoon outline round the fire, in pixels (0: none)')
    ap.add_argument('--cols', type=int, default=0, help='frames per row (0: one row). A canvas texture must stay within 4096 px a side on every graphics card, so a strip for the canvas is laid out in rows')
    ap.add_argument('--preview')
    a = ap.parse_args()
    W, H = (int(v) for v in a.size.split('x'))
    rnd = random.Random(a.seed)
    pal = [rgb(c) for c in PALETTES[a.palette]]
    base = H * (1 - a.fade * 0.55)
    tau = 2 * math.pi

    # the tongues: tallest in the middle, shorter and leaning out towards the sides
    tongues = []
    for i in range(a.tongues):
        u = (i + 0.5) / a.tongues * 2 - 1  # -1 .. 1 across the base
        u += rnd.uniform(-0.12, 0.12) / a.tongues * 2
        tongues.append({
            'x': W / 2 + u * W * a.spread / 2,
            'w': W * a.spread / a.tongues * rnd.uniform(2.3, 2.9),
            'h': H * a.height * (1 - 0.42 * u * u) * rnd.uniform(0.82, 1.0),
            'lean': u * W * 0.05,
            'sway': W * rnd.uniform(0.06, 0.09),
            'ph': [rnd.random() for _ in range(5)],
            'k': 1,
        })
    tongues.sort(key=lambda t: t['h'])  # short ones first, the tall middle ones over them
    accents = []
    for side in (-1, 1):
        accents.append({
            'x': W / 2 + side * W * a.spread * rnd.uniform(0.32, 0.4), 'w': W * a.spread * 0.42,
            'h': H * a.height * rnd.uniform(0.5, 0.62), 'lean': side * W * 0.07, 'sway': W * 0.05,
            'ph': [rnd.random() for _ in range(5)], 'k': 1,
        })
    licks = [{'p': (j + rnd.uniform(0, 0.6)) / max(1, a.licks), 'x': W / 2 + rnd.uniform(-0.28, 0.28) * W * a.spread,
              's': rnd.uniform(0.09, 0.14) * W, 'drift': rnd.uniform(-0.06, 0.06) * W} for j in range(a.licks)]

    def shape(t, f, scale_w=1.0, scale_h=1.0):
        p = f['ph']
        tip = f['lean'] + f['sway'] * (0.75 * math.sin(tau * (f['k'] * t + p[0])) + 0.35 * math.sin(tau * (2 * t + p[1])))
        mid = f['lean'] * 0.5 + f['sway'] * 0.6 * math.sin(tau * (f['k'] * t + p[0]) - 1.0)
        h = f['h'] * (1 + 0.11 * math.sin(tau * (2 * t + p[2])) + 0.06 * math.sin(tau * (3 * t + p[3])))
        return f['x'], f['w'] * scale_w, h * scale_h, tip * scale_h, mid * scale_h

    frames = []
    for n in range(a.frames):
        t = n / a.frames
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        # magenta licks behind
        ctx.set_source_rgb(*pal[4])
        for f in accents:
            x, w, h, tip, mid = shape(t, f)
            tongue(ctx, x, base, w, h, tip, mid)
            ctx.fill()
        for layer, (sw, sh) in enumerate(LAYERS):
            ctx.set_source_rgb(*pal[layer])
            # a mound joins the tongues at the foot, so the fire is one burning mass
            ctx.save()
            ctx.translate(W / 2, base)
            ctx.scale(W * a.spread / 2 * (0.5 + 0.45 * sw), H * 0.14 * sh * (1 + 0.05 * math.sin(tau * t)))
            ctx.arc(0, 0, 1, 0, tau)
            ctx.restore()
            ctx.fill()
            for f in tongues:
                x, w, h, tip, mid = shape(t, f, sw, sh)
                tongue(ctx, x, base, w, h, tip, mid)
                ctx.fill()
            # licks that broke off: rising, shrinking teardrops (outer and mid colour only)
            if layer < 2:
                for lk in licks:
                    age = (t - lk['p']) % 1
                    if age > 0.38:
                        continue
                    k = age / 0.38
                    size = lk['s'] * (1 - k) ** 0.8 * (1 if layer == 0 else 0.55)
                    if size < 1:
                        continue
                    y = base - H * a.height * (0.62 + 0.42 * k)
                    x = lk['x'] + lk['drift'] * k + math.sin(tau * k) * W * 0.02
                    ctx.move_to(x, y + size)
                    ctx.curve_to(x - size * 0.9, y + size * 0.6, x - size * 0.3, y - size * 0.6, x + size * 0.15, y - size * 1.5)
                    ctx.curve_to(x + size * 0.4, y - size * 0.5, x + size * 0.9, y + size * 0.5, x, y + size)
                    ctx.fill()
        if a.outline:  # a dark edge round the whole fire, drawn under it, as cartoon symbols are inked
            under = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            uc = cairo.Context(under)
            uc.set_source_rgb(0.16, 0.04, 0.03)
            uc.set_line_width(a.outline * 2)
            uc.set_line_join(cairo.LINE_JOIN_ROUND)
            for f in accents + tongues:
                x, w, h, tip, mid = shape(t, f)
                tongue(uc, x, base, w, h, tip, mid)
                uc.stroke_preserve()
                uc.fill()
            uc.set_source_surface(surf)
            uc.paint()
            surf = under
        buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
        img = np.stack([buf[..., 2], buf[..., 1], buf[..., 0], buf[..., 3]], -1).astype(np.float32)
        # un-premultiply
        alpha = img[..., 3:4] / 255
        img[..., :3] = np.where(alpha > 0, img[..., :3] / np.maximum(alpha, 1e-6), 0)
        # a warm glow round the outside
        sil = Image.fromarray((alpha[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W * 0.05))
        glow = np.asarray(sil, np.float32)[..., None] / 255 * a.glow
        out_a = alpha + glow * (1 - alpha)
        col = (img[..., :3] * alpha + np.array(pal[5]) * 255 * glow * (1 - alpha)) / np.maximum(out_a, 1e-6)
        # the foot fades out, so the fire grows out of whatever it sits on
        ys = np.arange(H)[:, None, None] / H
        foot = np.clip((1 - ys) / a.fade, 0, 1)
        out_a = out_a * (foot * foot * (3 - 2 * foot))
        # and nothing reaches the frame's sides or top, so no edge of the frame ever shows
        xs = np.arange(W)[None, :, None] / W
        edge = np.clip(np.minimum(xs, 1 - xs) / 0.08, 0, 1) * np.clip(ys / 0.05, 0, 1)
        out_a = out_a * edge
        frames.append(np.dstack([np.clip(col, 0, 255), np.clip(out_a * 255, 0, 255)]).astype(np.uint8))

    if a.cols:
        rows = [np.concatenate((frames[r * a.cols:(r + 1) * a.cols] + [np.zeros_like(frames[0])] * a.cols)[:a.cols], axis=1) for r in range(math.ceil(len(frames) / a.cols))]
        strip = Image.fromarray(np.concatenate(rows, axis=0), 'RGBA')
    else:
        strip = Image.fromarray(np.concatenate(frames, axis=1), 'RGBA')
    if a.out.endswith('.webp'):
        strip.save(a.out, quality=a.quality, method=6, alpha_quality=90)
    else:
        strip.save(a.out)
    if a.preview:
        cols = min(8, a.frames)
        rows = math.ceil(a.frames / cols)
        sheet = Image.new('RGBA', (W * cols, H * rows), (40, 22, 30, 255))
        for i, fr in enumerate(frames):
            sheet.alpha_composite(Image.fromarray(fr, 'RGBA'), ((i % cols) * W, (i // cols) * H))
        sheet.convert('RGB').save(a.preview)
    print(f'frames: {a.frames}, size: [{W}, {H}]')


if __name__ == '__main__':
    main()
