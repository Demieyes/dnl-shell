"""The bonus chest with a big raised FS across its front, and the pirate flag with a raised WILD (Dylan, Dec 27 and 28 2026).
Run from the repo root, after tools/cut-symbols.py; then tools/make-mobile.mjs."""
import os, sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); from letters import letters, GOLD, ICE
SRC, OUT = 'games/captain-squawk/source/', 'games/captain-squawk/assets/symbols/'
s = Image.open(SRC + 'S-clean.png').convert('RGBA')
s.alpha_composite(letters([('F', 152, 366, 4, 1), ('S', 336, 370, -5, 1)], 268, ICE, deep=24, bevel=11, ink=11)); s.save(OUT + 'S.png')
if not os.path.exists(SRC + 'W-clean.png'): Image.open(OUT + 'W.png').save(SRC + 'W-clean.png')
w = np.array(Image.open(SRC + 'W-clean.png').convert('RGBA'))
# the sliver of white left between the pole and the cloth
bad = (w[..., :3].min(2) > 150) & (np.arange(512)[None, :] < 130) & (np.arange(512)[None, :] > 95); w[cv2.dilate(bad.astype(np.uint8), np.ones((5, 5))) > 0] = (38, 12, 10, 255)
# folds in the cloth: a light and a dark band along each wave
c = w[..., :3].astype(int); cloth = (w[..., 3] > 200) & (c.max(2) < 84) & (c[..., 2] > 42) & (c[..., 2] >= c[..., 0])
yy, xx = np.mgrid[:512, :512]; wave = np.sin((xx + (yy - 200) * .32) / 27.0 + .5)
for hit, add in ((wave > .45, (30, 32, 52)), (wave > .86, (22, 24, 34)), (wave < -.55, (-22, -20, -20))):
    w[..., :3] = np.where((cloth & hit)[..., None], np.clip(w[..., :3].astype(int) + add, 0, 255), w[..., :3]).astype(np.uint8)
w = Image.fromarray(w)
w.alpha_composite(letters([('W', 112, 372, 5, 1.0), ('I', 226, 362, 2, 1.0), ('L', 302, 366, -3, 1.0), ('D', 410, 378, -7, 1.0)], 168, GOLD, deep=20, bevel=8, ink=10)); w.save(OUT + 'W.png')
