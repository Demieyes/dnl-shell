"""The wall vent's painted smoke, lifted out of the base backgrounds so the shell can make it drift (Life.svelte,
`smoke`), and the wall behind it filled in so the smoke is not painted twice.

Reads the untouched backgrounds from source/art/backgrounds/ (copied there the first time), writes:
  source/art/smoke_wide.png, smoke_tall.png   the painted smoke alone, for reference
  assets/backgrounds/base.jpg, base.portrait.jpg             the same pictures without the smoke
and prints each cut-out's box (fractions of the picture) for game.js.
Usage: python3 source/tools/make_smoke.py   (from games/dumpster-fire)"""
import os
import shutil

import cv2
import numpy as np
from PIL import Image

SRC = 'source/art/backgrounds'
JOBS = [  # picture, smoke box in pixels (x0, y0, x1, y1), out name, where the brick wall ends (x; sky beyond)
    ('base.jpg', (190, 330, 372, 592), 'smoke_wide', 10000),
    ('base.portrait.jpg', (88, 1440, 230, 1612), 'smoke_tall', 163),
]
os.makedirs(SRC, exist_ok=True)
for name, (x0, y0, x1, y1), out, wall_end in JOBS:
    keep = os.path.join(SRC, name)
    if not os.path.exists(keep):
        shutil.copy(os.path.join('assets/backgrounds', name), keep)
    img = cv2.imread(keep)
    H, W = img.shape[:2]
    box = img[y0:y1, x0:x1]
    hsv = cv2.cvtColor(box, cv2.COLOR_BGR2HSV).astype(np.float32)
    sat, val = hsv[..., 1] / 255, hsv[..., 2] / 255
    # the smoke: pale and nearly grey; bricks and sky are strongly coloured, the pipe and vent darker
    # (the vent's light frame is paler still, sat under 0.13, and is left out)
    m = ((sat > 0.13) & (sat < 0.46) & (val > 0.86)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:  # the smoke is the largest pale shape in the box
        biggest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        m = np.where(labels == biggest, 255, 0).astype(np.uint8)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    soft = cv2.GaussianBlur(m, (0, 0), 2.2)
    rgba = np.dstack([cv2.cvtColor(box, cv2.COLOR_BGR2RGB), soft])
    ys, xs = np.where(soft > 8)
    cy0, cy1, cx0, cx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    Image.fromarray(rgba[cy0:cy1, cx0:cx1], 'RGBA').save(f'source/art/{out}.png')  # kept for reference; the game draws its own smoke (tools/fx/smoke.py)
    # fill the wall where the smoke was: the bricks repeat, so the same rows a few bricks to the left are copied in
    # (the shift that matches best round the edge of the smoke); open sky is filled smoothly instead
    full = np.zeros((H, W), np.uint8)
    full[y0:y1, x0:x1] = cv2.dilate(m, np.ones((9, 9), np.uint8))
    smooth = cv2.inpaint(img, full, 9, cv2.INPAINT_TELEA)
    ring = (cv2.dilate(full, np.ones((15, 15), np.uint8)) > 0) & (full == 0)
    ring[:, wall_end:] = False
    best, best_err = (0, 1), None
    shifts = [(d, 1) for d in range(40, 260, 2)] + [(d, 0) for d in range(-300, -40, 2)] + [(d, 0) for d in range(40, 300, 2)]
    for d, axis in shifts:
        shifted = np.roll(img, d, axis=axis).astype(np.float32)
        err = np.abs(shifted[ring] - img[ring].astype(np.float32)).mean()
        if best_err is None or err < best_err:
            best, best_err = (d, axis), err
    copied = np.roll(img, best[0], axis=best[1])
    fill = copied.copy()
    fill[:, wall_end:] = smooth[:, wall_end:]
    a = cv2.GaussianBlur(full, (0, 0), 2.5).astype(np.float32)[..., None] / 255
    clean = (img * (1 - a) + fill * a).astype(np.uint8)
    cv2.imwrite(os.path.join('assets/backgrounds', name), clean, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(out, 'brick shift', best, 'edge error', round(float(best_err), 1))
    bx = [float(round((x0 + cx0) / W, 4)), float(round((y0 + cy0) / H, 4)), float(round((x0 + cx1) / W, 4)), float(round((y0 + cy1) / H, 4))]
    print(out, 'box', bx)
