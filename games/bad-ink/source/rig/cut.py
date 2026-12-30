"""Bad Ink: cut the artist's one flat drawing into parts for LLM2D (no paid split).
Marker watershed (the flood stops in the ink outlines), loose bits to the nearest part, the outline between two
parts to the one in front, and what a part hides filled from the hidden part's own colours.
    python3 cut.py <artist-idle.png> <out layers dir> [scale]"""
import sys, os, json
import numpy as np, cv2
from PIL import Image
from scipy import ndimage

src, out = sys.argv[1], sys.argv[2]
SC = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
# how far (layer px) a part is painted on under the parts in front of it. The body most: LLM2D's bend test opened a 45 px gap
# at his neck, behind the hair, when the chest leaned 6 degrees with only 18 px of it painted on.
FILL = {'body': 60, 'arm_l': 60, 'arm_r': 60}   # the arms too: the body bends less than the arm at the shoulder, so a gap opened between them
# scaled first, then cut: every layer sits on the same pixels as the picture, so the parts put back together ARE the picture
_src = Image.open(src).convert('RGBA')
im = np.asarray(_src.resize((round(_src.width * SC), round(_src.height * SC)), Image.LANCZOS)).copy()
H, W = im.shape[:2]
A = im[..., 3] > 40
lab, n = ndimage.label(A)
sizes = ndimage.sum(A, lab, range(1, n + 1))
main = lab == (1 + int(np.argmax(sizes)))
P = lambda pts: [(int(x * 1.6 * SC), int(y * 1.6 * SC)) for x, y in pts]          # points read off the 0.625 grid picture
SEEDS = {
    'head':  P([(480, 130), (560, 250), (610, 330), (540, 420), (500, 470), (330, 250), (350, 420), (350, 330), (650, 400), (610, 315), (420, 330), (560, 470), (300, 400), (700, 380), (520, 300), (640, 230), (312, 425), (344, 462), (300, 440), (330, 480)]),
    'body':  P([(430, 700), (450, 850), (480, 760), (450, 600), (470, 545), (470, 905), (380, 620), (520, 620), (560, 820), (400, 560), (500, 570), (375, 919), (475, 900), (588, 862), (360, 880), (600, 840), (300, 700), (345, 800), (570, 700), (585, 780)]),
    'arm_l': P([(295, 565), (200, 660), (130, 760), (160, 830), (250, 910), (190, 1010), (150, 1040), (280, 620), (270, 950), (230, 1000), (300, 985)]),
    'arm_r': P([(590, 585), (680, 640), (760, 690), (800, 620), (850, 520), (900, 430), (800, 330), (780, 400), (770, 470), (990, 483), (930, 450), (860, 400), (570, 560)]),
    'legs':  P([(450, 962), (560, 935), (470, 1050), (600, 1050), (560, 1200), (650, 1350), (430, 1330), (400, 1430), (700, 1440), (560, 1222), (622, 1215), (520, 1120), (390, 1480), (720, 1490), (600, 925)]),
}
ORDER = ['arm_l', 'arm_r', 'body', 'legs', 'head']                     # back to front
ID = {k: i + 2 for i, k in enumerate(ORDER)}
mk = np.zeros((H, W), np.int32)
mk[~ndimage.binary_dilation(main, iterations=3)] = 1
for k, pts in SEEDS.items():
    for x, y in pts:
        if main[y, x]: cv2.circle(mk, (x, y), 4, ID[k], -1)
        else: print('seed off the figure', k, (x, y))
