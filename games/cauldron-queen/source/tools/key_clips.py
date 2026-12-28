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
    # hair and straw thrown about let the screen shine through and go yellow: near an edge, yellow turns back to orange
    near = cv2.dilate((a < .97).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33))) > 0
    yellow = near & (c[..., 2] > 120) & (c[..., 0] < .55 * c[..., 2]) & (c[..., 1] > .60 * c[..., 2])
    soft = cv2.GaussianBlur(yellow.astype(np.float32), (0, 0), 1.2)
    c[..., 1] = c[..., 1] * (1 - soft) + np.minimum(c[..., 1], .56 * c[..., 2] + .2 * c[..., 0]) * soft
    return np.dstack([c, a * 255]).astype(np.uint8)


def write(name, seq):
    tmp = f'/tmp/cq_{name}'
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    for i, im in enumerate(seq):
        cv2.imwrite(f'{tmp}/{i:04d}.png', im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '38',
                    '-deadline', 'good', '-cpu-used', '4', '-row-mt', '1', '-auto-alt-ref', '0', f'{OUT}/{name}.webm'], check=True)
    ims = [Image.open(f'{tmp}/{i:04d}.png').resize((384, 672), Image.LANCZOS) for i in range(0, len(seq), 2)]
    ims[0].save(f'{OUT}/{name}.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=80, method=3)


# [from, to, speed] in source seconds; HIT: the source second the spell lands (printed as windMs for game.js)
SEG = {
    'M1': ([[.25, .9, 1.5], [.9, 2.9, 1], [2.9, 3.8, 1.9], [3.8, 4.75, 1.3]], 1.45),
    'M2': ([[.1, .7, 1.3], [.7, 2.5, 1], [2.5, 4.6, 1.6]], 1.72),
    'M3': ([[.1, .6, 1.2], [.6, 3.6, 1], [3.6, 4.7, 1.5]], 1.50),
    'M4': ([[.05, .8, 1.4], [.8, 3.0, 1], [3.0, 4.8, 1.5]], 1.60),
    'M5': ([[.3, .8, 1.3], [.8, 3.0, 1], [3.0, 4.8, 1.4]], 1.40),
    'win': ([[.05, 2.15, 1.15], [3.2, 3.75, 1]], 9),
    'bigwin': ([[.1, 5.0, 1.05]], 9),
    'bonus': ([[.05, 4.75, 1.1]], 9),
    'letdown': ([[.05, 4.75, 1.15]], 9),
}
# frames of the finished clip left out: the film smeared her whole face away in them
DROP = {'bonus': (20, 21, 53, 54)}
soft = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
RAMP = soft(np.minimum(np.arange(768), 767 - np.arange(768)) / 52.0).astype(np.float32)[None] * soft(np.arange(1344) / 84.0).astype(np.float32)[:, None]  # what she throws melts away towards the picture's sides and top


def mix(x, y, t):  # cross-fade of two see-through frames
    ax, ay = x[..., 3:].astype(np.float32) / 255 * (1 - t), y[..., 3:].astype(np.float32) / 255 * t
    al = ax + ay
    c = (x[..., :3] * ax + y[..., :3] * ay) / np.maximum(al, 1e-3)
    return np.dstack([np.clip(c, 0, 255), np.clip(al * 255, 0, 255)]).astype(np.uint8)


def side(im):
    im[..., 3] = (im[..., 3] * RAMP).astype(np.uint8)
    return im


for name in sys.argv[1:] or ['idle', 'tease', *SEG]:
    cap = cv2.VideoCapture(f'source/character/{name}-green.mp4')
    fs = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fs.append(f)
    hit = None
    if name == 'idle':
        seq = [key(f) for f in fs[:-1]]
        cv2.imwrite(f'{OUT}/poster.png', seq[0])
    elif name == 'tease':  # she leans in and waits, there and back, for as long as the reels do
        # 28 Dec 2026: filmed anew, she acts it out (gasp, nail biting on the hop, shaking the potion, a peek); it goes round for as
        # long as the reels wait, the peek melting back into the gasp. Filmed at 1080x1920, her place as in the other clips
        fs = [cv2.resize(f[1920 - 1890:], (768, 1344), interpolation=cv2.INTER_AREA) if f.shape[0] == 1920 else f for f in fs]
        seq = [side(key(f)) for f in fs[8:101]]
        head = [side(key(f)) for f in fs[5:8]]
        seq += [mix(seq[-1], h, w) for h, w in zip(head, (.3, .6, .85))]
    else:
        segs, at = SEG[name]
        idx, joints = [], []
        for n, (x, y, v) in enumerate(segs):
            if n and abs(segs[n - 1][1] - x) > .05:
                joints.append(len(idx))
            t = x
            while t < y - 1e-6:
                if hit is None and t >= at:
                    hit = round(len(idx) * 1000 / FPS)
                idx.append(min(len(fs) - 1, round(t * FPS)))
                t += v / FPS
        idx = [k for n, k in enumerate(idx) if n not in DROP.get(name, ())]
        done = {}
        for k in idx:
            if k not in done:
                done[k] = side(key(fs[k]))
        seq = [done[k] for k in idx]
        for j in joints:
            for n, w in enumerate((.25, .5, .75)):
                seq[j - 1 + n] = mix(seq[j - 2], seq[min(len(seq) - 1, j + 2)], w)
    write(name, seq)
    print(name, len(seq), 'frames', round(len(seq) * 1000 / FPS), 'ms', '' if hit is None else f'windMs {hit}', flush=True)
