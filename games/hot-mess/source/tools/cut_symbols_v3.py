"""Cut source/symbols-v3.png (4 x 3 cells of 512; the flat cartoon set of 27 Dec 2026, drawn to match the gator) into assets/symbols/*.png.
Run from the repo root:  python3 games/hot-mess/source/tools/cut_symbols_v3.py [out folder]"""
import sys
import cv2, numpy as np
from PIL import Image
G = 'games/hot-mess/'; SIZE, ART = 512, 492; DARK = np.array((38, 12, 10), np.float32); LINE = 3
OUT = sys.argv[1] if len(sys.argv) > 1 else G + 'assets/symbols'
NAMES = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'S', 'M']
HOLES = {'S'}  # paper seen through the pot's handles
a = np.array(Image.open(G + 'source/symbols-v3.png').convert('RGB')); a[1024:, :512] = 255
# L5 again (the first one had star eyes, like an emoji)
a[1024:, :512] = np.array(Image.open(G + 'source/symbol-L5-v3.png').convert('RGB').resize((512, 512), Image.LANCZOS))
H, W = a.shape[:2]
near = (a.min(axis=2) > 236).astype(np.uint8); ff = near.copy(); cv2.floodFill(ff, np.zeros((H + 2, W + 2), np.uint8), (2, 2), 2)
fg = (ff != 2).astype(np.uint8); n, lab, st, cen = cv2.connectedComponentsWithStats(fg)
for k, name in enumerate(NAMES):
    cx, cy = k % 4 * 512 + 256, k // 4 * 512 + 256
    ids = [i for i in range(1, n) if abs(cen[i][0] - cx) < 256 and abs(cen[i][1] - cy) < 256]; big = max(ids, key=lambda i: st[i][4])
    m = (lab == big).astype(np.uint8)  # the shiver marks beside the ice pepper are left out: they turn to dust at board size
    if name in HOLES:
        hn, hl, hs, _ = cv2.connectedComponentsWithStats(((a.min(axis=2) > 244) & (m > 0)).astype(np.uint8))
        for i in range(1, hn):
            if hs[i][4] > 250: m[cv2.dilate((hl == i).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) > 0] = 0
    s = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=2).astype(np.float32); s = cv2.GaussianBlur(s, (3, 3), 0)
    o = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * LINE + 1,) * 2)).astype(np.float32); o = cv2.GaussianBlur(o, (3, 3), 0)
    rgb = a.astype(np.float32) * s[..., None] + DARK * (1 - s[..., None])
    im = Image.fromarray(np.dstack([rgb.clip(0, 255).astype(np.uint8), (o * 255).astype(np.uint8)])); im = im.crop(im.getchannel('A').getbbox())
    f = ART / max(im.size); im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    c = Image.new('RGBA', (SIZE, SIZE)); c.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2)); c.save(f'{OUT}/{name}.png')
