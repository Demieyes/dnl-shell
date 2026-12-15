"""Five low symbols from one picture: the studio's repeatable low-symbol recipe.

    python3 tools/make-tier-symbols.py <symbol.png> <out-folder> [--plan plan.json]

The picture is one object (a gem, a rune stone, a shell) with a coloured centre and a gold setting,
already cut out (see-through background). Each pay level gets the same object in its own colour,
and the lower the level, the plainer the setting and the smaller the symbol, so the five read as
one family and the best one reads as the best:

    L1  own colour, gold setting, full size
    L2  second colour, gold setting, 96 %
    L3  third colour, silver setting, 92 %
    L4  fourth colour, silver setting, 88 %
    L5  fifth colour, bronze setting, 84 %

The centre is found by its colour (the hue range given as centre_hue), recoloured by shifting its
hue, and everything else that is gold is turned silver or bronze. Change the plan to suit a game.
"""
import json, sys
import numpy as np, cv2
from PIL import Image

PLAN = {
    'centre_hue': [[165, 180]],   # OpenCV hue (0-180) of the picture's centre: ruby red (gold's dark edge sits at 0-12)
    'tiers': [
        {'name': 'L1', 'hue': 0, 'setting': 'gold', 'size': 1.00},     # ruby
        {'name': 'L2', 'hue': 112, 'setting': 'gold', 'size': 0.96},   # sapphire
        {'name': 'L3', 'hue': 62, 'setting': 'silver', 'size': 0.92},  # emerald
        {'name': 'L4', 'hue': 140, 'setting': 'silver', 'size': 0.88}, # amethyst
        {'name': 'L5', 'hue': 21, 'setting': 'bronze', 'size': 0.84},  # topaz
    ],
}

src, out = sys.argv[1], sys.argv[2]
if '--plan' in sys.argv:
    PLAN.update(json.load(open(sys.argv[sys.argv.index('--plan') + 1])))

img = Image.open(src).convert('RGBA')
rgba = np.array(img)
bgr = cv2.cvtColor(rgba[..., :3], cv2.COLOR_RGB2BGR)
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.int16)
h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
opaque = rgba[..., 3] > 8

# the centre: pixels of its hue, closed and with holes filled (glints and facet highlights belong to it)
centre = np.zeros(h.shape, bool)
for lo, hi in PLAN['centre_hue']:
    centre |= (h >= lo) & (h <= hi) & (s > 70) & opaque
centre = cv2.morphologyEx(centre.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
n, lab, stats, _ = cv2.connectedComponentsWithStats(centre)
biggest = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
centre = (lab == biggest).astype(np.uint8)
inv = 1 - centre
nb, blab = cv2.connectedComponents(inv)
edge = set(np.unique(np.concatenate([blab[0], blab[-1], blab[:, 0], blab[:, -1]])))
centre = (centre | (~np.isin(blab, list(edge)) & (blab > 0))).astype(bool)
# the gold: warm, saturated, outside the centre
gold = (h >= 12) & (h <= 38) & (s > 60) & opaque & ~centre
base_hue = int(np.median(h[centre & (s > 70)]))

for tier in PLAN['tiers']:
    t = hsv.copy()
    t[..., 0] = np.where(centre, (h - base_hue + tier['hue']) % 180, h)
    if tier['hue'] in range(10, 40):        # a yellow-orange centre: lighter, so it parts from the gold and from the darker gems in grey
        t[..., 2] = np.where(centre, np.minimum(v + 40, 255), t[..., 2])
    if tier['setting'] == 'silver':
        t[..., 1] = np.where(gold, s * 0.12, t[..., 1])
        t[..., 2] = np.where(gold, np.minimum(v * 1.02 + 8, 255), t[..., 2])
        t[..., 0] = np.where(gold, 105, t[..., 0])
    elif tier['setting'] == 'bronze':
        t[..., 0] = np.where(gold, np.maximum(h - 9, 0), t[..., 0])
        t[..., 1] = np.where(gold, s * 0.8, t[..., 1])
        t[..., 2] = np.where(gold, v * 0.78, t[..., 2])
    rgb = cv2.cvtColor(cv2.cvtColor(t.astype(np.uint8), cv2.COLOR_HSV2BGR), cv2.COLOR_BGR2RGB)
    piece = Image.fromarray(np.dstack([rgb, rgba[..., 3]]), 'RGBA')
    size = round(piece.size[0] * tier['size'])
    piece = piece.resize((size, size), Image.LANCZOS)
    canvas = Image.new('RGBA', img.size, (0, 0, 0, 0))
    canvas.paste(piece, ((img.size[0] - size) // 2, (img.size[1] - size) // 2), piece)
    canvas.save(f"{out}/{tier['name']}.png")
    print(tier['name'], tier['setting'], size)
