"""The rubbish heaped in the left bin, lifted out of the base pictures as its own layer so the shell can bounce it
when a spin starts (Life.svelte, `jiggle`). It is drawn exactly over the painting, so at rest nothing changes;
it only ever moves up, and what shows under it then is the same painted rubbish.

The outline is the heap's top edge (by eye, a little generous) down to the bin's front rim; inside it the wall's
red bricks and the open lid's dark green are left out by colour. Prints each cut-out's box for game.js.
Usage: python3 source/tools/make_trash.py   (from games/dumpster-fire, after make_smoke.py and make_ground.py)"""
import cv2
import numpy as np
from PIL import Image

JOBS = [
    ('base.jpg', 'trash_wide', [(0, 830), (30, 815), (62, 796), (100, 806), (130, 815), (165, 832), (205, 846), (240, 842),
                                (275, 852), (305, 878), (335, 893), (352, 912), (352, 924), (0, 934)]),
    ('base.portrait.jpg', 'trash_tall', [(0, 2090), (30, 2080), (58, 2060), (90, 2072), (130, 2085), (165, 2092),
                                         (196, 2104), (212, 2126), (218, 2152), (0, 2162)]),
]
for name, out, poly in JOBS:
    img = cv2.imread(f'assets/backgrounds/{name}')
    H, W = img.shape[:2]
    mask = np.zeros((H, W), np.uint8)
    cv2.fillPoly(mask, [np.array(poly, np.int32)], 255)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    brick = ((h < 10) | (h > 350)) & (s > 0.55) & (v > 0.45)
    lid = (h > 90) & (h < 170) & (s > 0.35)  # the lid behind and the rim in front: every bin green
    keep = (mask > 0) & ~brick & ~lid
    keep = cv2.morphologyEx(keep.astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    soft = cv2.GaussianBlur(keep, (0, 0), 0.8)
    ys, xs = np.where(soft > 8)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.dstack([cv2.cvtColor(img, cv2.COLOR_BGR2RGB), soft])[y0:y1, x0:x1]
    Image.fromarray(rgba, 'RGBA').save(f'assets/decor/{out}.png')
    print(out, 'box', [round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4)])
