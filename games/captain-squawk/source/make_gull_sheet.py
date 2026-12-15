"""Captain Squawk: the seagull sheet (decor/flyer.png) from the painted 2 x 2 Layer sheet (source/gull-sheet.png,
1536 x 1024 on flat green): each frame keyed, then placed in a square cell of the 2 x 2 output with its beak at
the same point, so the bird holds still in the air while its wings beat. 1024 x 1024 out."""
import os
import numpy as np
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
src = np.asarray(Image.open(os.path.join(here, 'gull-sheet.png')).convert('RGB')).astype(np.int16)
H, W = src.shape[:2]
CELL = 512
out = Image.new('RGBA', (CELL * 2, CELL * 2), (0, 0, 0, 0))


def key(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    a = np.clip(255 - (g - np.maximum(r, b) - 40) * 4, 0, 255)
    g2 = np.minimum(g, np.maximum(r, b) + 6)
    return np.dstack([r, g2, b, a]).astype(np.uint8)


frames = []
for k in range(4):
    x0, y0 = (k % 2) * W // 2, (k // 2) * H // 2
    cell = key(src[y0:y0 + H // 2, x0:x0 + W // 2])
    rgb = cell[..., :3].astype(int)
    # the beak: strongly yellow pixels
    yellow = (rgb[..., 0] > 200) & (rgb[..., 1] > 150) & (rgb[..., 2] < 90) & (cell[..., 3] > 200)
    ys, xs = np.nonzero(yellow)
    frames.append((Image.fromarray(cell, 'RGBA'), xs.mean(), ys.mean()))
    print(f'frame {k + 1}: beak at {xs.mean():.0f},{ys.mean():.0f}')

# every frame scaled the same, beak at the same spot in its cell
scale = CELL / (W // 2) * 0.84
bx, by = CELL * 0.66, CELL * 0.5
for k, (im, x, y) in enumerate(frames):
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    cell = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    cell.alpha_composite(im, (round(bx - x * scale), round(by - y * scale)))
    out.alpha_composite(cell, ((k % 2) * CELL, (k // 2) * CELL))
out.save(os.path.join(here, '..', 'assets', 'decor', 'flyer.png'))
print('decor/flyer.png')
