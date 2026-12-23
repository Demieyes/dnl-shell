# Engine's tile pictures may carry no wording: the poster with a plain white cap front, for tools/make-media.py.
#   python3 games/wicker-husband/source/tools/plain_cap.py      (from the repo root)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
im = Image.open('games/wicker-husband/assets/character/poster.png').convert('RGBA'); a = np.asarray(im).astype(np.float32); ox, oy = 200, 277
P = lambda q: [(ox + x / 4, oy + y / 4) for x, y in q]
def poly(q): m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(P(q), fill=255); return np.asarray(m) > 0
panel = poly([(238, 130), (330, 75), (440, 25), (520, 18), (610, 42), (665, 80), (700, 125), (722, 166), (690, 184), (600, 207), (480, 246), (400, 290), (300, 355), (262, 250)])
words = poly([(338, 85), (440, 40), (560, 32), (650, 46), (712, 140), (722, 166), (700, 181), (600, 204), (500, 238), (405, 270), (352, 200)])
lum = a[..., :3].mean(-1); good = panel & ~np.asarray(Image.fromarray((lum < 175).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))).astype(bool)
yy, xx = np.mgrid[0:im.height, 0:im.width].astype(np.float32); u, v = (xx - ox - 120) / 60, (yy - oy - 35) / 40; B = np.stack([np.ones_like(u), u, v, u * u, u * v, v * v], -1)
fill = np.stack([B @ np.linalg.lstsq(B[good], a[..., c][good], rcond=None)[0] for c in range(3)], -1)  # the panel's own soft shading, carried across the words
m = np.asarray(Image.fromarray((words * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.9))).astype(np.float32)[..., None] / 255
a[..., :3] = a[..., :3] * (1 - m) + np.clip(fill, 0, 246) * m
# the buckle: its letters go and the crown, twice the size, takes their place
q = Image.fromarray(a.astype(np.uint8)); plate = (430 + 27, 850 + 23, 430 + 86, 850 + 69); crown = q.crop((430 + 45, 850 + 18, 430 + 71, 850 + 37)); d = ImageDraw.Draw(q)
d.rounded_rectangle(plate, 4, fill=(38, 28, 40, 255)); big = crown.resize((52, 38), Image.LANCZOS); k = np.asarray(big).astype(np.float32); gold = np.clip((k[..., 0] - k[..., 2] - 40) / 70, 0, 1)
big.putalpha(Image.fromarray((gold * 255).astype(np.uint8))); q.paste(big, (431 + 30, 850 + 27), big); a = np.asarray(q).astype(np.float32)
Image.fromarray(a.astype(np.uint8)).save('release/wicker-husband/media-source/character.png')
