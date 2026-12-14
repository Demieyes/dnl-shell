# Takes the last painted smoke wisp off the wall vent (base backgrounds, wide and upright): the animated smoke
# (game.life burns, strip 'smoke') is the vent's only smoke now. Dylan, v10.
# Each part of the wisp is covered with a copy of the picture from beside it, offset along what is under it
# (the slats, the vent's top band, the bricks): of the offsets allowed, the one whose copy best matches the
# clean paint around the part is used, pasted through a soft-edged mask.
#   python3 -I source/tools/clear_vent_wisp.py   (from games/dumpster-fire; reads and writes assets/backgrounds)
import cv2
import numpy as np

# the wisp's outline in each picture (pixels)
WISP = {
    'base.jpg': None,  # found by colour: near white over the vent's lavender (box below)
    'base.portrait.jpg': [(96, 1667), (95, 1640), (97, 1621), (103, 1609), (118, 1605), (146, 1601), (152, 1609),
                          (130, 1621), (121, 1631), (116, 1643), (111, 1656), (106, 1669)],
}
# picture, rows of this part, allowed offsets (dx range, dy range)
JOBS = [
    ('base.jpg', (592, 638), ((-45, 45), (-45, 45))),
    ('base.portrait.jpg', (1641, 1672), ((-2, 2), (10, 40))),      # slats: from slats lower down
    ('base.portrait.jpg', (1619, 1641), 'rows'),                    # top band: each row blended across
    ('base.portrait.jpg', (1598, 1619), ((-40, 40), (-40, 40))),   # bricks above the vent
]
imgs = {}
for name, (r0, r1), reach in JOBS:
    path = f'assets/backgrounds/{name}'
    img = imgs.setdefault(name, cv2.imread(path))
    H, W = img.shape[:2]
    wisp = np.zeros((H, W), np.uint8)
    if WISP[name]:
        cv2.fillPoly(wisp, [np.array(WISP[name], np.int32)], 1)
        wisp = cv2.dilate(wisp, np.ones((3, 3), np.uint8))
    else:
        x0, y0, x1, y1 = 198, 592, 238, 638
        sub = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
        wisp[y0:y1, x0:x1] = ((sub[..., 2] > 200) & (sub[..., 1] < 75)).astype(np.uint8)
        wisp = cv2.dilate(wisp, np.ones((7, 7), np.uint8))
    m = np.zeros_like(wisp)
    m[r0:r1] = wisp[r0:r1]
    if reach == 'rows':  # the band is level: fill each row of the part from the clean paint either side of it
        out = img.astype(np.float32)
        for y in range(r0, r1):
            xs_ = np.nonzero(m[y])[0]
            if not len(xs_):
                continue
            l, r = xs_.min() - 1, xs_.max() + 1
            for k in range(l + 1, r):
                t = (k - l) / (r - l)
                out[y, k] = out[y, l] * (1 - t) + out[y, r] * t
        soft = np.clip(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0) * 1.5, 0, 1)[..., None]
        imgs[name] = (img * (1 - soft) + out * soft).astype(np.uint8)
        print(name, 'rows', r0, r1, 'blended across')
        continue
    (dx0, dx1), (dy0, dy1) = reach
    ring = cv2.dilate(m, np.ones((9, 9), np.uint8)) & (1 - wisp)
    ys, xs = np.nonzero(ring)
    my, mx = np.nonzero(m)
    f = img.astype(np.float32)
    best = None
    for dx in range(dx0, dx1 + 1):
        for dy in range(dy0, dy1 + 1):
            if abs(dx) < 6 and abs(dy) < 6:
                continue
            ty, tx = my + dy, mx + dx
            sy, sx = ys + dy, xs + dx
            if min(ty.min(), sy.min(), tx.min(), sx.min()) < 0 or max(ty.max(), sy.max()) >= H or max(tx.max(), sx.max()) >= W:
                continue
            if wisp[ty, tx].any():  # never copied from the wisp itself
                continue
            err = np.abs(f[sy, sx] - f[ys, xs]).mean()
            if best is None or err < best[0]:
                best = (err, dx, dy)
    err, dx, dy = best
    shifted = np.roll(np.roll(img, -dy, axis=0), -dx, axis=1)
    soft = np.clip(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.4) * 1.5, 0, 1)[..., None]
    imgs[name] = (img * (1 - soft) + shifted * soft).astype(np.uint8)
    print(name, 'rows', r0, r1, 'copied from offset', dx, dy, 'match', round(err, 1))
for name, img in imgs.items():
    cv2.imwrite(f'assets/backgrounds/{name}', img, [cv2.IMWRITE_JPEG_QUALITY, 92])
