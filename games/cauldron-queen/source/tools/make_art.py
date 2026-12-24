"""Logo, board frame and the spells' painted sprites, from source/ into assets/."""
import os, numpy as np, cv2
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
os.makedirs('assets/effects', exist_ok=True)
rgba = lambda f: Image.open(f).convert('RGBA')
box = lambda im: im.crop(im.getchannel('A').point(lambda v: 255 * (v > 24)).getbbox())
# logo
logo = box(rgba('source/logo/logo.png')); logo.thumbnail((960, 960), Image.LANCZOS)
logo.save('assets/titles/logo.png'); print('logo', logo.size)
# frame: where its opening is, for game.js frameArt
f = box(rgba('source/frame/frame.png')); a = np.asarray(f)[..., 3]
H, W = a.shape; row = a[H // 3:2 * H // 3].mean(0) > 90; col = a[:, 3 * W // 8:W // 2 + W // 8].mean(1) > 90
last = lambda v: int(np.flatnonzero(v[:len(v) // 5])[-1]) + 1
x0, x1, y0, y1 = last(row), W - last(row[::-1]), last(col), H - last(col[::-1])
# slimmer bars on a bigger opening, nothing stretched: the left half, longer (top and bottom pieces run into each other
# on plain wood), then turned over for the right half
K, WIN = .72, (1440, 1200)
q = np.asarray(f).astype(np.float32); q[..., :3] *= q[..., 3:] / 255
half = round((x0 + WIN[0] / K / 2)); tall = round(y0 + WIN[1] / K + (H - y1)); cutA = 895; O = 40  # both inside the plain part of the side bars
L = np.zeros((tall, half, 4), np.float32); low = tall - H
L[cutA:] = q[cutA - low:, :half]; L[:cutA] = q[:cutA, :half]
r = np.linspace(0, 1, O)[:, None, None]; z = cutA - O
L[z:cutA] = q[z:cutA, :half] * (1 - r) + q[z - low:cutA - low, :half] * r
full = np.concatenate([L, L[:, ::-1]], 1)
full = cv2.resize(full, (round(full.shape[1] * K), round(tall * K)), interpolation=cv2.INTER_AREA)
full[..., :3] /= np.maximum(full[..., 3:] / 255, 1e-3)
fr = Image.fromarray(np.clip(full, 0, 255).astype(np.uint8), 'RGBA'); fr.save('assets/frame/reels.png')
print('frameArt', fr.size, [round(x0 * K), round(y0 * K), *WIN])
# frog and broom, off magenta
c = np.asarray(Image.open('source/effects/frog-broom.png').convert('RGB')).astype(np.float32)
m = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]
back = (m > 225).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(back)
back = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 60]).astype(np.uint8)
near = cv2.dilate(back, np.ones((9, 9), np.uint8)) > 0
al = np.where(near, np.clip(1 - (m - 12) / 225, 0, 1), 1.); al[back > 0] = 0
fg = np.clip((c - (1 - al[..., None]) * np.array([253, 2, 253])) / np.maximum(al[..., None], .15), 0, 255)
# between the bristles too (right of the purple bow, which must keep its own colour)
xs = np.arange(c.shape[1])[None, :] > 1275
al = np.where(xs, np.clip(1 - np.maximum(m - 5, 0) / 200, 0, 1), al); al = np.where((al < .12) | (m > 185), 0, al)
fg = np.clip((c - (1 - al[..., None]) * np.array([253, 2, 253])) / np.maximum(al[..., None], .15), 0, 255)
fg = np.where(xs[..., None], np.dstack([fg[..., 0], fg[..., 1], np.minimum(fg[..., 2], fg[..., 1])]), fg)
print('back', c[3, 3], m[3, 3])
cut = Image.fromarray(np.dstack([fg, al * 255]).astype(np.uint8), 'RGBA')
left = box(cut.crop((0, 0, 706, 1024))); broom = box(cut.crop((706, 0, 1536, 1024)))
left.thumbnail((480, 450), Image.LANCZOS); broom.thumbnail((800, 330), Image.LANCZOS)
hsv = cv2.cvtColor(np.asarray(left)[..., :3], cv2.COLOR_RGB2HSV).astype(np.float32)
green = np.clip((hsv[..., 0] - 22) / 8, 0, 1) * (hsv[..., 0] < 100) * np.clip((hsv[..., 1] - 60) / 60, 0, 1)
for v, (turn, sat, val) in enumerate([(0, 1, 1), (42, .95, 1.05), (-13, 1.05, 1.15)]):
    h = hsv.copy(); h[..., 0] = (h[..., 0] + turn * green) % 180
    h[..., 1] = np.clip(h[..., 1] * (1 + (sat - 1) * green), 0, 255); h[..., 2] = np.clip(h[..., 2] * (1 + (val - 1) * green), 0, 255)
    Image.fromarray(np.dstack([cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2RGB), np.asarray(left)[..., 3]]), 'RGBA').save(f'assets/effects/frog{v}.webp', quality=88)
broom.save('assets/effects/broom.webp', quality=88)
# paw: claw tips where the drawn one had them, the arm carried on up by its own fur, turned over each time
p = rgba('source/effects/paw.png'); s = 500 / 1024; p = p.resize((500, 500), Image.LANCZOS)
out = Image.new('RGBA', (520, 1500)); y = 1410 - round(959 * s); out.paste(p, (12, y))
q = np.asarray(p).astype(np.float32); al = q[..., 3:] / 255; q = np.dstack([q[..., :3] * al, q[..., 3:]])  # blended as light
full = np.zeros((1500, 500, 4), np.float32); full[y:y + 500] = q[:1500 - y]
T, O = 185, 75  # each length of arm runs under the next by O rows and fades into it
ramp = np.clip((np.arange(T) - (T - O)) / O, 0, 1)[:, None, None]
while y > 0:
    top = y + O - T; piece = q[:T]
    lo = max(0, top); part = piece[lo - top:]; r = ramp[lo - top:]
    full[lo:y + O] = part * (1 - r) + full[lo:y + O] * r
    y = top
rgb = full[..., :3] / np.maximum(full[..., 3:] / 255, 1e-3)
arm = Image.fromarray(np.clip(np.dstack([rgb, full[..., 3]]), 0, 255).astype(np.uint8), 'RGBA'); out = Image.new('RGBA', (520, 1500)); out.paste(arm, (12, 0))
out.save('assets/effects/paw.webp', quality=86)
print('frog', left.size, 'broom', broom.size)
s = Image.new('RGB', (1500, 1500), (60, 90, 90))
for i in range(3): q = Image.open(f'assets/effects/frog{i}.webp'); s.paste(q, (10 + (i % 2) * 480, 10 + i // 2 * 460), q)
s.paste(broom, (100, 1000), broom); s.paste(out, (980, 0), out); s.save('/tmp/sprites.jpg')
# tease flames: the studio's own code-made fire strip (Wicker Husband's), red and green swapped into witch fire
a = np.array(Image.open('../wicker-husband/assets/decor/fire.webp').convert('RGBA')).astype(np.float32); a[..., [0, 1]] = a[..., [1, 0]] * [.88, 1]; a[..., 2] *= .8
os.makedirs('assets/decor', exist_ok=True); Image.fromarray(a.clip(0, 255).astype(np.uint8)).save('assets/decor/fire.webp', quality=82, method=5)
