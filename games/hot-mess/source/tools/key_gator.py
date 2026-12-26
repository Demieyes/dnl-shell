"""The gator's clips (source/gator/*.mp4, flat blue) -> assets/character/<name>.webm (see-through, 900 x 1600, 24 fps) and
.webp (Safari, 360 x 640, 12 fps), plus poster.png, which is the idle clip's first frame. The still tail of each move is cut.
Run from the repo root: python3 games/hot-mess/source/tools/key_gator.py [names]   prints game.js clipLengths"""
import os, subprocess, sys, cv2, numpy as np
from PIL import Image
G = 'games/hot-mess/'; OUT = G + 'assets/character/'; W, H = 900, 1600
s = lambda t: t * t * (3 - 2 * t)
side = s(np.clip(np.minimum(np.arange(W), W - 1 - np.arange(W)) / 26, 0, 1)); top = s(np.clip(np.arange(H) / 150, 0, 1)); FADE = (side[None, :] * top[:, None]).astype(np.float32)
def key(f, fire=False):
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); b, g, r = cv2.split(f); m = np.maximum(r, g)
    a = 1 - np.clip((b - m - 45) / 85, 0, 1); a = cv2.GaussianBlur(cv2.erode((a * 255).astype(np.uint8), np.ones((3, 3), np.uint8)), (3, 3), 0).astype(np.float32) / 255
    near = cv2.dilate((a < .5).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; b = np.where(near, np.minimum(b, m * 1.02), b)  # no blue rim
    if fire:  # the fire's glow is orange mixed with the blue behind it: take the blue back out, what is left is see-through orange
        mix = (f[..., 0] - g > 22) & (g < 165) & (r > 45); share = np.clip(1 - f[..., 0] / 236, .02, 1)
        r = np.where(mix, np.minimum(255, r / share), r); g = np.where(mix, np.clip((g - 55 * (1 - share)) / share, 0, r * .75), g); b = np.where(mix, np.minimum(b, g * .4), b); a = np.where(mix, np.minimum(a, share), a)
    a *= FADE; a[a < .03] = 0
    return np.dstack([b, g, r, a * 255]).clip(0, 255).astype(np.uint8)
def clean_tooth(f):  # the nervous clip came with a pale blue smudge on one tooth: paint it the tooth's own cream
    x0, x1, y0, y1 = 400, 580, 890, 1010; q = f[y0:y1, x0:x1]; b, g, r = [q[..., i].astype(int) for i in range(3)]
    blue = ((b - r > 6) & (g > 120)).astype(np.uint8); blue = cv2.dilate(blue, np.ones((9, 9), np.uint8)); cream = (b > 175) & (r - b > 4) & (r - b < 45)
    line = (np.maximum(np.maximum(r, g), b) < 95) | (g - r > 18) & (b < 120); blue[line] = 0
    if blue.any() and cream.any():
        soft = cv2.GaussianBlur(blue.astype(np.float32), (5, 5), 0)[..., None]; q[:] = (q * (1 - soft) + np.median(q[cream], axis=0) * soft).astype(np.uint8)
    return f
names = sys.argv[1:] or ['idle', 'win', 'bigwin', 'bonus', 'tease', 'letdown']; lengths = {}
for n in names:
    cap = cv2.VideoCapture(f'{G}source/gator/{n}.mp4'); small = []; total = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        small.append(cv2.resize(f, (135, 240), interpolation=cv2.INTER_AREA).astype(np.float32)); total += 1
    end = total
    if n != 'idle':
        far = [np.abs(x - small[0]).max(axis=2) for x in small]; moving = [i for i, d in enumerate(far) if (d > 40).mean() > .004]; end = min(total, moving[-1] + 5)
    cap = cv2.VideoCapture(f'{G}source/gator/{n}.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '33', '-deadline', 'good', '-cpu-used', '4', '-auto-alt-ref', '0', f'{OUT}{n}.webm'], stdin=subprocess.PIPE); ims = []
    for i in range(end):
        f = cap.read()[1]; q = key(clean_tooth(f) if n == 'tease' else f, n == 'bigwin'); p.stdin.write(q.tobytes())
        if i % 2 == 0: ims.append(Image.fromarray(cv2.cvtColor(q, cv2.COLOR_BGRA2RGBA)).resize((360, 640), Image.LANCZOS))
        if n == 'idle' and i == 0: Image.fromarray(cv2.cvtColor(q, cv2.COLOR_BGRA2RGBA)).save(OUT + 'poster.png')
    p.stdin.close(); p.wait(); ims[0].save(f'{OUT}{n}.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=78, method=4)
    lengths[n] = round(end / 24 * 1000); print(n, total, '->', end, 'frames', os.path.getsize(f'{OUT}{n}.webm') // 1024, 'KB', flush=True)
print('clipLengths:', lengths)
