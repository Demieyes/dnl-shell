"""The gator's clips (source/gator/*.mp4, flat blue) -> assets/character/<name>.webm (see-through, 900 x 1600, 24 fps) and
.webp (Safari, 360 x 640, 12 fps), plus poster.png, which is the idle clip's first frame. The still tail of each move is cut.
Run from the repo root: python3 games/hot-mess/source/tools/key_gator.py [names]   prints game.js clipLengths"""
import os, subprocess, sys, cv2, numpy as np
from PIL import Image
G = 'games/hot-mess/'; OUT = G + 'assets/character/'; W, H = 900, 1600
s = lambda t: t * t * (3 - 2 * t)
side = s(np.clip(np.minimum(np.arange(W), W - 1 - np.arange(W)) / 26, 0, 1)); top = s(np.clip(np.arange(H) / 150, 0, 1)); FADE = (side[None, :] * top[:, None]).astype(np.float32)
# steam and fire that run out of the picture melt away well before its edge instead of being cut by it (rows above his hands only)
def melt(n, i):
    if n not in ('max', 'idle2') or (n == 'idle2' and i < 56): return 1
    x = np.minimum(np.arange(W), W - 1 - np.arange(W)); wide = s(np.clip((x - 6) / 200, 0, 1)); low = .43 if n == 'max' else .56
    y = np.arange(H) / H; band = s(np.clip((low - y) / .05, 0, 1))[:, None]; crown = s(np.clip(np.arange(H) / 330, 0, 1))[:, None] if n == 'max' else 1
    return ((wide[None, :] * band + 1 - band) * crown).astype(np.float32)
def puff(q):  # (max) the steam from his ears thins out as it leaves him, in a round, so no cloud ever shows a straight side
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); far = 1 - s(np.clip((np.hypot(x - W / 2, (y - 660) * 1.15) - 215) / 205, 0, 1))
    c = q[..., :3].astype(np.float32); hi = c.max(2); grey = np.clip((.42 - (hi - c.min(2)) / np.maximum(hi, 1)) / .12, 0, 1) * (np.arange(H) < .47 * H)[:, None]
    grey = cv2.GaussianBlur(cv2.morphologyEx(grey, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), (7, 7), 0); q[..., 3] = (q[..., 3] * (1 - grey * (1 - far))).astype(np.uint8); return q
def crumbs(q):  # (bigwin, max) grey dots and broken rings of steam left hanging in the air, joined to nothing: off (1 Jan 2027)
    n, lab, st, _ = cv2.connectedComponentsWithStats((q[..., 3] > 14).astype(np.uint8)); big = 1 + int(np.argmax(st[1:, 4])) if n > 1 else 0
    c = q[..., :3].astype(np.float32); hi = c.max(2); pale = (hi - c.min(2)) / np.maximum(hi, 1) < .4
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if i == big or area > 9000: continue
        z = (slice(y, y + h), slice(x, x + w)); m = lab[z] == i
        if pale[z][m].mean() > .55: q[z][m] = 0
    return q
