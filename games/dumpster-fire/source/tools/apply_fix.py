"""Pastes the repainted spots (Layer, GPT Image 2.6 Flare markup edits of 1024 px crops: the balcony braces now
bolted to the wall on plates, the drainpipe's bend made a clean elbow) back into the backgrounds, only inside the
marked boxes and with a soft edge, so nothing else in the pictures changes.
Inputs in source/art/fix/: <name>_in.png (the crop sent) and the chosen edit <name>_<pick>.png.
Usage: python3 source/tools/apply_fix.py   (from games/dumpster-fire, after make_smoke/make_ground)"""
import cv2
import numpy as np

JOBS = [  # background, crop origin, chosen edit, boxes (fractions of the crop) to take from the edit
    ('base.jpg', (100, 100), 'base_wide_b', [(0.20, 0.16, 0.39, 0.40), (0.29, 0.29, 0.62, 0.59)]),
    ('bonus.jpg', (100, 100), 'bonus_wide_b', [(0.20, 0.16, 0.39, 0.40), (0.29, 0.29, 0.62, 0.59)]),
    ('base.portrait.jpg', (0, 300), 'base_tall_b', [(0.05, 0.27, 0.31, 0.54)]),
    ('bonus.portrait.jpg', (0, 300), 'bonus_tall_b', [(0.05, 0.27, 0.31, 0.54)]),
]
for name, (ox, oy), pick, boxes in JOBS:
    path = f'assets/backgrounds/{name}'
    img = cv2.imread(path).astype(np.float32)
    edit = cv2.imread(f'source/art/fix/{pick}.png').astype(np.float32)
    sent = cv2.imread(f'source/art/fix/{pick.rsplit("_", 1)[0]}_in.png').astype(np.float32)
    S = edit.shape[0]
    mask = np.zeros((S, S), np.float32)
    for x0, y0, x1, y1 in boxes:
        mask[int(y0 * S):int(y1 * S), int(x0 * S):int(x1 * S)] = 1
    mask = cv2.GaussianBlur(mask, (0, 0), 10)[..., None]
    # match the edit's overall colour to the picture it came from (models drift a little in tone)
    keep = mask[..., 0] < 0.01
    edit = edit + (sent[keep].mean(axis=0) - edit[keep].mean(axis=0))
    region = img[oy:oy + S, ox:ox + S]
    img[oy:oy + S, ox:ox + S] = region * (1 - mask) + np.clip(edit, 0, 255) * mask
    cv2.imwrite(path, np.clip(img, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(name, 'fixed from', pick)
