# Green-screen move clips -> see-through clips for the game (VP9 alpha WebM 720x1280, 24 fps; WebP 360x640 for Safari).
#   python3 key_moves.py            (from games/wicker-husband)
# SEGMENTS: [from, to, speed] in source seconds; the wind-up is played faster so the hit comes 1.1 to 1.6 s in, and a
# joint between segments is cross-faded over 3 frames. HIT is the source second the move lands (printed as windMs).
import subprocess, os, sys, shutil, numpy as np, cv2
from PIL import Image
SEG = {
    'M1': ([[0, 2.2, 2.0], [2.2, 3.6, 1], [3.6, 4.7, 1.3]], 2.50),
    'M2': ([[0.25, 1.4, 1.25], [1.4, 2.4, 1], [2.4, 4.0, 1.35]], 1.74),  # M2 and M3 are made with him smaller in the
    'M3': ([[0, 1.5, 1.25], [1.5, 1.8, 1], [1.8, 2.2, .85], [2.2, 4.7, 1.4]], 1.76),  # picture: clipZoom 1.29 in game.js
    'M4': ([[0.15, 1.0, 1.5], [1.0, 1.9, 1.3], [2.4, 3.6, 1], [3.6, 4.6, 1.2]], 2.70),
    'M5': ([[0, 1.5, 1.6], [1.5, 3.2, 1], [3.2, 4.5, 1.25]], 1.72),
    # reactions (no hit): win, bigwin, bonus, letdown (the pour is cut out: it looked wrong), tease (loops: see below)
    'win': ([[4.55, 3.95, -1.2], [2.2, 2.7, .7], [3.95, 4.7, 1]], 9),  # the big win's flex alone, up and down again
    'bigwin': ([[0.05, 4.4, 1.1]], 9),
    'bonus': ([[0.1, 4.1, 1.1]], 9),
    'letdown': ([[0.05, 1.72, 1.15], [2.58, 4.7, 1.1]], 9),
}
OUT = 'assets/character'; os.makedirs(OUT, exist_ok=True)
FPS = 24
ramp = np.clip(np.minimum(np.arange(720), 719 - np.arange(720)) / 18.0, 0, 1); EDGE = (ramp * ramp * (3 - 2 * ramp)).astype(np.float32)

def key(f, clear_breath=False):
    f = cv2.resize(f, (720, 1260), interpolation=cv2.INTER_AREA)
    bg = np.median(np.concatenate([f[:60, :60].reshape(-1, 3), f[:60, -60:].reshape(-1, 3)]), 0).astype(np.float32)
    p = f.astype(np.float32); b, g, r = p[..., 0], p[..., 1], p[..., 2]
    k = (g - np.maximum(r, b)) / max(1.0, bg[1] - max(bg[0], bg[2]))
    a = np.clip(1 - (k - .06) / .80, 0, 1)
    # green in his mirrored lenses is dark: it stays solid (the screen, and his breath in front of it, are bright)
    a = np.where((g < 185) & (k < .6), np.where(cv2.dilate((k > .86).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0, a, 1.0), a).astype(np.float32)
    # keep him (and what he holds): solid pieces and the soft edge round them; loose breath and haze go
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .93).astype(np.uint8), connectivity=8)
    keep = np.zeros(a.shape, np.uint8)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] > max(160, big * .0012): keep[lab == i] = 1
    soft = cv2.GaussianBlur(cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))).astype(np.float32), (0, 0), 4)
    a *= np.clip(soft * 1.6 - .3, 0, 1)
    a = np.clip((a - .05) / .9, 0, 1)
    A = np.maximum(a, .02)[..., None]
    c = np.clip((p - (1 - a[..., None]) * bg) / A, 0, 255)
    # screen light on the edges: wicker, red and white all keep green under this line
    lim = .74 * c[..., 2] + .26 * c[..., 0] + 4; rim = cv2.dilate((a < .97).astype(np.uint8), np.ones((19, 19), np.uint8)) > 0
    rim |= c[..., 2] > 130  # a fast arm smeared over the screen turns yellow all through
    c[..., 1] = np.where(rim, np.minimum(c[..., 1], lim), c[..., 1])
    if clear_breath:  # M1: the painted wisp by his mouth thins out to nothing before the picture's edge; his cheek stays
        grey = ((c.max(2) - c.min(2) < 45) & (c.max(2) > 120)).astype(np.uint8); grey[int(1260 * .42):] = 0
        thin = np.clip((np.arange(720) / 720 - .90) / .075, 0, 1)[None]
        a = a * (1 - np.clip(cv2.GaussianBlur(grey.astype(np.float32), (0, 0), 3) * 1.3, 0, 1) * thin)
    out = np.zeros((1280, 720, 4), np.uint8)
    out[20:, :, :3] = c.astype(np.uint8); out[20:, :, 3] = (a * EDGE[None] * 255).astype(np.uint8)
    return out

