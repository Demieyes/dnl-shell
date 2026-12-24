"""Pairs of symbols from Layer (source/symbols/pair-N.png, flat green, one in each half) -> assets/symbols, 512 px.
    python3 source/tools/make_symbols.py          (from games/cauldron-queen)"""
import cv2
import numpy as np

PAIRS = {'pair-1': ('H3', 'H2')}  # left, right


def cut(a):
    a = a.astype(np.float32)
    b, g, r = cv2.split(a)
    alpha = 1 - np.clip((g - np.maximum(r, b) - 12) / 150, 0, 1)
    alpha[alpha > .96] = 1
    alpha[alpha < .05] = 0
    un = np.maximum(alpha, .08)[..., None]
    c = np.clip((a - np.array([0, 254, 0], np.float32) * (1 - alpha[..., None])) / un, 0, 255)
    rim = cv2.dilate((alpha < .99).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    c[..., 1] = np.where(rim, np.minimum(c[..., 1], np.maximum(c[..., 2], c[..., 0]) * .97 + 3), c[..., 1])
    n, lab, st, _ = cv2.connectedComponentsWithStats((alpha > .1).astype(np.uint8))
    for k in range(1, n):
        if st[k, 4] < 60:
            alpha[lab == k] = 0
    return np.dstack([c * alpha[..., None], alpha * 255])  # premultiplied


for name, ids in PAIRS.items():
    art = cv2.imread(f'source/symbols/{name}.png')
    half = art.shape[1] // 2
    for i, sid in enumerate(ids):
        s = cut(art[:, i * half:(i + 1) * half])
        x, y, w, h = cv2.boundingRect((s[..., 3] > 20).astype(np.uint8))
        s = s[y:y + h, x:x + w]
        k = 500 / max(w, h)
        s = cv2.resize(s, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        t = np.zeros((512, 512, 4), np.float32)
        oy, ox = (512 - s.shape[0]) // 2, (512 - s.shape[1]) // 2
        t[oy:oy + s.shape[0], ox:ox + s.shape[1]] = s
        t[..., :3] = np.where(t[..., 3:4] > 0, t[..., :3] * 255 / np.maximum(t[..., 3:4], 1), 0)
        cv2.imwrite(f'assets/symbols/{sid}.png', np.clip(t, 0, 255).round().astype(np.uint8))
        print(sid, w, h)
