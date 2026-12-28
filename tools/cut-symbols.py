"""Cut a sheet of symbols on white paper (a grid of 512 px cells, drawn in one go so they are all by one hand) into assets/symbols/*.png.
  python3 tools/cut-symbols.py <id> <sheet in games/<id>/source> <columns> H1,H2,...   [--holes S,H4]   [--only L5]
Every symbol gets the same clean dark edge; --holes: symbols with paper showing through a closed gap (handles, hoops). "-" skips a cell."""
import argparse
import cv2, numpy as np
from PIL import Image
p = argparse.ArgumentParser(); p.add_argument('id'); p.add_argument('sheet'); p.add_argument('cols', type=int); p.add_argument('names'); p.add_argument('--holes', default=''); p.add_argument('--only', default=''); o = p.parse_args()
G = f'games/{o.id}/'; SIZE, ART, LINE, CELL = 512, 492, 3, 512; DARK = np.array((38, 12, 10), np.float32); K = np.ones((3, 3), np.uint8)
a = np.array(Image.open(G + 'source/' + o.sheet).convert('RGB')); H, W = a.shape[:2]; light = a.min(axis=2)
ff = (light > 236).astype(np.uint8); cv2.floodFill(ff, np.zeros((H + 2, W + 2), np.uint8), (2, 2), 2)
fg = (ff != 2).astype(np.uint8); n, lab, st, cen = cv2.connectedComponentsWithStats(fg)
for k, name in enumerate(o.names.split(',')):
    if name == '-' or (o.only and name not in o.only.split(',')): continue
    cx, cy = k % o.cols * CELL + CELL / 2, k // o.cols * CELL + CELL / 2
    big = max((i for i in range(1, n) if abs(cen[i][0] - cx) < CELL / 2 and abs(cen[i][1] - cy) < CELL / 2), key=lambda i: st[i][4])
    m = (lab == big).astype(np.uint8)  # loose marks beside a symbol are left out: they turn to dust at board size
    if name in o.holes.split(','):
        hn, hl, hs, _ = cv2.connectedComponentsWithStats(((light > 246) & (m > 0)).astype(np.uint8))
        for i in range(1, hn):
            if hs[i][4] > 250: m[cv2.dilate((hl == i).astype(np.uint8), K, iterations=2) > 0] = 0
    s = cv2.GaussianBlur(cv2.erode(m, K, iterations=2).astype(np.float32), (3, 3), 0)
    e = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * LINE + 1,) * 2)).astype(np.float32), (3, 3), 0)
    rgb = a.astype(np.float32) * s[..., None] + DARK * (1 - s[..., None])
    im = Image.fromarray(np.dstack([rgb.clip(0, 255).astype(np.uint8), (e * 255).astype(np.uint8)])); im = im.crop(im.getchannel('A').getbbox())
    f = ART / max(im.size); im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    c = Image.new('RGBA', (SIZE, SIZE)); c.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2)); c.save(f'{G}assets/symbols/{name}.png')
