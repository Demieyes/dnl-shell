"""Full Service: the mechanic's clips, animated the way a cartoon is: every move goes through painted in-between drawings (source/art
20 to 24, four steps to a strip) to a full painted pose (1b, 2, 10, 11, 12) and back. Free.
    python3 games/full-service/source/tools/make_clips.py [clip ...]          python3 ... --sheet out.png clip [clip ...]
A drawing is held for a few frames, as a hand-drawn film does. Under it her body never stands still: a slow breath, a shift of weight, a
turn of the head, made by a smooth warp. (Dylan, 31 Dec 2026, on the first version: "very fast and look fake". It jumped from pose to
pose with a squash and shook her about at 11 times a second; there is no jump and no shake here.)
Writes assets/character, the clip lengths into game.js, and where the washer's tip is while she sprays (game.wash.nozzle)."""
import json, math, os, re, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, 'games/full-service/source/tools')
from make_assets import clean, pieces, A, G
from PIL import Image, ImageFilter
W, H, FPS, FLOOR, CX, S = 900, 1600, 24, 1560, 440, .86
TAU = 2 * math.pi
def premul(a): a = np.asarray(a).astype(np.float32); a = a.copy(); a[..., :3] *= a[..., 3:] / 255; return a
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def denim(a):
    """the middle of her shorts: what every drawing is lined up by, so her hips stay put while the rest of her moves"""
    f = a.astype(np.int32); m = (f[..., 3] > 200) & (f[..., 2] > f[..., 0] + 22) & (f[..., 2] > f[..., 1] + 14) & (f[..., 0] < 130); ys, xs = np.where(m); return float(np.median(xs))

# ---- the drawings: every one at the size of the standing pose (1b), in a sheet 1500 wide with her hips at 750 and the floor at 1700
SW, SH, HIPX, GROUND = 1500, 1760, 750, 1700
def sheet(a, k, ground, sharp=0):
    im = Image.fromarray(a)
    if k != 1: im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    if sharp: im = im.filter(ImageFilter.UnsharpMask(2.2, sharp, 2))
    b = np.asarray(im); cv = Image.new('RGBA', (SW, SH)); cv.paste(im, (round(HIPX - denim(b)), round(GROUND - ground * k))); return premul(cv)
D = {}
for name, file, k, ground in (('rest', '1b', 1, 1500), ('spray', '2', 1, 1500), ('laugh', '10', 1, 1505), ('cheer', '11', 1.05, 1490), ('hope', '12', 1, 1500)): D[name] = sheet(clean(A + file + '.png'), k, ground)
for strip, k in (('20', 1.585), ('21', 1.57), ('22', 1.575), ('23', 1.495), ('24', None)):
    got = [p for _, p in sorted(pieces(A + strip + '.png', join=5, least=20000), key=lambda p: p[0][0])]
    a = clean(A + strip + '.png'); ys = np.where((a[..., 3] > 60).sum(1) > 3)[0]; ground = int(ys.max()) - 6
    k = k or 1489 / (got[0].height)                               # (its first figure stands as tall as the standing pose)
    m = (a[..., 3] > 40).astype(np.uint8); n, lab, st, cen = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((5, 5), np.uint8)))
    for i, c in enumerate(sorted((c for c in range(1, n) if st[c][4] > 20000), key=lambda c: cen[c][0])):
        one = a.copy(); one[lab != c] = 0; D[f'{strip}-{i + 1}'] = sheet(one, k, ground, 70)

# the painted faces, laid on the standing pose: only brows to chin
off = (round(HIPX - denim(clean(A + '1b.png'))), GROUND - 1500)
heads = clean(A + '13.png'); Ms = json.load(open(G + 'source/heads.json'))
fm = np.zeros((SH, SW), np.uint8); cv2.fillPoly(fm, [np.array([(452, 150), (485, 122), (540, 128), (575, 160), (582, 215), (570, 262), (535, 292), (500, 290), (466, 255), (448, 205)], np.int32) + np.array(off)], 255)
fm = cv2.GaussianBlur(fm.astype(np.float32) / 255, (0, 0), 7)[..., None]
FACE = {0: D['rest']}
for i in range(1, 6):
    r, c = divmod(i, 3); M = np.float32(Ms[i]); M[:, 2] += off
    FACE[i] = D['rest'] * (1 - fm) + cv2.warpAffine(premul(heads[r * 512:(r + 1) * 512, c * 512:(c + 1) * 512]), M, (SW, SH), flags=cv2.INTER_AREA) * fm
