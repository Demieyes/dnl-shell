"""The pepper bomb glows red hot with a brass cap (it was dark iron, lost on the dark board; 28 Dec 2026: the feature symbol is the
star of the board). Run from the repo root; then bomb_blast.py, make_deck.py, tools/make-mobile.mjs."""
import os, cv2, numpy as np
from PIL import Image
G = 'games/hot-mess/'; SRC = G + 'source/M-clean.png'
if not os.path.exists(SRC): Image.open(G + 'assets/symbols/M.png').save(SRC)
im = np.array(Image.open(SRC).convert('RGBA')).astype(float); c = im[..., :3]; lum = c.mean(2); sat = c.max(2) - c.min(2)
body = (sat < 34) & (lum > 21) & (im[..., 3] > 40); yy, xx = np.mgrid[:512, :512]; parts = cv2.connectedComponents((body & (lum > 30)).astype(np.uint8))[1]; tops = [k for k in range(1, parts.max() + 1) if (parts == k).sum() > 60 and yy[parts == k].max() < 215]; cap = cv2.dilate(np.isin(parts, tops).astype(np.uint8), np.ones((3, 61))).astype(bool) & body & (yy < 197) & (xx < 300)
stops = lambda table: np.stack([np.interp(lum, [t for t, _ in table], [q[k] for _, q in table]) for k in range(3)], -1)
red = stops([(21, (120, 14, 20)), (34, (150, 20, 22)), (50, (206, 34, 24)), (66, (232, 58, 30)), (112, (255, 120, 60)), (150, (255, 196, 140))])
brass = stops([(21, (120, 62, 10)), (34, (168, 92, 14)), (50, (226, 146, 26)), (66, (250, 182, 44)), (112, (255, 224, 120)), (150, (255, 246, 200))])
c[body] = red[body]; c[cap] = brass[cap]; Image.fromarray(im.round().astype(np.uint8)).save(G + 'assets/symbols/M.png')
