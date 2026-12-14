"""Motion and brightness of a burst of screenshots of one game (whole image = the game area).
usage: python3 tools/review/measure.py <file> [<file> ...]   (capture order)"""
import sys, json
import numpy as np
from PIL import Image
crops = [np.asarray(Image.open(f).convert('RGB').resize((300, 168))).astype(int) for f in sys.argv[1:]]
moving = np.zeros(crops[0].shape[:2], bool)
for a, b in zip(crops, crops[1:]):
    moving |= np.abs(a - b).max(axis=2) > 28
luma = np.mean([(c[..., 0]*0.299 + c[..., 1]*0.587 + c[..., 2]*0.114).mean() / 255 for c in crops])
print(json.dumps({'motion_pct': round(float(moving.mean()) * 100, 1), 'brightness_pct': round(float(luma) * 100)}))
