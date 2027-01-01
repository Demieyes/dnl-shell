"""Ribbit Ronin: the frog's clips. Four takes (Seedance 2.5 on Layer, 1 Jan 2027, all from one standing picture on flat magenta; the takes and their
cut-out frames are not in the repo). Cut out by frog_key.py.
    python3 games/ribbit-ronin/source/tools/make_films.py <folder with sl, id, c_tease and c_letdown: the cut-out frames>  [clip ...]
Writes assets/character: film/ for the shell's film player, webm and webp for the fallback, the poster, and prints the clip lengths."""
import os, subprocess, sys
import cv2, numpy as np
SRC, G = sys.argv[1], 'games/ribbit-ronin/assets/character/'; W, H, FPS = 720, 1280, 24
FEET = H * .95
def pic(folder, i):
    p = cv2.cvtColor(cv2.imread(f'{SRC}/{folder}/{i:03d}.png', -1), cv2.COLOR_BGRA2RGBA).astype(np.float32); p[..., :3] *= p[..., 3:] / 255; return p
def warp(p, skew=0, sx=1, sy=1):
    """a lean and a squash about his feet, on the whole picture"""
    if not skew and sx == sy == 1: return p
    k = np.tan(np.radians(skew)); cx = W / 2
    m = np.float32([[sx, k * sy, cx - sx * cx - k * sy * FEET], [0, sy, FEET - sy * FEET]]); return cv2.warpAffine(p, m, (W, H), flags=cv2.INTER_CUBIC).clip(0, 255)
def sweep(p, t):
    """the swing itself: one clean white sweep round him with a dark edge, no fire. t: 0 to 1"""
    out = lambda v: 1 - (1 - min(1, max(0, v))) ** 3; h, z = out((t + .1) / .5), out((t - .28) / .72); a0, a1 = -1.15 - z * 2.95, -1.15 - h * 2.95
    if a0 - a1 < .05: return p
    S = 4; e = np.linspace(0, 1, 60); an = a0 + (a1 - a0) * e; wd = np.sin(np.pi * e) ** .8 * 48 * (1 - z * .6); c = np.float32([336, 770]); r = 318
    poly = np.concatenate([np.stack([c[0] + np.cos(an) * r, c[1] + np.sin(an) * r], 1), np.stack([c[0] + np.cos(an) * (r - wd), c[1] + np.sin(an) * (r - wd)], 1)[::-1]])
    big = np.zeros((H * S // 2, W * S // 2, 4), np.float32); q = (poly * S / 2).round().astype(np.int32); cv2.polylines(big, [q], True, (20, 32, 42, 255), 18, cv2.LINE_AA); cv2.fillPoly(big, [q], (255, 255, 255, 255), cv2.LINE_AA)
    o = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA); return o + p * (1 - o[..., 3:] / 255)
ease = lambda v: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, v)))
def laugh(n, deep):
    """blade held high: the take's own frames there and back, and his whole body shaking with the laugh"""
    loop = [36, 37, 38, 39, 38, 37, 36, 35, 34, 33, 32, 33, 34, 35]
    for i in range(n):
        env = min(1, i / 4, (n - 1 - i) / 4); b = np.sin(i / FPS * 2 * np.pi * 3.2) * deep * max(0, env); yield warp(pic('sl', loop[i % len(loop)]), 0, 1 - b * .5, 1 + b)
UP, DOWN = [92, 91, 90, 89, 88, 87, 86, 85, 84], list(range(84, 104))
def rest():
    """the take, with him breathing: twice in five seconds he rises two hundredths of his height and leans a hair to the board, from and back to the pose
    every clip starts on (the take alone moved 2.2% of his height, Goat of Valhalla's rest 5%: he must not stand frozen)"""
    for i in range(120): b = (1 - np.cos(i / 120 * 4 * np.pi)) / 2; yield warp(pic('id', i), -.55 * b, 1 - .006 * b, 1 + .022 * b)
HIT, HOLD = 11, 18   # slash: the frame the blade strikes on, and the one he stands on for as long as there are cuts to make
def slash():
    out = [pic('sl', i) for i in range(11)]
    for i in range(9): out.append(warp(sweep(pic('sl', 27), i / 6) if i < 7 else pic('sl', 27), 0, 1 + .03 * np.exp(-i / 2.2), 1 - .03 * np.exp(-i / 2.2)))
    return out + [pic('sl', i) for i in [28, 29, 30] + list(range(OUT, 104))]
