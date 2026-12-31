"""Full Service: the mechanic's clips, filmed (Kling 4.5 on Layer, 31 Dec 2026; the takes are not in the repo). Every take starts and ends on
the one standing picture (source/live/rest.png, 1080x1920 = 1.2 x the clip canvas), on flat green, so nothing has to be lined up.
Takes the place of make_clips.py. (Dylan, 31 Dec 2026: "still just not good ... They arent fluid", "limit those to only a few triggers")
    python3 games/full-service/source/tools/make_films.py <folder with idle, nod, spray and cheer .mp4> [clip ...]
Writes assets/character (webm and webp, the poster), the clip lengths, and where the washer's tip is while she sprays, into game.js."""
import json, os, re, subprocess, sys
import cv2, numpy as np
G = 'games/full-service/'; W, H, FPS = 900, 1600, 24
TAKES = {'idle': 'idle', 'smallwin': 'nod', 'spray': 'spray', 'bigwin': 'cheer'}
def read(path):
    cap, out = cv2.VideoCapture(path), []
    while True:
        ok, f = cap.read()
        if not ok: return out
        out.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
def key(f):
    """green is how far G stands over the larger of R and B: about 150 on the backdrop, 0 on the teal shirt and hose. An edge is unmixed from the backdrop"""
    f = f.astype(np.float32); bg = np.median(np.concatenate([f[:60, :60].reshape(-1, 3), f[:60, -60:].reshape(-1, 3), f[-60:, -60:].reshape(-1, 3)]), 0); full = bg[1] - max(bg[0], bg[2])
    over = f[..., 1] - np.maximum(f[..., 0], f[..., 2]); a = 1 - np.clip((over - .10 * full) / (.72 * full), 0, 1)
    solid = np.clip((a - .06) / .9, 0, 1)[..., None]; c = (f - (1 - np.maximum(a, .05))[..., None] * bg) / np.maximum(a, .05)[..., None]; c = np.clip(c, 0, 255)
    c[..., 1] = np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2]) + 4)
    m = (solid[..., 0] > .1).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)     # specks of noise in the backdrop
    keep = np.zeros(n, bool); keep[1:] = st[1:, 4] > 400; solid = solid * cv2.dilate(keep[lab].astype(np.uint8), np.ones((3, 3), np.uint8))[..., None]
    p = cv2.resize(np.dstack([c * solid, solid * 255]), (W, H), interpolation=cv2.INTER_AREA); al = np.clip(p[..., 3:], 0, 255)
    return np.dstack([np.clip(p[..., :3] / np.maximum(al / 255, 1e-3), 0, 255) * (al > 0), al]).round().astype(np.uint8)
def order(name, n):
    """which frame of the take is shown when. At rest she first just breathes (the quiet start, there and back) and then does the whole take"""
    if name == 'idle': return list(range(0, 34)) + list(range(34, 0, -1)) + list(range(n - 1))
    if name == 'spray': return UP + list(range(READY, LOOP[1] + 1)) + UP[::-1]
    return list(range(n))
# the spray: up at 1.4 times the take's pace, the stretch she sprays through (its two ends look the same, so it goes round), and down the way she came
# (in the take she lets the lance dip on the way back and its tip leaves the picture)
READY, LOOP = 36, (45, 79); UP = [i for i in (round(i * 1.4) for i in range(26)) if i < READY]
def lean(f, i, n, by=20):
    """at rest: one slow, small lean from her boots over the whole loop, on top of the take (she stood stiller than check-crisp allows)"""
    x = by * np.sin(2 * np.pi * i / n); y = np.arange(H, dtype=np.float32)[:, None]; up = np.clip((1560 - y) / 1400, 0, 1.1) ** 1.4
    mx = np.arange(W, dtype=np.float32)[None] - np.float32(x) * up; p = f.astype(np.float32); p[..., :3] *= p[..., 3:] / 255
    p = cv2.remap(p, mx.astype(np.float32), np.broadcast_to(y, (H, W)).copy(), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT).clip(0, 255); return np.dstack([(p[..., :3] / np.maximum(p[..., 3:] / 255, 1e-3)).clip(0, 255) * (p[..., 3:] > 0), p[..., 3:]]).round().astype(np.uint8)
