"""The life maps of a game's painted scenes, read off the paintings themselves, so the background moves (game.sceneLife, shell/sceneLife.ts). Every
new game has them (docs/STUDIO-RULES.md, rule 26).

    python3 tools/make-scene-life.py <game-id>          (from the repo root; look at release/<id>/scene-life.jpg afterwards)

Reads games/<id>/source/scene-life.json, one entry a picture (base, base.portrait, bonus, bonus.portrait), everything in shares of the picture:
  horizon   where the water starts (left out: no water)          still     [[x0, y0, x1, y1], ...] boxes that never move (a house, a stone, the moon)
  sky_to    how far down the sky goes: above the first mountain or roof line behind it (default .6)        calm   boxes where only the sky stays put (the moon)
  sky       [x, y] points in the open sky (default: along its top)   leaves    [[x0, y0, x1, y1], ...] the only boxes whose green moves (default: all of it)
  glow      [[x0, y0, x1, y1], ...] lit things: what is bright and warm in them breathes with light
Writes assets/backgrounds/life[.portrait].png and life-bonus[.portrait].png. Red from .5 to 1: sky, more the further from any edge (the clouds drift
there and nothing tears); red .2 to .35: water, calmer at its edges. Green: leaves. Blue: lights."""
import json, os, sys
import cv2, numpy as np
ID = sys.argv[1]; G = f'games/{ID}/'; B = G + 'assets/backgrounds/'; J = json.load(open(G + 'source/scene-life.json')); OUT = f'release/{ID}'; os.makedirs(OUT, exist_ok=True); looks = []
for name, c in J.items():
    im = cv2.imread(f'{B}{name.replace("base", "base").replace(".portrait", "")}{".portrait" if "portrait" in name else ""}.jpg'); k = 1280 / max(im.shape[:2]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); H, W = im.shape[:2]
    box = lambda b: (slice(int(max(0, b[1]) * H), int(min(1, b[3]) * H)), slice(int(max(0, b[0]) * W), int(min(1, b[2]) * W)))
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]; b, g, r = (im[..., i].astype(int) for i in range(3)); still = np.zeros((H, W), bool)
    for q in c.get('still', []): still[box(q)] = True
    calm = still.copy()
    for q in c.get('calm', []): calm[box(q)] = True
    # leaves: green that is not the water's or the sky's; their ink lines go with them
    leaf = (h > 30) & (h < 82) & (s > 90) & (v > 60) & (g > b + 22); near = np.zeros((H, W), bool)
    for q in c.get('leaves', [[0, 0, 1, 1]]): near[box(q)] = True
    leaf &= near & ~still; leaf = cv2.morphologyEx(leaf.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))); leaf = cv2.dilate(leaf, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); G_ = cv2.GaussianBlur(leaf.astype(np.float32), (0, 0), 5)
    # the sky: everything reached from its top without crossing an ink line; clouds in it are part of it
    ink = cv2.dilate(((v < 62) | leaf.astype(bool) | calm).astype(np.uint8), np.ones((3, 3))); hor = int(c.get('horizon', 1) * H); free = ((ink == 0) & (np.arange(H)[:, None] < c.get('sky_to', .6) * H)).astype(np.uint8); n, lab = cv2.connectedComponents(free, connectivity=4)
    pts = c.get('sky') or [[x, .03] for x in np.linspace(.05, .95, 19)]; ids = {lab[int(y * H), int(x * W)] for x, y in pts} - {0}; sky = np.isin(lab, list(ids)).astype(np.uint8)
    edge = np.pad(sky, 1, mode='edge'); far = cv2.distanceTransform(edge, cv2.DIST_L2, 5)[1:-1, 1:-1]; t = np.clip(far / (.075 * max(H, W)), 0, 1); R = np.where(sky > 0, .5 + .5 * t * t * (3 - 2 * t), 0)
    if 'horizon' in c:
        water = (np.arange(H)[:, None] >= hor) & (h > 78) & (h < 122) & (s > 60) | (np.arange(H)[:, None] >= hor) & (r > g + 20) & (s > 140)
        water = water & ~still & (leaf == 0); water = cv2.morphologyEx(water.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9))); water[still] = 0; near = np.clip(cv2.distanceTransform(np.pad(water, 1, mode='edge'), cv2.DIST_L2, 5)[1:-1, 1:-1] / (.02 * max(H, W)), 0, 1); R = np.where(water > 0, .2 + .15 * near, R)
    L = np.zeros((H, W), np.float32)
    for q in c.get('glow', []):
        m = np.zeros((H, W), np.float32); z = box(q); m[z] = ((r[z] > 150) & (r[z] > b[z] + 50) & (s[z] > 90)).astype(np.float32); L = np.maximum(L, cv2.GaussianBlur(m, (0, 0), 2.2))
    out = np.dstack([L, G_, R]).clip(0, 1) * 255; f = 'life' + ('-bonus' if name.startswith('bonus') else '') + ('.portrait' if 'portrait' in name else '') + '.png'; cv2.imwrite(B + f, cv2.resize(out, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA).round().astype(np.uint8)); print(f, out.shape[1::-1], os.path.getsize(B + f) // 1024, 'KB')
    grey = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR) * .45; looks.append(cv2.resize((grey + out * .55).clip(0, 255).astype(np.uint8), (int(W * 640 / H), 640)))
cv2.imwrite(f'{OUT}/scene-life.jpg', np.concatenate(looks, 1))
