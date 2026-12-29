# Split a keyed sheet into its icons:  python3 split.py sheet_rgba.png cols rows outdir name1,name2,...
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage
src, cols, rows, outdir, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split(',')
im = Image.open(src).convert('RGBA'); a = np.asarray(im)[..., 3] > 40
lab, n = ndimage.label(a)
h, w = a.shape
boxes = {}
for i, sl in enumerate(ndimage.find_objects(lab), 1):
    area = (lab[sl] == i).sum()
    if area < 60: continue
    cy, cx = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
    c = min(cols - 1, int(cx / (w / cols))), min(rows - 1, int(cy / (h / rows)))
    b = boxes.get(c)
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    boxes[c] = (y0, y1, x0, x1) if b is None else (min(b[0], y0), max(b[1], y1), min(b[2], x0), max(b[3], x1))
os.makedirs(outdir, exist_ok=True)
for (cx, cy), (y0, y1, x0, x1) in sorted(boxes.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    idx = cy * cols + cx
    if idx >= len(names) or not names[idx]: continue
    pad = 10
    crop = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)))
    crop.save(f'{outdir}/{names[idx]}.png'); print(names[idx], crop.size)
