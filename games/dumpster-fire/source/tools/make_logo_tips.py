# Cuts the flame crowns off the fire letters (ALLEY; first written for Dumpster Fire's FIRE) of assets/titles/logo.png, so the logo's fire can flicker
# (shell/LogoArt.svelte, game.logoLife.tips). The logo itself is untouched: each crown is drawn over it, scaled
# up from its base only (never below its own size), so the painted crown under it never shows.
#   python3 -I make_logo_tips.py
# The crown is the flame-coloured part joined to the FIRE word above the cut line, plus its own dark ink line
# (not the green DUMPSTER letters'). Its lowest 30 px fade out, so it melts into the letter it grows from.
import os, json
import numpy as np, cv2
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
game = os.path.dirname(os.path.dirname(here))
im = np.array(Image.open(os.path.join(game, 'assets', 'titles', 'logo.png')).convert('RGBA'))
rgb, a = im[..., :3], im[..., 3]
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
H, W = a.shape
CUT, FEATHER = 360, 30
# Trash Alley logo (Dec 2026): the ALLEY letters' crowns, one piece per letter (the low points between them)
SPLITS = [298, 414, 534, 664, 794, 962]

flame = ((hsv[..., 0] <= 34) & (hsv[..., 1] > 110) & (hsv[..., 2] > 140) & (a > 200)).astype(np.uint8)
top = flame[:CUT + 40]
n, lab = cv2.connectedComponents(top, connectivity=8)
keep = set(np.unique(lab[CUT:CUT + 40][top[CUT:CUT + 40] > 0])) - {0}
m = np.isin(lab, list(keep)).astype(np.uint8)
dark = ((hsv[..., 2] < 90) & (a > 30)).astype(np.uint8)[:CUT + 40]
green = ((hsv[..., 0] > 38) & (hsv[..., 0] < 95) & (hsv[..., 1] > 60)).astype(np.uint8)[:CUT + 40]
grow = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
m = np.clip(m + (grow & dark & (1 - green)), 0, 1)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
mask = np.zeros((H, W), np.float32)
mask[:CUT + 40] = m
mask[CUT:] = 0
ramp = np.clip((CUT - np.arange(H)) / FEATHER, 0, 1)[:, None]
mask = cv2.GaussianBlur(mask, (3, 3), 0) * ramp

out = os.path.join(game, 'assets', 'titles')
tips = []
for i in range(len(SPLITS) - 1):
    x0, x1 = SPLITS[i], SPLITS[i + 1]
    col = mask[:, x0:x1]
    rows = np.where(col.max(axis=1) > 0.02)[0]
    y0 = max(0, rows.min() - 2)
    piece = im[y0:CUT, x0:x1].copy()
    piece[..., 3] = (piece[..., 3] * col[y0:CUT]).astype(np.uint8)
    name = f'fire_tip_{i}.png'
    Image.fromarray(piece).save(os.path.join(out, name))
    tips.append({'src': f'titles/{name}', 'box': [round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(CUT / H, 4)]})
print(json.dumps(tips))
