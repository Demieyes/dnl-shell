# Cut cartoon art off a flat green screen:  python3 key.py in.png out.png
# The art has dark outlines, so the edge is clean: alpha by distance from the screen colour, then the green fringe removed.
import sys, numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
h, w, _ = im.shape
edge = np.concatenate([im[:12].reshape(-1, 3), im[-12:].reshape(-1, 3), im[:, :12].reshape(-1, 3), im[:, -12:].reshape(-1, 3)])
bg = np.median(edge, axis=0)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
# how "screen green" a pixel is: green well above red and blue, and close to the screen's own colour
dom = g - np.maximum(r, b)
dist = np.sqrt(((im - bg) ** 2).sum(-1))
bgdom = bg[1] - max(bg[0], bg[2])
k = np.clip((dom / max(bgdom, 1e-3) - 0.28) / 0.42, 0, 1) * np.clip(1 - (dist - 0.30) / 0.30, 0, 1)
alpha = 1 - k
a = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
alpha = np.asarray(a).astype(np.float32) / 255
# despill: near the cut, green may not exceed the other channels
near = np.asarray(Image.fromarray(((alpha < 0.99) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))).astype(np.float32) / 255
g2 = np.where(near > 0, np.minimum(g, np.maximum(r, b) + 0.02), g)
rgba = np.dstack([r, g2, b, alpha])
Image.fromarray((rgba * 255).round().astype(np.uint8), 'RGBA').save(out)
print(out, 'screen', (bg * 255).round().astype(int).tolist(), 'kept %.1f%%' % (100 * (alpha > 0.5).mean()))
