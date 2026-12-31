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
# ---- his rest, and what he does while the reels turn (29 Dec 2026, free: his own films and soft warps of them) ----------
# Before this his rest was the still end of a take, there and back: in the game he stood frozen through every spin (Dylan:
# "0 animation while spinning"). Now the same frames breathe and shift their weight, and two short beats are cut from his
# films for the shell to play as a spin starts (game.character.spinBeats) and now and then at rest (extras idle2, idle3).
YY, XX = np.mgrid[0:1280, 0:720].astype(np.float32)

def oval(cx, cy, rx, ry, rot=0.0, feather=.5):
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    def w(X, Y):
        x, y = X - cx, Y - cy
        t = np.clip((np.sqrt(((x * c + y * s) / rx) ** 2 + ((-x * s + y * c) / ry) ** 2) - (1 - feather / 2)) / feather, 0, 1)
        return 1 - t * t * (3 - 2 * t)
    return w

def above(y0, y1):  # all of him above y0, fading out by y1
    def w(X, Y):
        t = np.clip((Y - y0) / (y1 - y0), 0, 1)
        return 1 - t * t * (3 - 2 * t)
    return w

def turn(mask, pivot, rot=0.0, sx=1.0, sy=1.0, dx=0.0, dy=0.0):
    """Turn (degrees), stretch and shift what lies under mask about pivot: returns where in the picture a place in the frame shows."""
    px, py = pivot; a = np.radians(rot); c, s = np.cos(a), np.sin(a)
    def inv(X, Y):
        x, y = X - px - dx, Y - py - dy
        Xi, Yi = px + (x * c + y * s) / sx, py + (-x * s + y * c) / sy
        w = mask(Xi, Yi) if mask else 1.0
        return X + w * (Xi - X), Y + w * (Yi - Y)
    return inv

def bend(im, moves=(), M=None):
    """The frame with the moves applied (and M, a 2x3 placing of the whole picture), edges kept clean (premultiplied)."""
    p = im.astype(np.float32); p[..., :3] *= p[..., 3:] / 255
    if M is not None: p = cv2.warpAffine(p, M, (720, 1280), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if moves:
        X, Y = XX, YY
        for m in reversed(moves): X, Y = m(X, Y)
        p = cv2.remap(p, np.asarray(X, np.float32), np.asarray(Y, np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    al = np.clip(p[..., 3:], 0, 255)
    return np.dstack([np.clip(p[..., :3] / np.maximum(al / 255, 1e-3), 0, 255), al]).astype(np.uint8)

def breathe(rest):
    """His rest frames, alive: the chest fills, the shoulders and the cup rise with it, the head tips, the weight goes from
    one foot to the other. Every move is nought at the first frame, so the loop still starts in the clips' common pose."""
    out = []
    for i, im in enumerate(rest):
        ph = 2 * np.pi * i / len(rest); b = (1 - np.cos(ph)) / 2; s = np.sin(ph)
        out.append(bend(im, [
            turn(oval(400, 640, 230, 170), (400, 720), sx=1 + .045 * b, sy=1 + .03 * b),
            turn(oval(245, 712, 160, 108, -22), (125, 800), rot=BREATH['cup'] * b),
            turn(oval(320, 385, 165, 150), (345, 505), rot=BREATH['head'] * s, dy=-6 * b),
            turn(above(700, 980), (400, 900), dy=-BREATH['rise'] * b),
            turn(None, (400, 1290), rot=BREATH['sway'] * s),
        ]))
    return out
BREATH = dict(cup=7.0, head=4.5, rise=22, sway=1.6)

def placing(src, dst):
    """Where a film's standing frame must go (size and place, no turn) to lie on the rest pose: matched on his own details."""
    sift = cv2.SIFT_create(4000)
    def feats(im):
        g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY); m = (im[..., 3] > 200).astype(np.uint8) * 255; m[980:] = 0
        return sift.detectAndCompute(g, m)
    (ka, da), (kb, db) = feats(src), feats(dst)
    good = [m for m, n in cv2.BFMatcher().knnMatch(da, db, k=2) if m.distance < .72 * n.distance]
    A = np.float32([ka[m.queryIdx].pt for m in good]); B = np.float32([kb[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffinePartial2D(A, B, method=cv2.RANSAC, ransacReprojThreshold=6)
    k = float(np.hypot(M[0, 0], M[1, 0]))
    cx, cy = A[inl.ravel() > 0].mean(0); tx, ty = B[inl.ravel() > 0].mean(0)
    print('   placing: scale %.3f, %d of %d matches' % (k, int(inl.sum()), len(good)))
    return np.float32([[k, 0, tx - k * cx], [0, k, ty - k * cy]])

# BEATS: film, first frame, last frame, speed there, frames held at the far end, speed back, how far he steps aside (px)
BEATS = {
    'idle2': ('idle', 2, 29, 1.5, 4, 1.5, 0),      # a swig from his cup
    'idle3': ('tease', 5, 29, 1.45, 7, 1.45, -118),  # leans in for a look at the reels, hand to his chin
}
rest0 = None
def rest_frames():
    global rest0
    if rest0 is None: rest0 = [key(f) for f in frames('source/character/idle-green.mp4')[-30:-2]]
    return rest0
if not sys.argv[1:] or 'idle' in only:
    rest = rest_frames()
    write('idle', breathe(rest + rest[-2:0:-1])); print('idle', 2 * len(rest) - 2)
    cv2.imwrite(f'{OUT}/poster.png', rest[0])
for name, (film, a, b, there, hold, back, aside) in BEATS.items():
    if sys.argv[1:] and name not in only: continue
    fs = frames(f'source/character/{film}-green.mp4')
    M = placing(key(fs[a]), rest_frames()[0])
    up = [round(a + i * there) for i in range(int((b - a) / there) + 1)]
    idx = up + [b + 1 + i for i in range(hold)] + [round(b - i * back) for i in range(int((b - a) / back) + 1)]
    far = max(1, len(up) - 1); seq = []
    for n, i in enumerate(idx):
        # (he steps aside as he leans, so his elbow stays off the first reel; eased with the lean itself)
        k = min(1, n / far, (len(idx) - 1 - n) / far); k = k * k * (3 - 2 * k)
        Mi = M.copy(); Mi[0, 2] += aside * k
        seq.append(bend(key(fs[i]), M=Mi))
    # the first and last frames meet the rest pose itself, so he never jumps into or out of a beat
    for n, w in enumerate((.0, .34, .67)):
        seq[n] = mix(rest_frames()[0], seq[n], w); seq[-1 - n] = mix(rest_frames()[0], seq[-1 - n], w)
    write(name, seq); print(name, len(seq), 'frames', round(len(seq) * 1000 / FPS), 'ms', flush=True)
# tease: he leans in and waits, there and back, so it can go on for as long as the reels do
if not sys.argv[1:] or 'tease' in only:
    lean = [key(f) for f in frames('source/character/tease-green.mp4')[40:100:1]]
    write('tease', lean + lean[-2:0:-1]); print('tease', 2 * len(lean) - 2)
