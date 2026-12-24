"""The Buy coin and her pictures on the bonus's start and total cards, from the game's own art.  python3 source/tools/make_ui.py"""
import math, numpy as np, cv2
from PIL import Image, ImageFilter
import make_cards as mc
S = 720; c = S / 2; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); r = np.hypot(xx - c, yy - c) / c; th = np.arctan2(yy - c, xx - c); a = np.zeros((S, S, 4), np.float32)
def ring(r0, r1, col): m = np.clip((r - r0) * c, 0, 1) * np.clip((r1 - r) * c, 0, 1); a[..., :3] = a[..., :3] * (1 - m[..., None]) + col * m[..., None]; a[..., 3] = np.maximum(a[..., 3], m * 255)
shine = (.5 + .5 * np.cos(th + 2.2))[..., None]
ring(-1, .985, np.array((38, 12, 30), np.float32)); ring(.80, .955, np.array((150, 84, 18), np.float32) * (1 - shine) + np.array((255, 226, 120), np.float32) * shine); ring(.835, .90, np.array((255, 214, 96), np.float32) * (1 - shine) + np.array((168, 96, 24), np.float32) * shine)
g = np.clip(1.05 - r * 1.05, 0, 1)[..., None]; ring(-1, .80, np.array((52, 14, 84), np.float32) + g * np.array((90, 215, 40), np.float32))
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
d = np.array(im)
for k in range(12):  # studs round the rim
    x, y = c + math.cos(k * math.pi / 6) * c * .878, c + math.sin(k * math.pi / 6) * c * .878; cv2.circle(d, (int(x), int(y)), 17, (92, 20, 66, 255), -1, cv2.LINE_AA); cv2.circle(d, (int(x), int(y)), 13, (255, 96, 196, 255), -1, cv2.LINE_AA); cv2.circle(d, (int(x - 4), int(y - 4)), 4, (255, 226, 246, 255), -1, cv2.LINE_AA)
im = Image.fromarray(d); q = mc.art('H3', 520); sh = Image.new('RGBA', im.size); sh.paste((10, 0, 16, 190), (int(c - q.width / 2), int(c - q.height / 2 - 38)), q.getchannel('A')); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (0, 12)); im.alpha_composite(q, (int(c - q.width / 2), int(c - q.height / 2 - 46)))
import os; os.makedirs('assets/ui', exist_ok=True); im.resize((300, 300), Image.LANCZOS).save('assets/ui/buy-coin.webp', quality=92)
for name, clip, t in (('start', 'M4', 1.2), ('end', 'bigwin', 1.4)):
    p = mc.pose(clip, t, 1000); p.save(f'assets/decor/card-{name}.webp', quality=88); print(name, p.size)
