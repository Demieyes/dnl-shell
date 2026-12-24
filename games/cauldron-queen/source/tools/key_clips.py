"""Her green-screen clips -> see-through clips for the game (VP9 alpha WebM 768x1344, 24 fps; WebP 384x672 for Safari).
    python3 source/tools/key_clips.py [idle ...]          (from games/cauldron-queen)
Every clip starts and ends on source/character/first-frame.png, so one runs into the next."""
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

OUT = 'assets/character'
FPS = 24


def key(f):
    p = f.astype(np.float32)
    bg = np.median(np.concatenate([f[:60, :60].reshape(-1, 3), f[:60, -60:].reshape(-1, 3)]), 0).astype(np.float32)
    b, g, r = p[..., 0], p[..., 1], p[..., 2]
    k = (g - np.maximum(r, b)) / max(1.0, bg[1] - max(bg[0], bg[2]))
    a = np.clip(1 - (k - .06) / .80, 0, 1)
    a = np.clip((a - .05) / .9, 0, 1)
    # her, her flask and its bubbles stay; the encoder's specks in the empty screen go
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .35).astype(np.uint8), connectivity=8)
    keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 18]).astype(np.uint8)
    a *= cv2.dilate(keep, np.ones((7, 7), np.uint8))
    c = np.clip((p - (1 - a[..., None]) * bg) / np.maximum(a, .05)[..., None], 0, 255)
    # screen light on her edges: hair, skin and purple all keep green under this line
    rim = cv2.dilate((a < .97).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    lim = np.maximum(.57 * c[..., 2] + .43 * c[..., 0], .97 * c[..., 0] * (c[..., 0] > c[..., 2])) + 3
    c[..., 1] = np.where(rim, np.minimum(c[..., 1], lim), c[..., 1])
    return np.dstack([c, a * 255]).astype(np.uint8)


def write(name, seq):
    tmp = f'/tmp/cq_{name}'
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    for i, im in enumerate(seq):
        cv2.imwrite(f'{tmp}/{i:04d}.png', im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '37',
                    '-deadline', 'good', '-cpu-used', '4', '-row-mt', '1', '-auto-alt-ref', '0', f'{OUT}/{name}.webm'], check=True)
    ims = [Image.open(f'{tmp}/{i:04d}.png').resize((384, 672), Image.LANCZOS) for i in range(0, len(seq), 2)]
    ims[0].save(f'{OUT}/{name}.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=80, method=3)


for name in sys.argv[1:] or ['idle']:
    cap = cv2.VideoCapture(f'source/character/{name}-green.mp4')
    fs = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fs.append(f)
    first, last = fs[0].astype(int), fs[-1].astype(int)
    print(name, len(fs), 'frames, seam', round(np.abs(first - last).mean(), 2), 'next', round(np.abs(first - fs[1]).mean(), 2))
    seq = [key(f) for f in (fs[:-1] if name in ('idle', 'tease') else fs)]
    write(name, seq)
    print(name, round(len(seq) * 1000 / FPS), 'ms')
    if name == 'idle':
        cv2.imwrite(f'{OUT}/poster.png', seq[0])