OUT = 84
def win(): return [pic('sl', i) for i in UP] + list(laugh(30, .012)) + [pic('sl', i) for i in DOWN]
def bigwin(): return [pic('sl', i) for i in UP] + list(laugh(72, .018)) + [pic('sl', i) for i in DOWN]
LEAN = 4
def tease(): mid = list(range(30, 92)) + list(range(92, 30, -1)); return [warp(pic('c_tease', i), LEAN * ease(n / 16)) for n, i in enumerate(list(range(30)) + mid * 2)]
def teaseout(): return [warp(pic('c_tease', i), LEAN * (1 - ease(n / 14))) for n, i in enumerate(range(92, 121))]
def letdown(): return [pic('c_letdown', i) for i in range(121)]
def crisp(p): return np.dstack([np.minimum((p[..., :3] + .45 * (p[..., :3] - cv2.GaussianBlur(p[..., :3], (0, 0), 1.1))).clip(0, 255), p[..., 3:]), p[..., 3:]])   # what the video codec takes off the ink lines, put back first
def write(name, frames, slots):
    """for the film player: colour on the left, the cut-out as grey on the right, in ordinary video. For the fallback: see-through webm and webp"""
    os.makedirs(G + 'film', exist_ok=True); jobs = []
    run = lambda fmt, size, *o: jobs.append((fmt, subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', fmt, '-s', size, '-r', str(FPS), '-i', '-', *o], stdin=subprocess.PIPE)))
    tv = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
    if 'film' in slots:
        run('rgb24', f'{W * 2}x{H}', *tv, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-profile:v', 'high', '-bf', '0', *(['-g', '6'] if name == 'slash' else []), '-movflags', '+faststart', f'{G}film/{name}.mp4')
        run('rgb24', f'{W * 2}x{H}', *tv, '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '28', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', f'{G}film/{name}.webm')
    if 'clip' in slots:
        run('rgba', f'{W}x{H}', '-vf', 'scale=900:1600:flags=lanczos', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '26', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', f'{G}{name}.webm')
        run('rgba', f'{W}x{H}', '-vf', 'scale=450:800:flags=lanczos', '-r', '12', '-c:v', 'libwebp_anim', '-lossless', '0', '-q:v', '60', '-loop', '0', f'{G}{name}.webp')
    n = 0
    for p in frames:
        n += 1
        p = crisp(p); two = np.concatenate([p[..., :3], np.repeat(p[..., 3:], 3, 2)], 1).clip(0, 255).round().astype(np.uint8).tobytes(); un = np.dstack([p[..., :3] / np.maximum(p[..., 3:] / 255, 1e-3) * (p[..., 3:] > 0), p[..., 3:]]).clip(0, 255).round().astype(np.uint8).tobytes()
        for fmt, j in jobs: j.stdin.write(two if fmt == 'rgb24' else un)
    for _, j in jobs: j.stdin.close(); j.wait()
    print(f'{name}: {round(n / FPS * 1000)}', slots, flush=True)
if __name__ == '__main__':
    want = sys.argv[2:]; full = lambda: [warp(pic('c_tease', i), LEAN * ease(i / 16) * ease((120 - i) / 16)) for i in range(121)]
    PLAN = {'rest': (rest, ['film']), 'idle': (rest, ['clip']), 'slash': (slash, ['film', 'clip']), 'win': (win, ['film', 'clip']), 'bonus': (win, ['clip']), 'bigwin': (bigwin, ['film', 'clip']), 'letdown': (letdown, ['film', 'clip'])}
    for n, (f, s) in PLAN.items():
        if not want or n in want: write(n, f(), s)
    if not want or 'tease' in want: write('tease', tease(), ['film']); write('teaseout', teaseout(), ['film']); write('tease', full(), ['clip'])
    if not want: cv2.imwrite(G + 'poster.png', cv2.cvtColor(cv2.resize(np.dstack([(pic('id', 0)[..., :3] / np.maximum(pic('id', 0)[..., 3:] / 255, 1e-3)).clip(0, 255), pic('id', 0)[..., 3]]), (900, 1600), interpolation=cv2.INTER_CUBIC).clip(0, 255).round().astype(np.uint8), cv2.COLOR_RGBA2BGRA))
