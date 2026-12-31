"""Full Service: the mechanic's clips, made in code from her painted poses (source/art 1b, 2, 10, 11, 12) and faces (13). Free.
    python3 games/full-service/source/tools/make_clips.py [clip ...] [--still out.png clip seconds]
Her body moves by a smooth warp, not as one flat picture: her chest fills, her shoulders lift, her weight goes from hip to hip, her head
turns on her neck, the ends of her scarf stir. Her eyes, brows and mouth are her own painted faces, laid where they fit (heads.py).
A change of pose is a dip and a spring with one pose on show at a time, never a fade between two, so there is no ghost of her."""
import json, math, os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, 'games/full-service/source/tools')
from make_assets import clean, A, G
W, H, FPS, FLOOR, CX = 900, 1600, 24, 1560, 430
TAU = 2 * math.pi
# per pose: file, scale, the middle of her boots, floor line, neck, half width of the head, chest, scarf ends, hip height (px in the painting)
POSES = {
    'rest':  dict(f='1b', s=.86, foot=510, floor=1500, neck=(470, 285), head=(470, 150), chest=(585, 375), scarf=(440, 40), hip=640),
    'spray': dict(f='2', s=.86, foot=500, floor=1500, neck=(349, 318), head=(370, 210), chest=(525, 416), scarf=(114, 121), hip=680),
    'laugh': dict(f='10', s=.86, foot=525, floor=1510, neck=(408, 278), head=(470, 130), chest=(584, 415), scarf=(427, 63), hip=650),
    'cheer': dict(f='11', s=.92, foot=506, floor=1495, neck=(427, 353), head=(400, 190), chest=(623, 510), scarf=(251, 255), hip=700),
    'hope':  dict(f='12', s=.86, foot=506, floor=1500, neck=(466, 274), head=(486, 118), chest=(564, 353), scarf=(486, 59), hip=640),
}
def premul(a): a = a.astype(np.float32); a[..., :3] *= a[..., 3:] / 255; return a
ART = {k: premul(clean(A + p['f'] + '.png')) for k, p in POSES.items()}
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# the painted faces, laid on the resting pose: only the face itself (brows to chin), so hair, ear and neck never change
heads = clean(A + '13.png'); Ms = json.load(open(G + 'source/heads.json'))
fm = np.zeros((1536, 1024), np.uint8); cv2.fillPoly(fm, [np.array([(452, 150), (485, 122), (540, 128), (575, 160), (582, 215), (570, 262), (535, 292), (500, 290), (466, 255), (448, 205)], np.int32)], 255)
fm = cv2.GaussianBlur(fm.astype(np.float32) / 255, (0, 0), 7)[..., None]
FACE = {0: ART['rest']}
for i in range(1, 6):
    r, c = divmod(i, 3); w = cv2.warpAffine(premul(heads[r * 512:(r + 1) * 512, c * 512:(c + 1) * 512]), np.float32(Ms[i]), (1024, 1536), flags=cv2.INTER_AREA)
    FACE[i] = ART['rest'] * (1 - fm) + w * fm
SHUT, LOOK, LAUGH, OOH, WINK = 1, 2, 3, 4, 5

def draw(pose, face=0, x=0, y=0, sx=1, sy=1, lean=0, breath=0, sway=0, turn=0, flap=0):
    """One frame. x, y: where she is; sx, sy: squash about her boots; lean, turn: degrees; breath 0..1; sway: px at her shoulders; flap: px."""
    p = POSES[pose]; src = FACE[face] if pose == 'rest' else ART[pose]; s = p['s']
    # screen to painting, undoing the squash and lean about her boots
    u, v = XX - CX - x, YY - FLOOR - y; a = math.radians(lean); u, v = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
    mx, my = u / (s * sx) + p['foot'], v / (s * sy) + p['floor']
    up = np.clip((p['floor'] - my) / (p['floor'] - p['neck'][1]), 0, 1.4)
    dx = sway * up ** 1.5; dy = np.zeros_like(mx)
    # her chest fills and her shoulders lift
    cx, cy = p['chest']; g = np.exp(-(((mx - cx) / 120) ** 2 + ((my - cy) / 95) ** 2))
    dx += breath * 7 * g * np.clip((mx - cx + 60) / 120, -.6, 1); dy += -breath * 7 * smooth(p['hip'], cy, my)
    # the hips answer the sway
    dx += -sway * .5 * np.exp(-((my - p['hip'] - 60) / 150) ** 2)
    # her head turns on her neck
    if turn:
        nx, ny = p['neck']; hx, hw = p['head']; w = smooth(ny + 25, ny - 60, my) * (1 - smooth(hw, hw + 24, np.abs(mx - hx))); t = math.radians(turn) * w
        dx += -(my - ny) * t; dy += (mx - nx) * t
    if flap:
        fx, fy = p['scarf']; w = np.exp(-(((mx - fx) / 80) ** 2 + ((my - fy) / 55) ** 2)); dy += flap * w * np.cos((mx - fx) / 60); dx += flap * .5 * w
    return cv2.remap(src, (mx - dx).astype(np.float32), (my - dy).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)

