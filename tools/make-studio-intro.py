"""The DNL Studios intro (about 4.2 s, 1920x1080, silent, on black) and the still studio logo, from brand/.

  python3 tools/make-studio-intro.py <out dir>      writes studio-intro.mp4 and studio.png into <out dir>

Choreography: two gold light beams sweep up out of the dark; the crest rises from below onto a glowing floor and
settles; a shine runs across it; it lifts as DNL STUDIOS rises out from behind it, stacked underneath (so the logo
fits the middle of the frame, all a phone held upright shows); a hold with the glow breathing; fade to black. Drawn here frame by frame (no outside art beyond the DNL logo files).
"""
import os, subprocess, sys, tempfile
import numpy as np, cv2

root = os.path.join(os.path.dirname(__file__), '..', 'brand')
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
W, H, FPS, SECS = 1920, 1080, 30, 4.2
N = int(FPS * SECS)

def load(name, height):
    im = cv2.imread(os.path.join(root, name), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    s = height / im.shape[0]
    return cv2.resize(im, (int(im.shape[1] * s), int(height)), interpolation=cv2.INTER_AREA)
crest = load('dnl-emblem.png', 470)
wide = load('dnl-logo-wide.png', 470)
words = wide[:, crest.shape[1] + 40:]          # DNL / STUDIOS, the part right of the crest
words = words[:, : np.nonzero(words[..., 3].max(0) > 0.02)[0].max() + 2]
studios_row = int(np.nonzero(words[..., 3].max(1) > 0.02)[0].max() * 0.76)   # where STUDIOS starts (below DNL)
# the words under the crest: about as wide as the crest's wings span, so the stack fits a phone's middle third
ws = 560 / words.shape[1]
words_small = cv2.resize(words, (int(words.shape[1] * ws), int(words.shape[0] * ws)), interpolation=cv2.INTER_AREA)
studios_row_s = int(studios_row * ws)

ease_out = lambda t: 1 - (1 - t) ** 3
ease_back = lambda t: 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2
ease_io = lambda t: 3 * t * t - 2 * t * t * t
clamp = lambda v: max(0.0, min(1.0, v))
span = lambda t, a, b: clamp((t - a) / (b - a))

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
GOLD = np.array([0.25, 0.68, 1.0], np.float32)       # BGR
def beam(angle, x0, width, strength):
    # a soft cone of light from (x0, H) upward at `angle` radians from vertical
    dx, dy = xx - x0, H - yy
    a = np.arctan2(dx, dy + 1e-3) - angle
    cone = np.exp(-(a / width) ** 2) * np.clip(dy / H, 0, 1) ** 0.6
    return cone[..., None] * GOLD * strength

def paste(frame, im, cx, cy, alpha=1.0, scale=1.0, clip_left=None):
    if scale != 1.0:
        im = cv2.resize(im, (max(1, int(im.shape[1] * scale)), max(1, int(im.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = im.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    a = im[..., 3:4] * alpha
    if clip_left is not None:      # hide everything left of this x (the words come out from behind the crest)
        cols = np.arange(x0, x0 + w)[None, :, None]
        a = a * (cols >= clip_left)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    sub = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
    frame[Y0:Y1, X0:X1] = frame[Y0:Y1, X0:X1] * (1 - a[sub]) + im[sub][..., :3] * a[sub]

def shine(im, p):
    # a bright diagonal band across the picture's own shape, p from 0 to 1
    h, w = im.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    band = np.exp(-(((x + y * 0.55) / (w + h * 0.55)) - (p * 1.4 - 0.2)) ** 2 / 0.004)
    lit = im.copy()
    lit[..., :3] = np.clip(im[..., :3] + band[..., None] * 0.65, 0, 1)
    return lit

tmp = tempfile.mkdtemp()
dust = np.random.default_rng(7).random((70, 4))
for f in range(N):
    t = f / FPS
    fr = np.zeros((H, W, 3), np.float32)
    fr[:] = np.array([0.03, 0.02, 0.02], np.float32)
    # beams sweep in, then settle
    sweep = ease_io(span(t, 0.0, 1.6))
    bs = 0.55 * span(t, 0.0, 0.5) * (1 - 0.35 * span(t, 3.3, 4.2))
    fr += beam(-0.75 + 0.45 * sweep, W * 0.18, 0.13, bs) + beam(0.75 - 0.45 * sweep, W * 0.82, 0.13, bs)
    # the floor glow under the crest
    rise = ease_back(span(t, 0.25, 1.35))
    glow = span(t, 0.3, 1.2) * (0.85 + 0.15 * np.sin(t * 5))
    floor = np.exp(-(((xx - W / 2) / 620) ** 2 + ((yy - 830) / 60) ** 2)) * glow * 0.55
    halo = np.exp(-(((xx - W / 2) ** 2 + (yy - 500) ** 2) / (2 * 330 ** 2))) * glow * 0.35
    fr += (floor + halo)[..., None] * GOLD
    # dust motes drifting up through the light
    for (u, v, s, ph) in dust:
        x = int(u * W); y = int((v * H - t * 60 * (0.5 + s)) % H)
        cv2.circle(fr, (x, y), 1 + int(s * 2), tuple(float(c) * 0.5 * span(t, 0.2, 0.9) for c in GOLD), -1, cv2.LINE_AA)
    # the crest rises and settles, then lifts as DNL STUDIOS rises out from behind it, stacked underneath, so the
    # whole logo sits in the middle of the frame (a phone held upright shows only the middle of this wide film)
    lift = ease_io(span(t, 1.75, 2.55))
    cx = W / 2
    cy = 520 + 320 * (1 - rise) - 150 * lift
    c = shine(crest, span(t, 1.25, 1.85)) if 1.25 < t < 1.85 else crest
    if t > 1.75:   # the words first, so the crest is in front of them as they rise from behind it
        crest_bottom = cy + crest.shape[0] * 0.78 / 2
        wy_final = 370 + crest.shape[0] * 0.78 / 2 + 20 + words_small.shape[0] / 2
        wy = crest_bottom - 40 + (wy_final - (crest_bottom - 40)) * ease_out(span(t, 1.85, 2.7)) if t < 2.7 else wy_final
        top = words_small.copy(); top[studios_row_s:, :, 3] = 0
        bottom = words_small.copy(); bottom[:studios_row_s, :, 3] = 0
        paste(fr, top, W / 2, wy)
        paste(fr, bottom, W / 2, wy + 12 * (1 - span(t, 2.4, 3.0)), alpha=span(t, 2.4, 3.0))
    paste(fr, c, cx, cy, alpha=span(t, 0.25, 0.7), scale=(0.86 + 0.14 * rise) * (1 - 0.22 * lift))
    fr *= 1 - span(t, 3.75, 4.2)
    cv2.imwrite(f'{tmp}/{f:04d}.png', np.clip(fr * 255, 0, 255).astype(np.uint8))

subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%04d.png', '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p', '-preset', 'slow', '-crf', '20', '-movflags', '+faststart', os.path.join(out, 'studio-intro.mp4')], check=True)
# the still logo (600x300): the stacked logo (crest over DNL STUDIOS) in the middle 240 px, the part the loading
# screen shows (it crops this sheet to a 240x300 box)
tall = load('dnl-logo.png', 288)
if tall.shape[1] > 236:
    tall = cv2.resize(tall, (236, int(tall.shape[0] * 236 / tall.shape[1])), interpolation=cv2.INTER_AREA)
canvas = np.zeros((300, 600, 4), np.float32)
y0, x0 = (300 - tall.shape[0]) // 2, (600 - tall.shape[1]) // 2
canvas[y0:y0 + tall.shape[0], x0:x0 + tall.shape[1]] = tall
cv2.imwrite(os.path.join(out, 'studio.png'), (canvas * 255).astype(np.uint8))
print('wrote', os.path.join(out, 'studio-intro.mp4'), 'and studio.png')
