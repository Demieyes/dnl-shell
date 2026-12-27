"""Cut source/symbols-low-v2.png and symbols-high-v2.png (3 x 2 each; the chunky set of 27 Dec 2026) into assets/symbols/*.png (512 x 512, clear background).
Run from the repo root:  python3 games/hot-mess/source/tools/cut_symbols.py [out folder]"""
import sys
import cv2, numpy as np
from PIL import Image
G = 'games/hot-mess/'; SIZE, ART = 512, 488
SHEETS = {'symbols-low-v2': ['L1', 'L2', 'L3', 'L4', 'L5', None], 'symbols-high-v2': ['H1', 'H2', 'H3', 'H4', 'S', 'M']}
GAPS = {'H3': [(202, 87), (328, 96)], 'M': [(305, 96)], 'L1': [(375, 102)], 'L2': [(316, 97)], 'L4': [(319, 83)], 'L5': [(259, 94)]}
LINE = 2  # px added round the outside, so the outline is as heavy as in the games that passed
DARK = (38, 12, 10); OUT = sys.argv[1] if len(sys.argv) > 1 else G + 'assets/symbols'
def calm(a):
    """less fine grain, clearer flat tones; lines and highlights stay sharp"""
    q = cv2.pyrMeanShiftFiltering(a[..., ::-1].copy(), 6, 16)[..., ::-1]
    return cv2.addWeighted(q, .8, a, .2, 0)

for sheet, names in SHEETS.items():
    a = np.array(Image.open(f'{G}source/{sheet}.png').convert('RGB')); low = a.min(axis=2)
    near = (low > 238).astype(np.uint8); ff = near.copy(); cv2.floodFill(ff, np.zeros((a.shape[0] + 2, a.shape[1] + 2), np.uint8), (2, 2), 2)
    fg = (ff != 2).astype(np.uint8); n, lab, st, cen = cv2.connectedComponentsWithStats(fg)
    for k, name in enumerate(names):
        if not name: continue
        cx, cy = k % 3 * 512 + 256, k // 3 * 512 + 256; m = np.zeros_like(fg)
        for i in range(1, n):
            if st[i][4] > 40 and abs(cen[i][0] - cx) < 256 and abs(cen[i][1] - cy) < 262: m |= (lab == i).astype(np.uint8)
        for gx, gy in GAPS.get(name, []):  # paper seen through a closed gap
            hn, hl, _, _ = cv2.connectedComponentsWithStats(((low > 225) & (m > 0)).astype(np.uint8)); i = np.bincount(hl[cy - 262 + gy:cy - 250 + gy, cx - 262 + gx:cx - 250 + gx].ravel(), minlength=2)[1:].argmax() + 1
            if i: m[cv2.dilate((hl == i).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) > 0] = 0
        # every symbol ends in its own thick dark line: the last pixels of it, mixed with paper, are painted that dark again
        al = m * 255; rgb = calm(a); e = (m > 0) & (cv2.erode(m, np.ones((3, 3), np.uint8), iterations=4) == 0); rgb[e] = DARK
        # the heavier line: the shape grown outwards in the outline's own dark brown, under the drawing
        big = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * LINE + 1, 2 * LINE + 1))) * 255, (5, 5), 0).astype(np.float32) / 255; al = al.astype(np.float32) / 255
        out = np.maximum(big, al); rgb = np.where(out[..., None] > 0, (rgb * al[..., None] + np.array(DARK) * (out - al)[..., None]) / np.maximum(out, 1e-3)[..., None], 0).clip(0, 255).astype(np.uint8); al = (out * 255).astype(np.uint8)
        im = Image.fromarray(np.dstack([rgb, al])); im = im.crop(im.getchannel('A').getbbox()); s = ART / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); c = Image.new('RGBA', (SIZE, SIZE)); c.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2)); c.save(f'{OUT}/{name}.png')