def life(t, L, k=1.0):
    """Always alive: breath every 3 to 4 s, a slow shift of weight, the scarf; every one a whole number of turns in L seconds, so clips loop."""
    n = max(1, round(L / 3.2)); m = max(1, round(L / 5)); f = max(1, round(L * .8))
    return dict(breath=k * (.5 - .5 * math.cos(TAU * n * t / L)), sway=k * 9 * math.sin(TAU * m * t / L), turn=k * 1.3 * math.sin(TAU * m * t / L + .8), flap=k * 4 * math.sin(TAU * f * t / L))
def spring(u, k=1.0): return k * math.exp(-6.5 * u) * math.cos(15 * u) if u > 0 else 0.0
def dip(t, a, b): return float(smooth(a, b, np.float32(t)))
def add(base, **o):
    for k, v in o.items(): base[k] = base.get(k, 1 if k in ('sx', 'sy') else 0) * v if k in ('sx', 'sy') else base.get(k, 0) + v
    return base
def pop(t, t0, k=1.0): q = spring(t - t0, k); return dict(sx=1 + .055 * q, sy=1 - .075 * q)
def hop(t, a, b, h): u = (t - a) / (b - a); return -h * 4 * u * (1 - u) if 0 < u < 1 else 0.0
def acts(t, keys):
    f = 0
    for a, b, i in keys:
        if a <= t < b: f = i
    return f

def swap(t, L, pose, t0, t1, dips=.12):
    """Rest, a dip, the pose from t0 to t1, and back with a dip: which pose is up, and its squash."""
    if t < t0: return 'rest', dict(sx=1 + .05 * dip(t, t0 - dips, t0), sy=1 - .075 * dip(t, t0 - dips, t0))
    if t < t1: d = dip(t, t1 - dips, t1); q = pop(t, t0, 1.25); return pose, dict(sx=q['sx'] * (1 + .04 * d), sy=q['sy'] * (1 - .06 * d))
    return 'rest', pop(t, t1, .8)

CLIPS = {}
def clip(name, L):
    def keep(fn): CLIPS[name] = (L, fn); return fn
    return keep
@clip('idle', 8.0)
def _(t, L):
    # looks at us, glances at the reels, a wink now and then; blinks come at odd times
    look = dip(t, 2.3, 2.6) * (1 - dip(t, 3.9, 4.2))
    return 'rest', acts(t, [(.9, 1.02, SHUT), (2.36, 2.46, SHUT), (2.46, 3.98, LOOK), (3.98, 4.08, SHUT), (5.5, 5.62, SHUT), (5.75, 5.85, SHUT), (6.7, 7.25, WINK)]), add(life(t, L), turn=3.2 * look, sway=5 * look)
@clip('idle2', 2.0)   # as a spin starts: a look at the reels and a small bounce
def _(t, L):
    k = dip(t, .05, .25) * (1 - dip(t, 1.6, 1.9)); return 'rest', acts(t, [(.04, .12, SHUT), (.12, 1.65, LOOK), (1.65, 1.76, SHUT)]), add(life(t, L, .7), turn=4 * k, sway=10 * k, lean=1.2 * k, **pop(t, .1, .35))
@clip('idle3', 2.4)   # left alone: hips to one side and a wink
def _(t, L):
    k = dip(t, .1, .5) * (1 - dip(t, 1.8, 2.3)); return 'rest', acts(t, [(.55, 1.5, WINK), (1.9, 2.0, SHUT)]), add(life(t, L, .7), sway=-16 * k, turn=-3.5 * k, **pop(t, .55, .3))
@clip('smallwin', 1.6)
def _(t, L):
    return 'rest', acts(t, [(.08, 1.3, LAUGH), (1.3, 1.4, SHUT)]), add(life(t, L, .6), y=hop(t, .12, .42, 34), turn=2.5 * math.sin(TAU * 2 * t) * (1 - dip(t, .9, 1.3)), **pop(t, .42, .7))
@clip('win', 3.2)
def _(t, L):
    p, q = swap(t, L, 'laugh', .14, 2.8); m = dip(t, .3, .6) * (1 - dip(t, 2.3, 2.7))
    return p, acts(t, [(0, .14, LAUGH), (2.8, 3.0, LAUGH), (3.0, 3.1, SHUT)]), add(life(t, L, .8), y=hop(t, .14, .45, 26) - 7 * m * abs(math.sin(TAU * 1.6 * t)), turn=2.2 * m * math.sin(TAU * 1.6 * t), lean=.9 * m * math.sin(TAU * .8 * t), **q)
@clip('spray', 2.4)   # Pressure Wash: she fires, and the washer kicks
def _(t, L):
    p, q = swap(t, L, 'spray', .12, 2.1); m = dip(t, .14, .22) * (1 - dip(t, 1.95, 2.1))
    return p, acts(t, [(0, .12, LAUGH), (2.1, 2.25, LAUGH)]), add(life(t, L, .6), x=m * (3.2 * math.sin(TAU * 11 * t) - 5), y=m * 2 * math.cos(TAU * 9 * t), lean=m * (-1.6 + .5 * math.sin(TAU * 1.5 * t)), flap=m * 13 * math.sin(TAU * 5 * t), **q)