SHUT, LOOK, LAUGH, OOH, WINK = 1, 2, 3, 4, 5
# where her neck, head, chest and scarf are in the poses that are held (sheet px)
def at(x, y, pose):
    file, k, ground = {'rest': ('1b', 1, 1500), 'spray': ('2', 1, 1500), 'laugh': ('10', 1, 1505), 'cheer': ('11', 1.05, 1490), 'hope': ('12', 1, 1500)}[pose]
    return x * k + HIPX - HIP[pose] * k, GROUND + (y - ground) * k
HIP = {p: denim(clean(A + f + '.png')) for p, f in (('rest', '1b'), ('spray', '2'), ('laugh', '10'), ('cheer', '11'), ('hope', '12'))}
BODY = {'rest': ((470, 285), (470, 150), (585, 375), (440, 40)), 'spray': ((349, 318), (370, 210), (525, 416), (114, 121)), 'laugh': ((408, 278), (470, 130), (584, 415), (427, 63)), 'cheer': ((427, 353), (400, 190), (623, 510), (251, 255)), 'hope': ((466, 274), (486, 118), (564, 353), (486, 59))}
BODY = {p: [at(*q, p) if i != 1 else (at(q[0], 0, p)[0], q[1]) for i, q in enumerate(b)] for p, b in BODY.items()}
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)

def bend(mx, my, pose, breath, sway, turn, flap):
    """how far each point of the drawing is moved by her breath, weight, head and scarf"""
    neck, head, chest, scarf = BODY.get(pose, BODY['rest'])
    up = np.clip((GROUND - my) / (GROUND - neck[1]), 0, 1.4); dx = sway * up ** 1.5 - sway * .55 * np.exp(-((my - 880) / 170) ** 2); dy = 0 * mx
    dy = dy - breath * 6 * smooth(900., chest[1], my)
    if pose in BODY:
        g = np.exp(-(((mx - chest[0]) / 120) ** 2 + ((my - chest[1]) / 95) ** 2)); dx = dx + breath * 6 * g * np.clip((mx - chest[0] + 60) / 120, -.6, 1)
        w = smooth(neck[1] + 25, neck[1] - 60, my) * (1 - smooth(head[1], head[1] + 24, np.abs(mx - head[0]))); t = math.radians(turn) * w; dx = dx - (my - neck[1]) * t; dy = dy + (mx - neck[0]) * t
        w = np.exp(-(((mx - scarf[0]) / 80) ** 2 + ((my - scarf[1]) / 55) ** 2)); dy = dy + flap * w * np.cos((mx - scarf[0]) / 60); dx = dx + flap * .5 * w
    return dx, dy
