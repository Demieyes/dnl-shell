"""A slimmer frame from the same picture, for a bigger board and bigger symbols (30 Dec 2026: at 1280 x 720 the symbols stood 84 px,
where the market's stand about 100). Ropes, clamps and beams go to 62 % of their size round the same window; only plain plank and
the flat red of the sign are made longer, so nothing drawn is bent.   python3 games/hot-mess/source/tools/make_frame_slim.py
source/frame-flat-wide.png (the frame before) -> assets/frame/reels.png; prints game.frameArt"""
import os, shutil, numpy as np
from PIL import Image
S, A = 'games/hot-mess/source/', 'games/hot-mess/assets/frame/reels.png'
if not os.path.exists(S + 'frame-wide.png'): shutil.copy(A, S + 'frame-wide.png')
f = Image.open(S + 'frame-wide.png').convert('RGBA'); W, H = f.size; wx, wy, ww, wh = 150, 161, 1099, 916
UP = 1.2; K = .62 * UP; C = 205; r = round
size = lambda im, w, h: im.resize((max(1, r(w)), max(1, r(h))), Image.LANCZOS)
pre = lambda im: Image.fromarray(np.dstack([np.asarray(im)[..., :3] * (np.asarray(im)[..., 3:] / 255.), np.asarray(im)[..., 3]]).round().astype(np.uint8))
f = pre(f)  # colours times alpha, so scaling never pulls dark or light into the edges
OW, OH = r(ww * UP + (W - ww) * K), r(wh * UP + (H - wh) * K); CK = r(C * K)
def strip(im, cuts, need):
    """along x: the pieces named 'k' keep their shape, the plain ones between them share what is left"""
    keep = sum(r((b - a) * K) for a, b, k in cuts if k == 'k'); plain = sum(b - a for a, b, k in cuts if k == 's'); left = need - keep; h = r(im.height * K)
    sign = next((n for a, b, n in cuts if isinstance(n, int)), 0); left -= sign; o = Image.new('RGBA', (need, h)); x = 0; done = 0
    for a, b, k in cuts:
        if k == 'k': w = r((b - a) * K)
        elif isinstance(k, int): w = k
        else: done += b - a; w = r(left * done / plain) - r(left * (done - (b - a)) / plain)
        o.paste(size(im.crop((a, 0, b, im.height)), w, h), (x, 0)); x += w
    return o
o = Image.new('RGBA', (OW, OH)); need = OW - 2 * CK; e = W - 2 * C
o.paste(strip(f.crop((C, 0, W - C, C)), [(0, 145, 's'), (145, 235, 'k'), (235, 750, r(560 * UP)), (750, 840, 'k'), (840, e, 's')], need), (CK, 0))
o.paste(strip(f.crop((C, H - C, W - C, H)), [(0, 198, 's'), (198, 285, 'k'), (285, 704, 's'), (704, 791, 'k'), (791, e, 's')], need), (CK, OH - CK))
v = H - 2 * C; T = Image.Transpose.TRANSPOSE; need = OH - 2 * CK
for x0, x in ((0, 0), (W - C, OW - CK)):
    o.paste(strip(f.crop((x0, C, x0 + C, H - C)).transpose(T), [(0, 160, 's'), (160, 247, 'k'), (247, 580, 's'), (580, 668, 'k'), (668, v, 's')], need).transpose(T), (x, CK))
for sx, x in ((0, 0), (W - C, OW - CK)):
    for sy, y in ((0, 0), (H - C, OH - CK)): o.paste(size(f.crop((sx, sy, sx + C, sy + C)), CK, CK), (x, y))
a = np.asarray(o).astype(float); a[..., :3] = np.clip(a[..., :3] / np.maximum(a[..., 3:] / 255, 1 / 255), 0, 255); o = Image.fromarray(a.round().astype(np.uint8)); o.save(A)
print(f'frameArt: {{ size: [{OW}, {OH}], window: [{r(wx * K)}, {r(wy * K)}, {r(ww * UP)}, {r(wh * UP)}] }}')
b = Image.new('RGBA', o.size, (120, 120, 160, 255)); b.alpha_composite(o); b.convert('RGB').save('/tmp/hmf.jpg')