@clip('bigwin', 4.8)
def _(t, L):
    p, q = swap(t, L, 'cheer', .16, 4.35); m = dip(t, .3, .5) * (1 - dip(t, 3.9, 4.25)); b = abs(math.sin(TAU * 1.0 * (t - .16)))
    return p, acts(t, [(0, .16, OOH), (4.35, 4.6, LAUGH)]), add(add(life(t, L, .7), y=-46 * m * b, lean=1.8 * m * math.sin(TAU * t), flap=12 * m * math.sin(TAU * 4 * t), **q), sx=1 - .02 * m * b, sy=1 + .03 * m * b)
@clip('bonus', 4.4)   # the bonus lands: amazed, then up in the air, then laughing
def _(t, L):
    if t < .55: return 'rest', OOH if t > .06 else 0, add(life(t, L, .6), y=hop(t, .06, .3, 40), **pop(t, .3, .6))
    if t < 2.75: p, q = swap(t, L, 'cheer', .67, 9); m = 1 - dip(t, 2.5, 2.7); b = abs(math.sin(TAU * 1.15 * (t - .67))); d = dip(t, 2.62, 2.75); q = add(q, sx=1 + .04 * d, sy=1 - .06 * d); return p, OOH, add(life(t, L, .7), y=-52 * m * b * dip(t, .67, .8), lean=2 * m * math.sin(TAU * 1.15 * t), flap=12 * math.sin(TAU * 4 * t), **q)
    p, q = swap(t, L, 'laugh', 2.75, 4.0); return p, acts(t, [(4.0, 4.2, LAUGH), (4.2, 4.3, SHUT)]), add(life(t, L, .7), turn=2 * math.sin(TAU * 1.6 * t), **q)
@clip('tease', 4.0)   # one ticket away: she grips the washer and trembles
def _(t, L):
    p, q = swap(t, L, 'hope', .14, 3.75); m = dip(t, .3, .9) * (1 - dip(t, 3.5, 3.7))
    return p, acts(t, [(0, .14, OOH), (3.75, 3.85, SHUT)]), add(life(t, L, .8), x=m * 1.8 * math.sin(TAU * 13 * t), lean=m * (1.3 + .5 * math.sin(TAU * .75 * t)), turn=1.8 * m * math.sin(TAU * .75 * t), **q)
@clip('letdown', 3.2)
def _(t, L):
    k = dip(t, .1, .5) * (1 - dip(t, 2.4, 2.9)); return 'rest', acts(t, [(.1, .5, OOH), (.5, 1.7, SHUT), (1.7, 2.5, LOOK), (2.5, 2.6, SHUT)]), add(life(t, L, .6), turn=5 * k, sway=-6 * k, sx=1 + .018 * k, sy=1 - .03 * k)

def frame(name, t): L, fn = CLIPS[name]; p, f, o = fn(t, L); return draw(p, f, **o)
def rgba(f):
    al = np.clip(f[..., 3:], 0, 255); return np.dstack([np.clip(f[..., :3] / np.maximum(al / 255, 1e-3), 0, 255) * (al > 0), al]).round().astype(np.uint8)
if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--sheet':   # a contact sheet to look at: clip names, 12 frames each
        rows = []
        for n in args[2:]:
            L = CLIPS[n][0]; rows.append(np.hstack([cv2.resize((lambda f: f[..., :3] + np.array((80, 74, 60)) * (1 - f[..., 3:] / 255))(frame(n, L * (i + .3) / 12)).clip(0, 255), (180, 320), interpolation=cv2.INTER_AREA) for i in range(12)]))
        cv2.imwrite(args[1], cv2.cvtColor(np.vstack(rows).astype(np.uint8), cv2.COLOR_RGB2BGR)); sys.exit()
    os.makedirs(G + 'assets/character', exist_ok=True)
    for n in args or CLIPS:
        L = CLIPS[n][0]; out = G + 'assets/character/' + n
        enc = lambda size, *o: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *([] if not size else ['-vf', f'scale={size}:flags=lanczos']), *o], stdin=subprocess.PIPE)
        a = enc('', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '30', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', out + '.webm')
        b = enc('450:800', '-r', '12', '-c:v', 'libwebp_anim', '-lossless', '0', '-q:v', '58', '-loop', '0', out + '.webp')
        for i in range(round(FPS * L)):
            d = rgba(frame(n, i / FPS)).tobytes(); a.stdin.write(d); b.stdin.write(d)
        for p in (a, b): p.stdin.close(); p.wait()
        print(n, L, 's', os.path.getsize(out + '.webm') // 1024, 'KB', os.path.getsize(out + '.webp') // 1024, 'KB', flush=True)
    cv2.imwrite(G + 'assets/character/poster.png', cv2.cvtColor(rgba(frame('idle', 0)), cv2.COLOR_RGBA2BGRA))