def key(f, fire=False, edge=1):
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); b, g, r = cv2.split(f); m = np.maximum(r, g)
    a = 1 - np.clip((b - m - 45) / 85, 0, 1); a = cv2.GaussianBlur(cv2.erode((a * 255).astype(np.uint8), np.ones((3, 3), np.uint8)), (3, 3), 0).astype(np.float32) / 255
    near = cv2.dilate((a < .5).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; b = np.where(near, np.minimum(b, m * 1.02), b)  # no blue rim
    if fire:  # the fire's glow is orange mixed with the blue behind it: take the blue back out, what is left is see-through orange
        mix = (f[..., 0] - g > 22) & (g < 165) & (r > 45); share = np.clip(1 - f[..., 0] / 236, .02, 1)
        r = np.where(mix, np.minimum(255, r / share), r); g = np.where(mix, np.clip((g - 55 * (1 - share)) / share, 0, r * .75), g); b = np.where(mix, np.minimum(b, g * .4), b); a = np.where(mix, np.minimum(a, share), a)
    a *= FADE * edge; a[a < .03] = 0
    return np.dstack([b, g, r, a * 255]).clip(0, 255).astype(np.uint8)
# the impatient clip lurched into a close-up half-way: its good parts only, joined where he stands the same (from, to, step; `to` not in)
PARTS = {'idle6': [(0, 40, 1), (16, 40, 1), (16, 40, 1), (16, -1, -1)],
    # he grew a third arm for "now that's a hot one": only his "hoo-wee", left on the grin (the shell swaps to rest under a squash)
    # 30 Dec 2026: the clip ended on the grin, 23% off his rest pose (check-crisp measure 9). Now he goes back the way he came:
    # from frame 42 to frame 19 is no more than one of his own steps while he taps (3.6% of his outline; his steps are 0.7% to
    # 4.3%), then his own first frames run backwards to the rest pose. Real frames only, nothing faded over anything.
    'saybig': [(0, 43, 1), (19, 9, -2), (9, -1, -1)]}
def frames_of(n):
    cap = cv2.VideoCapture(f'{G}source/gator/{n}.mp4'); out = []
    while True:
        ok, f = cap.read()
        if not ok: break
        out.append(f)
    return [out[i] for a, b, step in PARTS[n] for i in range(a, b, step)] if n in PARTS else out
def clean_tooth(f):  # the nervous clip came with a pale blue smudge on one tooth: paint it the tooth's own cream
    x0, x1, y0, y1 = 400, 580, 890, 1010; q = f[y0:y1, x0:x1]; b, g, r = [q[..., i].astype(int) for i in range(3)]
    blue = ((b - r > 6) & (g > 120)).astype(np.uint8); blue = cv2.dilate(blue, np.ones((9, 9), np.uint8)); cream = (b > 175) & (r - b > 4) & (r - b < 45)
    line = (np.maximum(np.maximum(r, g), b) < 95) | (g - r > 18) & (b < 120); blue[line] = 0
    if blue.any() and cream.any():
        soft = cv2.GaussianBlur(blue.astype(np.float32), (5, 5), 0)[..., None]; q[:] = (q * (1 - soft) + np.median(q[cream], axis=0) * soft).astype(np.uint8)
    return f
names = sys.argv[1:] or ['idle', 'win', 'bigwin', 'bonus', 'tease', 'letdown', 'smallwin', 'anticipate', 'boom', 'dance', 'max', 'idle2', 'idle3', 'idle4', 'idle5', 'idle6', 'idle7', 'sayhi', 'sayone', 'sayshucks', 'saybonus', 'saybig', 'saymore', 'saymax']; lengths = {}
for n in names:
    clip = frames_of(n); total = len(clip); small = [cv2.resize(f, (135, 240), interpolation=cv2.INTER_AREA).astype(np.float32) for f in clip]
    end = total
    if n != 'idle':
        far = [np.abs(x - small[0]).max(axis=2) for x in small]; moving = [i for i, d in enumerate(far) if (d > 40).mean() > .004]; end = min(total, moving[-1] + 5)
    end = min(end, {'smallwin': 46}.get(n, end))  # back at rest by then: the rest is only breathing
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '33', '-deadline', 'good', '-cpu-used', '4', '-auto-alt-ref', '0', f'{OUT}{n}.webm'], stdin=subprocess.PIPE); ims = []
    for i in range(end):
        f = clip[i]; q = key(clean_tooth(f) if n == 'tease' else f, n in ('bigwin', 'idle2', 'max'), melt(n, i)); q = puff(q) if n == 'max' and i < 42 else q; q = crumbs(q) if n in ('bigwin', 'max') else q
        if n == 'max' and i >= 36: hi = q[..., :3].max(2).astype(np.float32); q[(q[..., 3] < 110) & ((hi - q[..., :3].min(2)) / np.maximum(hi, 1) < .45) & (np.arange(H) < .42 * H)[:, None]] = 0   # the last rings of steam
        p.stdin.write(q.tobytes())
        if i % 2 == 0: ims.append(Image.fromarray(cv2.cvtColor(q, cv2.COLOR_BGRA2RGBA)).resize((360, 640), Image.LANCZOS))
        if n == 'idle' and i == 0: Image.fromarray(cv2.cvtColor(q, cv2.COLOR_BGRA2RGBA)).save(OUT + 'poster.png')
    p.stdin.close(); p.wait(); ims[0].save(f'{OUT}{n}.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=78, method=4)
    lengths[n] = round(end / 24 * 1000); print(n, total, '->', end, 'frames', os.path.getsize(f'{OUT}{n}.webm') // 1024, 'KB', flush=True)
print('clipLengths:', lengths)
