"""After tools/make-live-symbols.py sheets: a burst that reaches the edge of its frame fades out over the last few pixels
instead of ending in a straight cut. Run once after the sheets are made, from the repo root."""
import glob, numpy as np
from PIL import Image
F = 256; e = np.clip(np.minimum(np.arange(F), F - 1 - np.arange(F)) / 20, 0, 1); e = e * e * (3 - 2 * e); m = np.tile(np.minimum.outer(e, e), (6, 6))
for p in glob.glob('games/hot-mess/assets/symbols/live/*.webp'):
    a = np.array(Image.open(p).convert('RGBA')).astype(np.float32); a[..., 3] *= m; Image.fromarray(a.astype(np.uint8)).save(p, quality=86, method=5); print(p)