def no_haze(im):
    """M5: the breath painted in front of his open mouth was left as a grey rim beside his face (final review, Dec 2026):
    grey that can be reached from the empty side in front of his head goes, down to the wicker."""
    y0, y1, x0 = 300, 640, 540
    part = im[y0:y1, x0:].copy(); c = part[..., :3].astype(int); a = part[..., 3]
    grey = ((c.max(2) - c.min(2) < 78) & (c.max(2) > 105)) | (a < 150)
    n, lab = cv2.connectedComponents(grey.astype(np.uint8), connectivity=4)
    out = lab == lab[5, -1] if grey[5, -1] else np.zeros_like(grey)
    far = np.zeros_like(out); far[:, 8:] = True
    # never deeper than the rim itself: where his lip is thin the search ran on into his open mouth and cut a hole in it
    # for a few frames (found Dec 23 2026)
    empty = (a < 60).astype(np.uint8); n, lab = cv2.connectedComponents(empty, connectivity=4); side = lab == lab[5, -1]
    out &= cv2.distanceTransform((~side).astype(np.uint8), cv2.DIST_L2, 5) < 16
    cut = cv2.dilate((out & far).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
    part[..., 3] = (a * (1 - np.clip(cv2.GaussianBlur(cut, (0, 0), 1.0) * 1.1, 0, 1))).astype(np.uint8)
    im = im.copy(); im[y0:y1, x0:] = part
    return im

def frames(path):
    cap = cv2.VideoCapture(path); fs = []
    while True:
        ok, f = cap.read()
        if not ok: return fs
        fs.append(f)

def write(name, seq, loop=0):
    tmp = f'/tmp/km_{name}'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    for i, im in enumerate(seq): cv2.imwrite(f'{tmp}/{i:04d}.png', im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '38',
                    '-deadline', 'good', '-cpu-used', '4', '-row-mt', '1', '-auto-alt-ref', '0', f'{OUT}/{name}.webm'], check=True)
    ims = [Image.open(f'{tmp}/{i:04d}.png').resize((360, 640), Image.LANCZOS) for i in range(0, len(seq), 2)]
    ims[0].save(f'{OUT}/{name}.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=80, method=3)
    return tmp

def mix(x, y, t):  # cross-fade of two see-through frames, premultiplied
    ax, ay = x[..., 3:].astype(np.float32) / 255 * (1 - t), y[..., 3:].astype(np.float32) / 255 * t
    al = ax + ay; c = (x[..., :3] * ax + y[..., :3] * ay) / np.maximum(al, 1e-3)
    return np.dstack([np.clip(c, 0, 255), np.clip(al * 255, 0, 255)]).astype(np.uint8)

only = sys.argv[1:] or list(SEG)
FROM = {'win': 'bigwin'}  # its own take (win-green.mp4) cut both arms off at the picture's edge
for m in [x for x in only if x in SEG]:
    fs = frames(f'source/character/{FROM.get(m, m)}-green.mp4'); segs, hit = SEG[m]; idx = []; hitms = None; joints = []
    for s, (x, y, v) in enumerate(segs):
        if s and abs(segs[s - 1][1] - x) > .05: joints.append(len(idx))
        t = x
        while (t < y - 1e-6) if v > 0 else (t > y + 1e-6):
            if hitms is None and t >= hit: hitms = round(len(idx) * 1000 / FPS)
            idx.append(min(len(fs) - 1, round(t * FPS))); t += v / FPS
    cache = {}; seq = []
    for i in idx:
        if i not in cache: cache[i] = key(fs[i], m == 'M1' and i > 56)
        if m == 'M5' and 34 < i < 74: cache[i] = no_haze(cache[i])
        seq.append(cache[i])
    for j in joints:
        for n, w in enumerate((.25, .5, .75)):
            seq[j - 1 + n] = mix(seq[j - 2], seq[min(len(seq) - 1, j + 2)], w)
    write(m, seq); print(m, len(seq), 'frames', round(len(seq) * 1000 / FPS), 'ms, windMs', hitms, flush=True)
# rest: he stands on, breathing: the settled end of an unused take, there and back
if not sys.argv[1:] or 'idle' in only:
    rest = [key(f) for f in frames('source/character/idle-green.mp4')[-30:-2]]
    write('idle', rest + rest[-2:0:-1]); print('idle', 2 * len(rest) - 2)
    cv2.imwrite(f'{OUT}/poster.png', rest[0])
# tease: he leans in and waits, there and back, so it can go on for as long as the reels do
if not sys.argv[1:] or 'tease' in only:
    lean = [key(f) for f in frames('source/character/tease-green.mp4')[40:100:1]]
    write('tease', lean + lean[-2:0:-1]); print('tease', 2 * len(lean) - 2)
