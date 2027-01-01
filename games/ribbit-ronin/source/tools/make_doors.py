"""Ribbit Ronin: the sliding doors of the scene change (shell/DoorCut.svelte), drawn in code with the frame's own frog seal on them.
    python3 games/ribbit-ronin/source/tools/make_doors.py     (repo root)"""
import cv2, numpy as np
G = 'games/ribbit-ronin/assets/'; INK, RED, RED2, LIT, GOLD, GOLD2, PAPER, PAPER2, WOOD, WOOD2 = [(b, g, r) for r, g, b in ((16, 12, 18), (176, 28, 30), (128, 16, 24), (222, 58, 46), (246, 184, 58), (190, 118, 26), (250, 232, 196), (226, 196, 148), (122, 66, 34), (88, 44, 24))]
def seal():
    f = cv2.imread(G + 'frame/reels.png', -1); h, w = f.shape[:2]; d = round(w * .168); cx, cy, r = round(d * .462), round(h - d + d * .51), round(d * .45); q = np.zeros((2 * r, 2 * r, 4), np.uint8); x0 = cx - r; part = f[cy - r:min(h, cy + r), max(0, x0):cx + r]; q[:part.shape[0], max(0, -x0):max(0, -x0) + part.shape[1]] = part; return q
def doors(W, H):
    S = 2; w, h = W * S, H * S; p = np.zeros((h, w, 3), np.uint8); p[:] = RED; u = min(w, h) / 100
    R = lambda x0, y0, x1, y1, c, t=-1: cv2.rectangle(p, (round(x0), round(y0)), (round(x1), round(y1)), c, t if t < 0 else max(1, round(t)), cv2.LINE_AA)
    for side in (0, 1):
        x0, x1 = side * w / 2, (side + 1) * w / 2; R(x0, 0, x1, h, INK); m = 1.1 * u; R(x0 + m, m, x1 - m, h - m, RED); R(x0 + m, m, x1 - m, m + 1.6 * u, LIT); R(x0 + m, h - m - 1.8 * u, x1 - m, h - m, RED2)
        b = 6.5 * u; split = h * .7; px0, px1, py0, py1 = x0 + b, x1 - b, b, split
        R(px0 - 1.2 * u, py0 - 1.2 * u, px1 + 1.2 * u, py1 + 1.2 * u, INK); R(px0, py0, px1, py1, PAPER); cv2.fillPoly(p, [np.int32([(px0, py1), (px1, py1), (px1, py0 + (py1 - py0) * .62), (px0, py0 + (py1 - py0) * .86)])], PAPER2)
        # painted waves low on the paper, the frame's own curl
        yw = py1 - 9 * u; n = max(2, round((px1 - px0) / (15 * u))); step = (px1 - px0) / n; mask = np.zeros((h, w), np.uint8); cv2.rectangle(mask, (round(px0), round(py0)), (round(px1), round(py1)), 255, -1); q = p.copy()
        for i in range(-1, n + 1):
            c = (round(px0 + (i + .5) * step), round(yw + 6 * u)); cv2.circle(q, c, round(step * .62), INK, -1, cv2.LINE_AA); cv2.circle(q, c, round(step * .62 - .9 * u), (126, 98, 20), -1, cv2.LINE_AA); cv2.circle(q, c, round(step * .44), (168, 142, 48), -1, cv2.LINE_AA); cv2.circle(q, c, round(step * .26), (126, 98, 20), -1, cv2.LINE_AA)
        p[mask > 0] = q[mask > 0]
        cols, rows = max(2, round((px1 - px0) / (22 * u))), max(3, round((py1 - py0) / (20 * u)))
        for i in range(1, cols): x = px0 + (px1 - px0) * i / cols; R(x - .75 * u, py0, x + .75 * u, py1, INK); R(x - .3 * u, py0, x + .3 * u, py1, RED)
        for i in range(1, rows): y = py0 + (py1 - py0) * i / rows; R(px0, y - .75 * u, px1, y + .75 * u, INK); R(px0, y - .3 * u, px1, y + .3 * u, RED)
        wy0, wy1 = split + 5 * u, h - b; R(px0 - 1.2 * u, wy0 - 1.2 * u, px1 + 1.2 * u, wy1 + 1.2 * u, INK); R(px0, wy0, px1, wy1, WOOD); k = max(3, round((wy1 - wy0) / (6 * u)))
        for i in range(k): y = wy0 + (wy1 - wy0) * i / k; R(px0, y, px1, y + .7 * u, INK); R(px0, y + .7 * u, px1, y + 2 * u, (62, 102, 160)); R(px0, y + (wy1 - wy0) / k - 1.3 * u, px1, y + (wy1 - wy0) / k, WOOD2)
        hx = x1 - 3.3 * u if side == 0 else x0 + 3.3 * u; hy = h * .76; cv2.ellipse(p, (round(hx), round(hy)), (round(1.9 * u), round(5 * u)), 0, 0, 360, INK, -1, cv2.LINE_AA); cv2.ellipse(p, (round(hx), round(hy)), (round(1.25 * u), round(4.3 * u)), 0, 0, 360, GOLD, -1, cv2.LINE_AA); cv2.ellipse(p, (round(hx), round(hy + .6 * u)), (round(.6 * u), round(3.3 * u)), 0, 0, 360, GOLD2, -1, cv2.LINE_AA)
    s = seal(); d = round(min(w * .8, h * .5)); s = cv2.resize(s, (d, d), interpolation=cv2.INTER_CUBIC); c = (w // 2, round(h * .4)); m = np.zeros((h, w), np.uint8)
    cv2.circle(p, c, round(d * .56), INK, -1, cv2.LINE_AA); cv2.circle(p, c, round(d * .56 - 1.1 * u), GOLD, -1, cv2.LINE_AA); cv2.circle(p, c, round(d * .525 - 1.1 * u), GOLD2, -1, cv2.LINE_AA); cv2.circle(p, c, round(d * .5), INK, -1, cv2.LINE_AA)
    y, x = c[1] - d // 2, c[0] - d // 2; a = s[..., 3:] / 255.; circ = np.zeros((d, d), np.uint8); cv2.circle(circ, (d // 2, d // 2), round(d * .492), 255, -1, cv2.LINE_AA); a = a * (circ[..., None] / 255.); p[y:y + d, x:x + d] = (s[..., :3] * a + p[y:y + d, x:x + d] * (1 - a)).round()
    R(w / 2 - .55 * u, 0, w / 2 + .55 * u, h, INK)
    return cv2.resize(p, (W, H), interpolation=cv2.INTER_AREA)
for n, W, H in (('doors', 1920, 1080), ('doors.portrait', 1080, 1920)):
    import os; os.makedirs(G + 'decor', exist_ok=True); cv2.imwrite(G + f'decor/{n}.webp', doors(W, H), [cv2.IMWRITE_WEBP_QUALITY, 88])
