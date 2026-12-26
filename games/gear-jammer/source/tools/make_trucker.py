"""The trucker hanging out of his side window, from source/clips/*.mp4 (480 x 480: the truck picture's 690..1170 across, 0..480
down, on magenta, first and last frame source/clips/window.png). The truck itself is masked off, so he is always behind its pipe.
    python3 source/tools/make_trucker.py          (from the game folder, after make_assets.py)"""
import os, subprocess, sys, tempfile, cv2, numpy as np
from PIL import Image
SRC, OUT, N = 'source/clips/', 'assets/character/', 480
# clip: source, seconds used, how much faster it plays. All of them start and end in the same pose.
CLIPS = {'idle': ('idle', 0, 4.6, 1), 'honk': ('honk', 0, 4.4, 1.35), 'smallwin': ('win', 0, 1.2, 1), 'win': ('win', 1.2, 4.2, 1.25),
         'bigwin': ('bigwin', 0, 3.8, 1), 'bonus': ('bonus', .5, 4.1, 1.15), 'tease': ('tease', 0, 4.0, 1), 'letdown': ('letdown', .8, 4.5, 1.12, (100, 101))}
ref = cv2.resize(cv2.imread(SRC + 'window.png'), (N, N), interpolation=cv2.INTER_AREA)
def read(name):
    cap = cv2.VideoCapture(f'{SRC}{name}.mp4'); out = []
    while True:
        ok, f = cap.read()
        if not ok: return out
        out.append(f if f.shape[0] == N else cv2.resize(f, (N, N)))
def sky(f):
    """0 where the magenta shows, 1 on the drawing, soft between; and the frame without the pink on its edges"""
    b, g, r = [c.astype(np.float32) for c in cv2.split(f)]
    d = np.sqrt((255 - r) ** 2 + g ** 2 + (255 - b) ** 2); m = np.clip(1 - (d - 60) / 90, 0, 1)
    a = cv2.GaussianBlur(cv2.erode(1 - m, np.ones((2, 2), np.uint8)), (3, 3), 0)
    near = cv2.dilate((m > .15).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; spill = np.where(near, np.clip(np.minimum(r, b) - g, 0, None), 0)
    return a, cv2.merge([np.clip(b - spill, 0, 255), g, np.clip(r - spill, 0, 255)])
raw = {n: read(n) for n in {c[0] for c in CLIPS.values()}}
def lean(f, rot, up):
    """him, turned about the sill and lifted a little; what comes in at the edges is the magenta"""
    f = f.copy(); f[pipe] = (255, 0, 255); m = cv2.getRotationMatrix2D((150, 440), rot, 1); m[0, 2] -= 5 * (1 - up); m[1, 2] += 9 + (1 - up) * 5; return cv2.warpAffine(f, m, (N, N), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 0, 255))
def hat(f):
    """The hat celebration, cut again (25 Dec 2026: "animation on truck is being cut off"): in the film his hat leaves the picture at every
    swing. Only the frames with all of it in view are used: off with the hat, five pumps over his head, back on."""
    up, down, out = (30, 42, 54), (31, 43, 55), []
    for k in range(5):
        a, b = up[k % 3], down[k % 3]
        for j, i in enumerate((a, a, 67, 19, b, b, b, 55, 19, 67, a)): t = j / 11; out.append(lean(f[i], .5 - .9 * np.cos(t * 2 * np.pi), .5 + .5 * np.cos(t * 2 * np.pi)))
    return f[:11] + out + f[82:107]
truck = np.array(Image.open('assets/decor/cab-solo-empty.webp').convert('RGBA'))[:N, 690:1170, 3]; keep = 1 - cv2.GaussianBlur(cv2.dilate(truck, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, (3, 3), 0); keep[:, :108] = 0; pipe = cv2.dilate(truck, np.ones((7, 7), np.uint8)) > 0; pipe[:, :100] = True; raw['bigwin'] = hat(raw['bigwin'])
e = np.minimum(np.arange(N), N - 1 - np.arange(N)); edge = np.clip(e / 14, 0, 1).astype(np.float32); edge = np.minimum(edge[None], edge[:, None])
def cell(f): a, q = sky(f); return np.dstack([q, a * keep * edge * 255]).clip(0, 255).astype(np.uint8)
os.makedirs(OUT, exist_ok=True)
for name, (src, t0, t1, fast, *skip) in CLIPS.items():
    fs = [f for i, f in enumerate(raw[src]) if round(t0 * 24) <= i < round(t1 * 24) and i not in sum(map(tuple, skip), ())]; bad = [i for i, f in enumerate(fs) for a in [sky(f)[0] > .5] if a[3:7, 150:].sum() > 8 or a[:, 468:474].sum() > 8]; print(name, 'CUT OFF in frames' if bad else 'all in view', bad); fs = [fs[min(len(fs) - 1, round(i * fast))] for i in range(int(len(fs) / fast))]; cells = [cell(f) for f in fs]
    with tempfile.TemporaryDirectory() as t:
        for i, c in enumerate(cells): cv2.imwrite(f'{t}/{i:04d}.png', c)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{t}/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '27', '-deadline', 'good', '-cpu-used', '3', '-auto-alt-ref', '0', f'{OUT}{name}.webm'], check=True)
    ims = [Image.fromarray(cv2.cvtColor(c, cv2.COLOR_BGRA2RGBA)).resize((360, 360), Image.LANCZOS) for c in cells[::2]]
    ims[0].save(f'{OUT}{name}.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=78, method=4)
    print(name, len(cells), 'frames', round(len(cells) / 24 * 1000), 'ms', os.path.getsize(f'{OUT}{name}.webm') // 1024, 'KB,', os.path.getsize(f'{OUT}{name}.webp') // 1024, 'KB')
