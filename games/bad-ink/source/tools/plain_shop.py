"""The shop with no words on it, for Engine's tile pictures (its Media Editor: "Do not use images with wording or multipliers";
the studio's rule: tile art carries no words). The game's own scene keeps its signs.
    python3 games/bad-ink/source/tools/plain_shop.py      (from the repo root; then python3 tools/make-media.py bad-ink)
Reads   games/bad-ink/source/art/shop.png
Writes  release/bad-ink/media-source/background.jpg, background-portrait.jpg
Each worded thing is given back the surface under its strokes. Inside its outline a wide median (wider than any stroke) is what
the paper, the label or the neon's glow looks like without the ink or the tube; only the pixels darker than it (ink) or brighter
than it (a lit tube) are replaced, softly, so stains, grain and everything round the words stay as painted."""
import cv2, numpy as np
from pathlib import Path
root = Path(__file__).resolve().parents[4]
im = cv2.imread(str(root / 'games/bad-ink/source/art/shop.png')); H, W = im.shape[:2]
luma = lambda a: a.astype(np.float32) @ np.float32([0.114, 0.587, 0.299])

def give_back(name, poly, k, t, grow, side='dark', feather=0, soften=1.0):
    """poly: the outline of the words (source pixels). k: median size. t: how much darker (or brighter) than the surface counts."""
    poly = np.int32(poly); x0, y0 = np.maximum(poly.min(0) - k, 0); x1, y1 = np.minimum(poly.max(0) + k, [W, H])
    crop = im[y0:y1, x0:x1].copy(); inside = np.zeros(crop.shape[:2], np.uint8); cv2.fillPoly(inside, [poly - [x0, y0]], 1)
    # the surface: a median of the pixels inside the outline only (the frame or the wall round it must not bleed in)
    src = crop.copy(); src[inside == 0] = cv2.inpaint(crop, 1 - inside, 3, cv2.INPAINT_TELEA)[inside == 0] if inside.mean() < 0.95 else src[inside == 0]
    med = cv2.medianBlur(src, k)
    d = luma(med) - luma(crop) if side == 'dark' else luma(crop) - luma(med)
    ink = ((d > t) & (inside > 0)).astype(np.uint8)
    ink = cv2.dilate(ink, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8)) & inside
    m = np.clip(cv2.GaussianBlur(ink.astype(np.float32), (0, 0), max(1.0, grow * 0.5)) * (1.6 if grow > 12 else 1.0), 0, 1)
    if feather:  # fade the change out towards the outline, except where the outline is the picture's own edge
        edge = inside.copy(); pad = cv2.copyMakeBorder(edge, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
        if x0 == 0: pad[:, 0] = pad[:, 1]
        if y0 == 0: pad[0, :] = pad[1, :]
        if x1 == W: pad[:, -1] = pad[:, -2]
        if y1 == H: pad[-1, :] = pad[-2, :]
        m *= np.clip(cv2.distanceTransform(pad, cv2.DIST_L2, 5)[1:-1, 1:-1] / feather, 0, 1)
    m = m[..., None]
    im[y0:y1, x0:x1] = (crop * (1 - m) + cv2.GaussianBlur(med, (0, 0), soften) * m).astype(np.uint8)
    print(f'{name}: {ink.sum() / max(1, inside.sum()):.0%} of its outline given back')

box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
# the certificate's title slopes down to the right; its squiggle lines, seal and signatures are not words and stay
give_back('LICENSED-ISH', [(62, 250), (262, 270), (262, 318), (62, 296)], 41, 22, 3)
give_back('DAYS SINCE LAST MISTAKE 0', box(1884, 72, 2098, 388), 151, 20, 5)
# the neon: tubes and their white-hot cores are brighter than the glow they leave on the wall. The dark rims painted round the
# tubes go with them (the mask grows 26 px), and what is put back is the glow itself, smoothed
give_back('TATTOO neon', box(2150, 0, 2720, 292), 141, 9, 26, side='bright', feather=10, soften=22)
give_back('MOM', [(2010, 906), (2069, 896), (2071, 921), (2012, 931)], 25, 24, 2)
# the bin's label: the black letters under the sign, on the yellow only
give_back('SHARPS', box(2611, 794, 2694, 822), 45, 30, 3)
out = root / 'release/bad-ink/media-source'; out.mkdir(parents=True, exist_ok=True)
cv2.imwrite(str(out / 'background.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
# the upright tile takes the same part of the shop as the game's own upright scene (make_assets.py: x 1856 to 2720)
cv2.imwrite(str(out / 'background-portrait.jpg'), cv2.resize(im[0:1536, 1856:2720], (1440, 2560), interpolation=cv2.INTER_LANCZOS4), [cv2.IMWRITE_JPEG_QUALITY, 95])
