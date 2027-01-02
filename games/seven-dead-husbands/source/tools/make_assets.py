"""Seven Dead Husbands: the painted pictures cut and sized for the shell, and the live rigs' files.
    python3 games/seven-dead-husbands/source/tools/make_assets.py <art folder> <LLM2D folder>
The originals are not in the repo (D:\\Slot\\Downloads\\SevenDeadHusbands-Art.zip on Dylan's computer)."""
import os, sys, glob, shutil
import cv2, numpy as np
SRC, TOOL, G = sys.argv[1], sys.argv[2], 'games/seven-dead-husbands/assets/'
rd = lambda f: cv2.imread(f'{SRC}/{f}', -1)
def wr(f, p, q=92): os.makedirs(os.path.dirname(G + f), exist_ok=True); cv2.imwrite(G + f, p.clip(0, 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_WEBP_QUALITY, q]); print(f, p.shape[1::-1])
def trim(p, a=8): ys, xs = np.where(p[..., 3] > a); return p[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def scaled(p, w, h): p = p.astype(np.float32); p[..., :3] *= p[..., 3:] / 255; q = cv2.resize(p, (w, h), interpolation=cv2.INTER_AREA if w < p.shape[1] else cv2.INTER_CUBIC).clip(0, 255); q[..., :3] /= np.maximum(q[..., 3:] / 255, 1e-3); return q.clip(0, 255)
def fit(p, w, h, k=1.0): s = min(w * k / p.shape[1], h * k / p.shape[0]); q = scaled(p, round(p.shape[1] * s), round(p.shape[0] * s)); o = np.zeros((h, w, 4), np.float32); y, x = (h - q.shape[0]) // 2, (w - q.shape[1]) // 2; o[y:y + q.shape[0], x:x + q.shape[1]] = q; return o
# scenes, at their full drawn detail
for f, n in (('Parlour-Wide', 'base'), ('Graveyard-Wide', 'bonus')): wr(f'backgrounds/{n}.jpg', cv2.resize(rd(f'Scenes/{f}.png')[..., :3], (2560, 1440), interpolation=cv2.INTER_AREA))
for f, n in (('Parlour-Tall', 'base'), ('Graveyard-Tall', 'bonus')): wr(f'backgrounds/{n}.portrait.jpg', cv2.resize(rd(f'Scenes/{f}.png')[..., :3], (1440, 2560), interpolation=cv2.INTER_AREA))
# the symbols' still pictures: the same 440 canvas as their rigs, so picture and rig are one size
for d in sorted(glob.glob(f'{TOOL}/subjects/widow_symbols/layers/*')):
    n = os.path.basename(d); o = None
    for l in ('box', 'body', 'hour', 'minute', 'hub'):
        if not os.path.exists(f'{d}/{l}.png'): continue
        p = cv2.imread(f'{d}/{l}.png', -1).astype(np.float32); a = p[..., 3:] / 255; q = np.dstack([p[..., :3] * a, a * 255]); o = q if o is None else q + o * (1 - a)
    o[..., :3] /= np.maximum(o[..., 3:] / 255, 1e-3)
    if n[0] == 'W' and n != 'W1': continue
    wr(f'symbols/{"W" if n == "W1" else n}.png', scaled(o, 512, 512))
# the rigs, their pages as WebP
for d in [f'{TOOL}/subjects/widow/out/rig'] + sorted(glob.glob(f'{TOOL}/subjects/widow_symbols/out/*')):
    for b in glob.glob(d + '/*.l2db'):
        n = 'widow' if b.endswith('widow.l2db') else os.path.basename(d); os.makedirs(G + 'rigs', exist_ok=True); shutil.copy(b, f'{G}rigs/{n}.l2db'); t = open(b.replace('.l2db', '.atlas')).read(); pages = [l for l in t.split('\n') if l.endswith('.png')]; assert len(pages) == 1, pages
        cv2.imwrite(f'{G}rigs/{n}.webp', cv2.imread(f'{d}/{pages[0]}', -1), [cv2.IMWRITE_WEBP_QUALITY, 94]); open(f'{G}rigs/{n}.atlas', 'w').write(t.replace(pages[0], n + '.webp'))
# the frame, with its window measured
f = cv2.copyMakeBorder(trim(rd('UI/Reel-Frame-Transparent.png')), 28, 28, 28, 28, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); m = f[..., 3] < 20; cy, cx = f.shape[0] // 2, f.shape[1] // 2; run = lambda v, i: (i - int(np.argmin(v[:i + 1][::-1])) + 1, i + int(np.argmin(v[i:])))
x0, x1 = run(m[cy], cx); y0, y1 = run(m[:, cx], cy); wr('frame/reels.png', f); print('frameArt: size', f.shape[1::-1], 'window', [x0, y0, x1 - x0, y1 - y0])
wr('titles/logo.png', fit(trim(rd('UI/Logo-Transparent.png')), 1100, 1000)); w = rd('Character/Widow.png')
