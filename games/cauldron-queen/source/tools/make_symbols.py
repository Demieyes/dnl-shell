"""Pairs of symbols from Layer (source/symbols/pair-N.png, flat green, one in each half) -> assets/symbols, 512 px.
    python3 source/tools/make_symbols.py          (from games/cauldron-queen)"""
import cv2
import numpy as np

PAIRS = {'pair-1': ('H3', 'H2'), 'pair-2': ('W', 'S'), 'pair-3': ('H4', 'L1'), 'pair-4': ('L2', 'L3'), 'pair-5': ('L4', 'L5')}  # left, right
FILL = {'W': 508, 'S': 508, 'L1': 470, 'L2': 480, 'L3': 480, 'L4': 490, 'L5': 490}
# the spells: full scenes, two to a picture either side of a white bar -> rounded cards with an edge in the spell's colour
CARDS = {'cards-1': ('M1', 'M2'), 'cards-2': ('M3', 'M4'), 'card-3': ('M5',)}
EDGE = {'M1': (143, 236, 90), 'M2': (206, 120, 255), 'M3': (255, 110, 196), 'M4': (206, 240, 70), 'M5': (255, 150, 214)}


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
    art = cv2.imread(f'source/symbols/{name}.png', cv2.IMREAD_UNCHANGED)
    half = art.shape[1] // 2
    for i, sid in enumerate(ids):
        part = art[:, i * half:(i + 1) * half]
        if part.shape[2] == 4:  # Layer sent it back already cut out
            s = part.astype(np.float32)
            s[..., :3] *= s[..., 3:4] / 255
        else:
            s = cut(part)
        # nothing of its neighbour: loose pieces that touch the picture's side go
        n, lab, st, _ = cv2.connectedComponentsWithStats((s[..., 3] > 20).astype(np.uint8))
        for j in range(1, n):
            if st[j, 4] < 900 and (st[j, 0] < 14 or st[j, 0] + st[j, 2] > half - 14):
                s[lab == j] = 0
        x, y, w, h = cv2.boundingRect((s[..., 3] > 20).astype(np.uint8))
        s = s[y:y + h, x:x + w]
        k = FILL.get(sid, 500) / max(w, h)
        s = cv2.resize(s, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        t = np.zeros((512, 512, 4), np.float32)
        oy, ox = (512 - s.shape[0]) // 2, (512 - s.shape[1]) // 2
        t[oy:oy + s.shape[0], ox:ox + s.shape[1]] = s
        t[..., :3] = np.where(t[..., 3:4] > 0, t[..., :3] * 255 / np.maximum(t[..., 3:4], 1), 0)
        cv2.imwrite(f'assets/symbols/{sid}.png', np.clip(t, 0, 255).round().astype(np.uint8))
        print(sid, w, h)


def rounded(n, m, r):
    z = np.zeros((n, n), np.uint8)
    cv2.rectangle(z, (m + r, m), (n - 1 - m - r, n - 1 - m), 255, -1)
    cv2.rectangle(z, (m, m + r), (n - 1 - m, n - 1 - m - r), 255, -1)
    for x in (m + r, n - 1 - m - r):
        for y in (m + r, n - 1 - m - r):
            cv2.circle(z, (x, y), r, 255, -1)
    return z.astype(np.float32)[..., None] / 255


TOP = {'M1': .34, 'M2': .35, 'M3': .35, 'M4': .25, 'M5': 0}  # which part of the taller picture the square keeps
for name, ids in CARDS.items():
    art = cv2.imread(f'source/symbols/{name}.png')
    if art is None:
        continue
    for i, sid in enumerate(ids):
        part = art
        if len(ids) == 2:
            white = np.where((art.min(2) > 225).mean(0) > .9)[0]
            part = art[:, :white.min() - 3] if i == 0 else art[:, white.max() + 4:]
        h, w = part.shape[:2]
        side = min(h, w)
        y = int((h - side) * TOP[sid])
        part = cv2.resize(part[y:y + side, (w - side) // 2:(w - side) // 2 + side], (1024, 1024), interpolation=cv2.INTER_CUBIC).astype(np.float32)
        out = np.zeros((1024, 1024, 4), np.float32)
        for m, r, fill in ((8, 122, (40, 10, 24)), (26, 106, EDGE[sid][::-1]), (52, 84, None)):
            k = rounded(1024, m, r)
            out[..., :3] = out[..., :3] * (1 - k) + (part if fill is None else np.array(fill, np.float32)) * k
            out[..., 3:] = np.maximum(out[..., 3:], k * 255)
        cv2.imwrite(f'assets/symbols/{sid}.png', cv2.resize(out, (512, 512), interpolation=cv2.INTER_AREA).round().astype(np.uint8))