def draw(pose, face=0, x=0, y=0, sx=1, sy=1, lean=0, breath=0, sway=0, turn=0, flap=0):
    src = FACE[face] if pose == 'rest' else D[pose]; u, v = XX - CX - x, YY - FLOOR - y; a = math.radians(lean)
    u, v = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a); mx, my = u / (S * sx) + HIPX, v / (S * sy) + GROUND
    dx, dy = bend(mx, my, pose, breath, sway, turn, flap)
    return cv2.remap(src, (mx - dx).astype(np.float32), (my - dy).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
def spot(p, pose, x=0, y=0, sx=1, sy=1, lean=0, breath=0, sway=0, turn=0, flap=0):
    """where a point of the painting ends up on the frame, as fractions of it"""
    mx, my = at(*p, pose); dx, dy = bend(np.float64(mx), np.float64(my), pose, breath, sway, turn, flap); u, v = (mx + dx - HIPX) * S * sx, (my + dy - GROUND) * S * sy; a = math.radians(lean)
    return (CX + x + u * math.cos(a) - v * math.sin(a)) / W, (FLOOR + y + u * math.sin(a) + v * math.cos(a)) / H

def life(t, L, k=1.0, wide=1.0):
    """a breath every 4 s, a slow shift of weight: whole turns in L, so a clip starts and ends the same"""
    n, m = max(1, round(L / 4)), max(1, round(L / 8)); f = max(1, round(L * .45))
    return dict(breath=k * (.5 - .5 * math.cos(TAU * n * t / L)), sway=k * 9 * wide * math.sin(TAU * m * t / L), turn=k * 1.4 * (wide * .5 + .5) * math.sin(TAU * m * t / L), flap=k * 3 * wide * math.sin(TAU * f * t / L))
def plus(o, **p):
    for k, v in p.items(): o[k] = o.get(k, 1) * v if k in ('sx', 'sy') else o.get(k, 0) + v
    return o
def curve(t, *pts):
    """an eased line through (time, value) points"""
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b: return va + (vb - va) * float(smooth(a, b, np.float32(t)))
    return pts[-1][1]

# ---- the clips: drawings with how many 24ths each is held, and what her body does meanwhile. A number after a colon is the face.
def film(text): return [(w.split('*')[0], int(w.split('*')[1])) for w in text.split()]
CLIPS = {
    'idle': film('rest:0*50 rest:1*3 rest:0*22 rest:1*3 rest:2*40 rest:1*3 rest:0*20 rest:1*3 rest:0*8 23-1*8 23-2*8 23-3*34 23-4*12 23-1*8 rest:0*22 rest:1*3 rest:0*24'),
    'idle2': film('rest:0*3 rest:1*3 rest:2*36 rest:1*3 rest:0*6'),
    'idle3': film('23-1*6 23-2*6 23-3*20 23-4*10 23-1*6 rest:0*4 rest:1*3 rest:0*6'),
    'smallwin': film('21-1*7 rest:3*30 rest:1*3 rest:0*6'),
    'win': film('21-1*5 21-2*5 21-3*4 21-4*4 laugh*50 21-4*4 21-3*4 21-1*6 rest:0*5'),
    'spray': film('20-1*4 20-2*5 20-3*4 20-4*3 spray*66 20-4*4 20-3*4 20-2*5 20-1*5 rest:3*8 rest:0*4'),
    'bigwin': film('22-1*8 22-2*7 22-3*3 22-4*7 cheer*16 22-2*6 22-3*3 22-4*7 cheer*16 22-2*6 22-3*3 22-4*7 cheer*20 22-3*4 21-1*7 rest:3*10 rest:0*4'),
    'bonus': film('22-1*14 22-2*7 22-3*3 22-4*7 cheer*14 22-2*6 22-3*3 22-4*7 cheer*12 21-3*5 21-4*4 laugh*24 21-4*4 21-3*4 21-1*6 rest:0*4'),
    'tease': film('22-1*8 hope*92 22-1*6 rest:0*4'),
    'letdown': film('24-1*12 24-2*16 24-3*22 24-4*10 rest:0*4 rest:1*3 rest:0*6'),
}
# Each reaction opens on her standing pose for as long as the game takes to change clips, so two drawings are never seen through each
# other (they were, for three frames)
CLIPS = {n: f if n == 'idle' else [('rest:0', 4)] + f for n, f in CLIPS.items()}
LEN = {n: sum(k for _, k in f) / FPS for n, f in CLIPS.items()}
HOLD = {n: next((sum(k for _, k in f[:i]) / FPS, sum(k for _, k in f[:i + 1]) / FPS) for i, (d, k) in enumerate(f) if d in ('spray', 'laugh', 'hope') and k > 30) for n, f in CLIPS.items() if n in ('spray', 'win', 'tease')}
def shot(name, i):
    """frame i of a clip: the drawing, the face, and the warp"""
    n = i
    for j, (d, k) in enumerate(CLIPS[name]):
        if n < k: break
        n -= k
    t, L = i / FPS, LEN[name]; pose, _, face = d.partition(':'); u = n / k; o = life(t, L, 1 if name == 'idle' else .8, 2.0 if name == 'idle' else 1.0)  # (at rest she leans from hip to hip: check-crisp 6)
    if name == 'idle': look = curve(t, (3.0, 0), (3.5, 1), (4.7, 1), (5.2, 0), (12, 0)); plus(o, turn=3 * look, sway=6 * look)
    if name == 'idle2': k2 = curve(t, (0, 0), (.5, 1), (1.5, 1), (2.1, 0), (3, 0)); plus(o, turn=3.4 * k2, sway=11 * k2)
    if name == 'smallwin' and pose == 'rest': m = curve(t, (.25, 0), (.5, 1), (1.3, 1), (1.7, 0), (2, 0)); plus(o, turn=2.4 * m * math.sin(TAU * 1.5 * t), y=-5 * m * abs(math.sin(TAU * 1.5 * t)))
    if pose == 'laugh': m = math.sin(math.pi * u) ** .5; plus(o, turn=2.2 * m * math.sin(TAU * 1.5 * t), y=-5 * m * abs(math.sin(TAU * 1.5 * t)), sway=7 * m * math.sin(TAU * .75 * t))
    if pose == 'spray': m = math.sin(math.pi * u) ** .4; plus(o, lean=m * (-1.0 + .7 * math.sin(TAU * .8 * t)), x=m * (-5 + 2.4 * math.sin(TAU * 1.6 * t)), flap=m * 9 * math.sin(TAU * 2.4 * t))
    if pose == 'hope': m = math.sin(math.pi * u) ** .5; plus(o, lean=1.6 * m, sway=10 * m * math.sin(TAU * .5 * t), turn=2 * m * math.sin(TAU * .5 * t + .6), y=-3 * m * abs(math.sin(TAU * 1.1 * t)))
    if pose == '22-4': plus(o, y=-58 * math.sin(math.pi * (.12 + .76 * u)))                      # up and over the top of the jump
    if pose == 'cheer': land = math.exp(-5 * u) * math.cos(9 * u); plus(o, sy=1 - .035 * land, sx=1 + .02 * land, sway=8 * math.sin(math.pi * 2 * u), flap=8 * math.sin(TAU * 2 * t))
    if pose == '22-2': plus(o, sy=1 - .03 * math.sin(math.pi * u), sx=1 + .015 * math.sin(math.pi * u))
    return pose, int(face or 0), o
def frame(name, i): p, f, o = shot(name, i); return draw(p, f, **o)
def rgba(f): al = np.clip(f[..., 3:], 0, 255); return np.dstack([np.clip(f[..., :3] / np.maximum(al / 255, 1e-3), 0, 255) * (al > 0), al]).round().astype(np.uint8)
if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--sheet':
        rows = []
        for n in args[2:]:
            N = round(LEN[n] * FPS); rows.append(np.hstack([cv2.resize((lambda f: f[..., :3] + np.array((80, 74, 60)) * (1 - f[..., 3:] / 255))(frame(n, i)).clip(0, 255), (180, 320), interpolation=cv2.INTER_AREA) for i in [round(j * (N - 1) / 13) for j in range(14)]]))
        cv2.imwrite(args[1], cv2.cvtColor(np.vstack(rows).astype(np.uint8), cv2.COLOR_RGB2BGR)); sys.exit()
    for n in args or CLIPS:
        out = G + 'assets/character/' + n
        enc = lambda size, *o: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *([] if not size else ['-vf', f'scale={size}:flags=lanczos']), *o], stdin=subprocess.PIPE)
        a = enc('', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '30', '-g', '12' if n == 'spray' else '120', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', out + '.webm'); b = enc('450:800', '-r', '12', '-c:v', 'libwebp_anim', '-lossless', '0', '-q:v', '58', '-loop', '0', out + '.webp')
        for i in range(round(FPS * LEN[n])): d = rgba(frame(n, i)).tobytes(); a.stdin.write(d); b.stdin.write(d)
        for p in (a, b): p.stdin.close(); p.wait()
        print(n, round(LEN[n], 2), 's', os.path.getsize(out + '.webm') // 1024, 'KB', os.path.getsize(out + '.webp') // 1024, 'KB', flush=True)
    cv2.imwrite(G + 'assets/character/poster.png', cv2.cvtColor(rgba(frame('idle', 0)), cv2.COLOR_RGBA2BGRA))
    # the washer's tip through the hold, every other frame; [x, y] fractions of the picture, then the way it points
    h0, h1 = HOLD['spray']; tips = []
    for i in range(round(h0 * FPS), round(h1 * FPS), 2): p, _, o = shot('spray', i); x, y = spot((768, 318), 'spray', **o); bx, by = spot((640, 505), 'spray', **o); d = math.hypot((x - bx) * W, (y - by) * H); tips.append([round(float(v), 4) for v in (x, y, (x - bx) * W / d, (y - by) * H / d)])
    json.dump({'hold': [h0, h1], 'step': 2 / FPS, 'tips': tips}, open(G + 'source/nozzle.json', 'w')); g = G + 'game.js'; s = open(g).read()
    s = re.sub(r'clipLengths: \{[^}]*\}', 'clipLengths: { ' + ', '.join(f'{n}: {round(LEN[n] * 1000)}' for n in CLIPS) + ' }', s)
    s = re.sub(r"\n\t// \(make_clips\.py writes this line\)\n[^\n]*", '', s); s = s.replace("\n\twash: {", f"\n\t// (make_clips.py writes this line)\n\tnozzle: {{ hold: [{h0:.4f}, {h1:.4f}], step: {2 / FPS:.4f}, tips: {json.dumps(tips)} }},\n\twash: {{", 1); open(g, 'w').write(s)
    print('lengths', {k: round(v, 2) for k, v in LEN.items()}, 'tip', tips[0], tips[len(tips) // 2])
