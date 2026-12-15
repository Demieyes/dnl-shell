"""Masks of the open sky and the open sea in a game's painted base scene, for scene life that must stay in
them (game.ambient.clouds drift only through sky, game.ambient.glints twinkle only on water): masts, palms,
rails and props in front stay in front. Writes assets/decor/sky.png, sky.portrait.png, sea.png and
sea.portrait.png (white where open, soft edges, 640 px on the long side), from backgrounds/base(.portrait).jpg.

  python3 tools/make-scene-masks.py <game-id> [horizon-wide] [horizon-tall]

The horizon is a fraction of the picture's height (where the sea meets the sky); by default it is found as the
first row from the top where most of the width is sea-coloured."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

root = os.path.join(os.path.dirname(__file__), '..', 'games', sys.argv[1], 'assets')


def masks(path, horizon=None):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    small = im.resize((640, round(640 * h / w)) if w >= h else (round(640 * w / h), 640), Image.LANCZOS)
    a = np.asarray(small).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    H = a.shape[0]
    blue_sky = (b > 170) & (b > r + 45) & (b >= g - 10)
    cloud = (r > 205) & (g > 215) & (b > 225) & (np.abs(r - b) < 45)
    sea_col = (g > 140) & (b > 150) & (r < 140) & (g > r + 50) & (g * 100 > b * 78)
    rows = np.arange(H)[:, None]
    if horizon is None:
        share = sea_col.mean(axis=1)
        start = int(H * 0.2)
        hits = np.where(share[start:] > 0.25)[0]
        horizon = (start + hits[0]) / H if len(hits) else 0.5
    hy = int(horizon * H)
    sky = (blue_sky | cloud) & (rows < hy + 2)
    sea = sea_col & (rows >= hy - 1)
    out = []
    for m in (sky, sea):
        img = Image.fromarray((m * 255).astype(np.uint8), 'L')
        img = img.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
        # a CSS mask reads the alpha: white, see-through where closed
        rgba = Image.new('RGBA', img.size, (255, 255, 255, 0))
        rgba.putalpha(img)
        out.append(rgba)
    return out, horizon


for suffix, arg in (('', 2), ('.portrait', 3)):
    src = os.path.join(root, 'backgrounds', f'base{suffix}.jpg')
    if not os.path.exists(src):
        continue
    horizon = float(sys.argv[arg]) if len(sys.argv) > arg else None
    (sky, sea), found = masks(src, horizon)
    sky.save(os.path.join(root, 'decor', f'sky{suffix}.png'))
    sea.save(os.path.join(root, 'decor', f'sea{suffix}.png'))
    print(f'base{suffix}: horizon {found:.3f}, sky {np.asarray(sky)[..., 3].mean() / 2.55:.0f}%, sea {np.asarray(sea)[..., 3].mean() / 2.55:.0f}% of the picture')
