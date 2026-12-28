"""The board's frame, chunky (28 Dec 2026, docs/ENGINE-TOP30-STUDY.md): the same art as make_art.py cut at K = 1.35 instead of .72,
its purple wood turned dark walnut so the board stands apart from the purple shop. Free. Run from the repo root."""
import cv2, numpy as np
from PIL import Image
G = 'games/cauldron-queen/'; K, WIN, CUT, O = 1.32, (1440, 1200), 545, 40
f = Image.open(G + 'source/frame/frame.png').convert('RGBA'); f = f.crop(f.getchannel('A').point(lambda v: 255 * (v > 24)).getbbox()); a = np.asarray(f)[..., 3]
H, W = a.shape; row = a[H // 3:2 * H // 3].mean(0) > 90; col = a[:, 3 * W // 8:5 * W // 8].mean(1) > 90
last = lambda v: int(np.flatnonzero(v[:len(v) // 5])[-1]) + 1
x0, y0, y1 = last(row), last(col), H - last(col[::-1])
q = np.asarray(f).astype(np.float32).copy()
hsv = cv2.cvtColor(q[..., :3].astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
wood = (((h > 135) | (h < 9)) & (v < 200) & ~((h > 140) & (h < 172) & (s > 150) & (v > 150))).astype(np.float32); wood = cv2.GaussianBlur(wood, (0, 0), 1.2)[..., None]
g = v[..., None] / 255; walnut = np.clip(np.array([92, 58, 38], np.float32) * (g * 1.75) + 8, 0, 255)
q[..., :3] = q[..., :3] * (1 - wood) + walnut * wood
q[..., :3] *= q[..., 3:] / 255
half = round(x0 + WIN[0] / K / 2); tall = round(y0 + WIN[1] / K + (H - y1)); low = tall - H
L = np.zeros((tall, half, 4), np.float32); L[CUT:] = q[CUT - low:, :half]; L[:CUT] = q[:CUT, :half]
r = np.linspace(0, 1, O)[:, None, None]; z = CUT - O; L[z:CUT] = q[z:CUT, :half] * (1 - r) + q[z - low:CUT - low, :half] * r
full = np.concatenate([L, L[:, ::-1]], 1); full = cv2.resize(full, (round(full.shape[1] * K), round(tall * K)), interpolation=cv2.INTER_CUBIC)
full = np.clip(full, 0, 255); full[..., :3] = np.clip(full[..., :3] / np.maximum(full[..., 3:] / 255, 1e-3), 0, 255)
im = Image.fromarray(full.astype(np.uint8), 'RGBA'); im.save(G + 'assets/frame/reels.png'); print('frameArt', im.size, [round(x0 * K), round(y0 * K), *WIN], 'half', half, W // 2, 'low', low)