rgb = im[..., :3].copy(); rgb[~A] = (128, 128, 128)
lum0 = im[..., :3].astype(np.float32) @ np.array([.299, .587, .114], np.float32)
ink0 = (lum0 < 95) & main
for k in ID.values(): pass
seedpix = mk > 1
mk[ink0 & ~seedpix] = 0
flood = rgb.copy(); flood[ink0] = (0, 0, 0)
cv2.watershed(cv2.cvtColor(flood, cv2.COLOR_RGB2BGR), mk)
mk[ink0 & ~seedpix] = -1
# ink, watershed lines (-1) and anything unlabelled: the nearest labelled inside pixel
bad = (mk <= 1) & main
idx = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True)
mk[bad] = mk[idx[0][bad], idx[1][bad]]
part = np.where(main, mk, 0)
# loose bits (drops, sparks, splash, shake lines): the nearest part
dist = {k: ndimage.distance_transform_edt(part != ID[k]) for k in ORDER}
for i in range(1, n + 1):
    comp = lab == i
    if comp is main or (comp & main).any(): continue
    ys, xs = np.nonzero(comp)
    best = min(ORDER, key=lambda k: dist[k][ys, xs].min())
    part[comp] = ID[best]
lum = im[..., :3].astype(np.float32) @ np.array([.299, .587, .114], np.float32)
ink = (lum < 85) & A
# the ink between two parts goes to the one in front
for k in reversed(ORDER):
    grow = ndimage.binary_dilation(part == ID[k], iterations=5) & ink & main
    lower = np.isin(part, [ID[j] for j in ORDER[:ORDER.index(k)]])
    part[grow & lower] = ID[k]
vis = np.zeros((H, W, 3), np.uint8)
COL = {'head': (255, 80, 80), 'body': (240, 240, 120), 'arm_l': (80, 220, 255), 'arm_r': (120, 255, 120), 'legs': (90, 110, 255)}
for k in ORDER: vis[part == ID[k]] = COL[k]
vis = (vis * 0.55 + rgb * 0.45).astype(np.uint8)
Image.fromarray(vis).resize((W // 2, H // 2)).save('/tmp/rig/parts.jpg', quality=85)
np.save('/tmp/rig/part.npy', part)
# layers: each part with what the parts in front hide filled in from its own colours
os.makedirs(out, exist_ok=True)
layers = []
for n_, k in enumerate(ORDER):
    own = part == ID[k]
    front = np.isin(part, [ID[j] for j in ORDER[ORDER.index(k) + 1:]])
    near = ndimage.binary_dilation(own, iterations=FILL.get(k, 20)) & front
    rgba = im.copy(); rgba[~own] = 0
    if near.any():
        # flat art, flat fill: every hidden pixel takes the colour of the nearest inside pixel of this part that is
        # not ink and not on the cut edge, then the fill is smoothed (no dark smears from an outline)
        edge = own & ndimage.binary_dilation(front, iterations=2)
        known = own & ~edge & ~ink
        hole = near | edge
        idx = ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True)
        fill = im[..., :3][idx[0], idx[1]].astype(np.float32)
        fill = cv2.GaussianBlur(fill, (0, 0), 3)
        rgba[hole, :3] = fill[hole].astype(np.uint8); rgba[hole, 3] = 255
    ys, xs = np.nonzero(rgba[..., 3])
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = Image.fromarray(rgba[y0:y1, x0:x1])
    f = f'{n_ + 1:02d}_{ {"legs": "stand"}.get(k, k) }.png'; crop.save(os.path.join(out, f))
    layers.append({'file': f, 'name': {'legs': 'stand'}.get(k, k), 'x': int(x0), 'y': int(y0), 'hidden': False})
    print(k, crop.size, 'at', layers[-1]['x'], layers[-1]['y'], 'filled px', int(near.sum()))
json.dump({'width': W, 'height': H, 'layers': layers}, open(os.path.join(out, 'layers.json'), 'w'), indent=1)

tiles = [Image.open(os.path.join(out, l['file'])) for l in layers]
Wt = sum(i.width for i in tiles) + 20 * (len(tiles) + 1); Ht = max(i.height for i in tiles) + 40
sheet = Image.new('RGB', (Wt, Ht), (150, 60, 160)); x = 20
for i in tiles:
    sheet.paste(i, (x, 20), i); x += i.width + 20
sheet.save('/tmp/rig/exploded.jpg', quality=88)
