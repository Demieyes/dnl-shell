"""Cut source/symbols.png into assets/symbols/*.png (512 x 512, clear background). Run from the repo root."""
from pathlib import Path
import cv2, numpy as np
from PIL import Image
G = Path('games/hot-mess'); SIZE, ART = 512, 458
a = np.array(Image.open(G / 'source/symbols.png').convert('RGB'))
near = (a.min(axis=2) > 236).astype(np.uint8); ff = near.copy()
cv2.floodFill(ff, np.zeros((a.shape[0] + 2, a.shape[1] + 2), np.uint8), (2, 2), 2)
fg = (ff != 2).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(fg, np.ones((9, 9), np.uint8)))
cells = {'H1': (0, 0), 'H2': (1, 0), 'H3': (2, 0), 'H4': (3, 0), 'L1': (0, 1), 'L2': (1, 1), 'L3': (2, 1), 'L4': (3, 1), 'L5': (0, 2), 'M': (1, 2), 'S': (2, 2)}
centres = {k: ((c + .5) * 384 - 10, (.5 + r) * 341 - 20) for k, (c, r) in cells.items()}
own = {k: np.zeros(fg.shape, np.uint8) for k in cells}
for i in range(1, n):
    if st[i][4] < 60: continue
    x, y = st[i][0] + st[i][2] / 2, st[i][1] + st[i][3] / 2
    if x > 1152 and y > 672: continue  # the milk bottle is not a symbol
    k = min(centres, key=lambda q: (centres[q][0] - x) ** 2 + (centres[q][1] - y) ** 2)
    own[k] |= ((lab == i) & (fg > 0)).astype(np.uint8)
for k, m in own.items():
    if k == 'H3':  # paper showing through between his legs and tail (his eyes, higher up, stay white)
        gap = (near > 0) & (m > 0) & (np.arange(1024)[:, None] > 175)
        m[cv2.dilate(gap.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 0
    # the picture's own edge pixels are dark outline mixed with white: the darker, the more solid
    grey = a.min(axis=2).astype(np.float32); inner = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=2)
    alpha = np.where(inner > 0, 255, np.where(m > 0, np.clip((250 - grey) * 1.25, 0, 255), 0)).astype(np.uint8)
    rgb = a.copy()
    edge = (m > 0) & (inner == 0); rgb[edge] = np.minimum(rgb[edge], 40)  # no white fringe on a dark board
    if k == 'M':  # the bomb: black instead of red, so it stands out from the red pepper and the crawfish
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); red = ((hsv[..., 0] < 5) | (hsv[..., 0] > 172)) & (hsv[..., 1] > 150) & (np.arange(1024)[:, None] > 738)
        v = hsv[..., 2].astype(np.float32) / 255
        for c, t in enumerate((92, 78, 104)): rgb[..., c] = np.where(red, np.clip(v * t, 0, 255), rgb[..., c])
    out = Image.fromarray(np.dstack([rgb, alpha])); out = out.crop(out.getchannel('A').getbbox())
    s = ART / max(out.size); out = out.resize((round(out.width * s), round(out.height * s)), Image.LANCZOS)
    c = Image.new('RGBA', (SIZE, SIZE)); c.paste(out, ((SIZE - out.width) // 2, (SIZE - out.height) // 2)); c.save(G / f'assets/symbols/{k}.png')
