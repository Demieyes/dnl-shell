"""The trucker in his window, cut from source/clips/*.mp4 (480 x 480: the cab's 480..960 across, -10..470 down, on magenta).
Only what moves is kept: the truck round him stays the still picture, with a hole where he moves in any clip (decor/cab-empty*.webp).
    python3 source/tools/make_trucker.py          (from the game folder)"""
import os, subprocess, sys, tempfile, cv2, numpy as np
from PIL import Image
SRC, OUT, N = 'source/clips/', 'assets/character/', 480
# clip: source, seconds used, how much faster it plays. All of them start and end in the same pose.
CLIPS = {'idle': ('idle', 0, 4.6, 1), 'honk': ('honk', 0, 4.3, 1.5), 'smallwin': ('win', 0, 1.05, 1), 'win': ('win', 1.05, 4.0, 1.25),
         'bigwin': ('bigwin', 0, 3.7, 1), 'bonus': ('bonus', 0, 4.2, 1.2), 'tease': ('tease', 0, 4.3, 1), 'letdown': ('letdown', 0, 4.3, 1.25)}
ref = cv2.resize(cv2.imread(SRC + 'first.png'), (N, N), interpolation=cv2.INTER_AREA)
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
moves = np.zeros((N, N), np.uint8); soft = cv2.GaussianBlur(ref, (5, 5), 0).astype(np.int16)
for fs in raw.values():
    for f in fs[::2]:
        d = np.abs(cv2.GaussianBlur(f, (5, 5), 0).astype(np.int16) - soft).max(2); moves |= cv2.morphologyEx((d > 42).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
moves[:64, :230] = 0  # (the roof lamps glow in one clip: the picture has its own lamps)
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(moves, np.ones((9, 9), np.uint8))); moves = np.isin(lab, [k for k in range(1, n) if st[k, 4] > 1500]).astype(np.uint8)
moves = cv2.morphologyEx(cv2.copyMakeBorder(moves, 40, 40, 40, 40, cv2.BORDER_REPLICATE), cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))[40:-40, 40:-40]
moves = cv2.dilate(moves, np.ones((7, 7), np.uint8)); keep = cv2.GaussianBlur(moves.astype(np.float32), (0, 0), 3); keep = np.clip((keep - .25) * 2, 0, 1)
hole = (keep > .995).astype(np.uint8); hole = cv2.GaussianBlur(cv2.erode(hole, np.ones((3, 3), np.uint8)).astype(np.float32), (3, 3), 0)
e = np.minimum(np.arange(N), N - 1 - np.arange(N)); edge = np.clip(e / 14, 0, 1).astype(np.float32); edge = np.minimum(edge[None], 1) * edge[:, None]
hole *= cv2.erode((edge >= 1).astype(np.uint8), np.ones((3, 3), np.uint8))
print('he moves over', round(moves.mean() * 100), '% of the picture')
drawn, _ = sky(ref)
for a_, b_ in (('cab.webp', 'cab-empty.webp'), ('cab-solo.webp', 'cab-solo-empty.webp')):
    c = np.array(Image.open('assets/decor/' + a_).convert('RGBA')); cut = np.zeros((867, 900 + 60), np.float32); cut[0:470, 480:960] = hole[10:480] * (drawn[10:480] > .02 if 'solo' not in b_ else 1)
    c[..., 3] = (c[..., 3] * (1 - cut[:, :900])).astype(np.uint8); Image.fromarray(c, 'RGBA').save('assets/decor/' + b_, quality=88, method=6)
def cell(f): a, q = sky(f); return np.dstack([q, a * keep * edge * 255]).clip(0, 255).astype(np.uint8)
os.makedirs(OUT, exist_ok=True)
Image.fromarray(cv2.cvtColor(cell(ref), cv2.COLOR_BGRA2RGBA)).save('assets/decor/trucker.webp', quality=88, method=6)
for name, (src, t0, t1, fast) in CLIPS.items():
    fs = raw[src][round(t0 * 24):round(t1 * 24)]; fs = [fs[min(len(fs) - 1, round(i * fast))] for i in range(int(len(fs) / fast))]; cells = [cell(f) for f in fs]
    with tempfile.TemporaryDirectory() as t:
        for i, c in enumerate(cells): cv2.imwrite(f'{t}/{i:04d}.png', c)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{t}/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '27', '-deadline', 'good', '-cpu-used', '3', '-auto-alt-ref', '0', f'{OUT}{name}.webm'], check=True)
    ims = [Image.fromarray(cv2.cvtColor(c, cv2.COLOR_BGRA2RGBA)).resize((360, 360), Image.LANCZOS) for c in cells[::2]]
    ims[0].save(f'{OUT}{name}.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=78, method=4)
    print(name, len(cells), 'frames', round(len(cells) / 24 * 1000), 'ms', os.path.getsize(f'{OUT}{name}.webm') // 1024, 'KB,', os.path.getsize(f'{OUT}{name}.webp') // 1024, 'KB')