def write(name, frames):
    out = G + 'assets/character/' + name
    enc = lambda size, *o: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *([] if not size else ['-vf', f'scale={size}:flags=lanczos']), *o], stdin=subprocess.PIPE)
    a = enc('', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '33', '-g', '12' if name == 'spray' else '120', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', out + '.webm'); b = enc('450:800', '-r', '12', '-c:v', 'libwebp_anim', '-lossless', '0', '-q:v', '60', '-loop', '0', out + '.webp')
    for f in frames: a.stdin.write(f.tobytes()); b.stdin.write(f.tobytes())
    for p in (a, b): p.stdin.close(); p.wait()
    print(name, len(frames) / FPS, 's', os.path.getsize(out + '.webm') // 1024, 'KB', os.path.getsize(out + '.webp') // 1024, 'KB', flush=True)
FW, FH = 720, 1280
def film(name, frames):
    """for the shell's film player (shell/CharacterFilm.svelte): colour on the left, the cut-out as grey on the right, in ordinary video, so the
    graphics chip decodes it (video with see-through parts is always decoded by the processor, twice over: that was her lag)"""
    os.makedirs(G + 'assets/character/film', exist_ok=True); out = G + 'assets/character/film/' + name
    enc = lambda *o: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{FW * 2}x{FH}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', *o], stdin=subprocess.PIPE)
    a = enc('-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-profile:v', 'high', '-bf', '0', '-movflags', '+faststart', out + '.mp4'); b = enc('-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '30', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', out + '.webm')
    for f in frames:
        q = f.astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.resize(q, (FW, FH), interpolation=cv2.INTER_AREA).clip(0, 255)
        two = np.concatenate([q[..., :3], np.repeat(q[..., 3:], 3, 2)], 1).round().astype(np.uint8).tobytes(); a.stdin.write(two); b.stdin.write(two)
    for p in (a, b): p.stdin.close(); p.wait()
    print('film', name, len(frames) / FPS, 's', os.path.getsize(out + '.mp4') // 1024, 'KB mp4', os.path.getsize(out + '.webm') // 1024, 'KB webm', flush=True)
def films(src, only=()):
    """rest: she only breathes and sways, always near her standing pose, so anything can start at once. hair: the rest of her resting take, only when
    nobody is playing. tease: up into crossed fingers and there and back in that pose for as long as a tease can last; teaseout: down again"""
    take = lambda n: [key(f) for f in read(f'{src}/{n}.mp4')]
    sway = lambda fs, x: [lean(f, i, len(fs), x) for i, f in enumerate(fs)]
    if only != ['tease']:
      idle = take('idle'); film('rest', sway([idle[i] for i in list(range(34)) + list(range(34, 0, -1))], 13)); film('hair', sway(idle, 20)); del idle
      film('smallwin', take('nod')); s = take('spray'); film('spray', [s[i] for i in order('spray', len(s))]); del s; film('bigwin', take('cheer'))
    t = take('tease'); hold = list(range(25, 50)) + list(range(50, 25, -1)); up = [round(6 + i * 1.3) for i in range(15)]; film('tease', [t[i] for i in up + hold * 4]); film('teaseout', [t[i] for i in range(50, len(t))])
def tip(f):
    """the brass tip of the lance and the way it points, as fractions of the picture: the figure's furthest point up and to the right, and the lance's own line"""
    a = f[..., 3] > 128; f = f.astype(np.int32); ys, xs = np.where(a); s = xs - .55 * ys; i = s >= s.max() - 6; x, y = xs[i].mean(), ys[i].mean()
    near = (np.hypot(xs - x, ys - y) < 170); px, py = xs[near] - x, ys[near] - y; u, _, _ = np.linalg.svd(np.cov(np.stack([px, py]))); d = u[:, 0] * np.sign(u[0, 0]); return float(x), float(y), float(d[0]), float(d[1])
if __name__ == '__main__':
    if sys.argv[2:3] == ['films']: films(sys.argv[1], sys.argv[3:]); sys.exit()
    src, want = sys.argv[1], sys.argv[2:] or list(TAKES); g = G + 'game.js'; s = open(g).read(); lens = dict((k, int(v)) for k, v in re.findall(r'(\w+): (\d+)', re.search(r'clipLengths: \{([^}]*)\}', s)[1]) if k in TAKES)
    for name in want:
        shot = [key(f) for f in read(f'{src}/{TAKES[name]}.mp4')]; frames = [shot[i] for i in order(name, len(shot))]; frames = [lean(f, i, len(frames)) for i, f in enumerate(frames)] if name == 'idle' else frames; write(name, frames); lens[name] = round(len(frames) / FPS * 1000)
        if name == 'idle': cv2.imwrite(G + 'assets/character/poster.png', cv2.cvtColor(shot[0], cv2.COLOR_RGBA2BGRA))
        if name == 'spray':
            t = np.array([tip(f) for f in shot]); t = t[READY:LOOP[1] + 1]; t = np.stack([np.convolve(np.pad(c, 1, 'edge'), [.25, .5, .25], 'valid') for c in t.T], 1)[::2]; t[:, 2:] /= np.hypot(t[:, 2], t[:, 3])[:, None]
            tips = [[round(x / W, 4), round(y / H, 4), round(a, 4), round(b, 4)] for x, y, a, b in t.tolist()]
            s = re.sub(r'(\t// \()\w+\.py( writes this line\)\n)[^\n]*', lambda m: f"{m[1]}make_films.py{m[2]}\tnozzle: {{ from: {len(UP) / FPS:.4f}, hold: [{(len(UP) + LOOP[0] - READY) / FPS:.4f}, {(len(UP) + LOOP[1] - READY) / FPS:.4f}], step: {2 / FPS:.4f}, tips: {json.dumps(tips)} }},", s)
    s = re.sub(r'clipLengths: \{[^}]*\}', 'clipLengths: { ' + ', '.join(f'{n}: {lens[n]}' for n in TAKES if n in lens) + ' }', s); open(g, 'w').write(s)
