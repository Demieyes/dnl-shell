"""Seven Dead Husbands' trailer, vertical clip and moving thumbnail, cut from films of the game itself (tools/film-game.mjs with SOUND) and its end cards.
    python3 games/seven-dead-husbands/source/tools/make_trailer.py <folder: title road fune seven max tallt tall tallm, each .mp4 and .json> [trailer vertical thumb]
Every change of picture is her curtains: shut over the old one, open on the new."""
import sys, json, subprocess, importlib.util, cv2, numpy as np
ID = 'seven-dead-husbands'; D, M, FPS, SR = sys.argv[1] + '/', f'release/{ID}/media/SevenDeadHusbands-', 24, 48000
sp = importlib.util.spec_from_file_location('fs', 'tools/film-sound.py'); fs = importlib.util.module_from_spec(sp); sp.loader.exec_module(fs); take = lambda n: fs.load(ID, n)
def film(n, a, b):
    v = cv2.VideoCapture(f'{D}{n}.mp4'); i = 0
    while True:
        ok, f = v.read()
        if not ok or i >= round(b * FPS): break
        if i >= round(a * FPS): yield f
        i += 1
logs = {}
def sound(n, a, b): logs.setdefault(n, fs.track(ID, f'{D}{n}.json')); return logs[n][round(a * SR):round(b * SR)]
def still(n, s):
    f = cv2.imread(f'{M}{n}.jpg')
    for _ in range(round(s * FPS)): yield f
HALF = {}
def curtain(f, shut):
    """the two painted halves over a picture: shut 0 (gone) to 1 (meeting), gathered a little while they travel"""
    h, w = f.shape[:2]
    if (w, h) not in HALF: c = cv2.resize(cv2.imread(f'games/{ID}/assets/decor/curtains{".portrait" if h > w else ""}.webp')[..., :3], (w, h), interpolation=cv2.INTER_AREA); HALF[w, h] = c[:, :w // 2], c[:, w // 2:]
    l, r = HALF[w, h]; out = f.copy(); wide = w // 2; k = round(wide * (.6 + .4 * shut)); show = round(wide * shut)
    if show < 2: return out
    a = cv2.resize(l, (max(k, show), h), interpolation=cv2.INTER_LINEAR); out[:, :show] = a[:, -show:]; a = cv2.resize(r, (max(k, show), h), interpolation=cv2.INTER_LINEAR); out[:, w - show:] = a[:, :show]; return out
SHUT, STAY, OPEN = 9, 2, 10; ease = lambda t: 1 - (1 - min(1, t)) ** 2.4
def make(parts, out, size, mute=False):
    """parts: (pictures, sound or None, 'curtain' | 'hard')"""
    tmp = D + 'silent.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{size[0]}x{size[1]}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    last, n, mix, swish = None, 0, np.zeros((SR * 90, 2)), take('sfx-transition')
    def add(x, at, g=1.0): a = round(at / FPS * SR); mix[a:a + len(x)] += x * g
    for pics, snd, kind in parts:
        if last is not None and kind == 'curtain':
            add(swish[:round(.95 * SR)], n - 2, .9)
            for i in range(SHUT + STAY): p.stdin.write(curtain(last, min(1, ease((i + 1) / SHUT))).tobytes()); n += 1
            add(swish[round(1.2 * SR):], n, .8)
        at = n
        for i, f in enumerate(pics):
            if f.shape[1::-1] != size: f = cv2.resize(f, size, interpolation=cv2.INTER_AREA)
            g = curtain(f, 1 - ((i + 1) / OPEN) ** 1.8) if at and kind == 'curtain' and i < OPEN else f
            p.stdin.write(g.tobytes()); n += 1; keep = f
        last = keep; long = round((n - at) / FPS * SR)
        if snd is not None: q = snd[:long].copy(); e = np.ones(len(q)); k = 4800; e[:k] = np.linspace(0, 1, k); e[-k:] = np.linspace(1, 0, k); add(q * e[:, None], at)
    p.stdin.close(); p.wait(); mix = mix[:round(n / FPS * SR)]; k = round(.9 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
    if mute: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c', 'copy', '-movflags', '+faststart', out], check=True)
    else: fs.save(mix, D + 'mix.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', D + 'mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
    print(out, round(n / FPS, 1), 's')
t = lambda n, a, b, k='curtain': (film(n, a, b), sound(n, a, b), k)
title = lambda n, b: (film(n, .4, b), take('music-base')[:round((b - .4) * SR)] * .6, 'curtain')
def outro(s): x = take('music-base')[SR * 19:SR * 19 + round(s * SR)] * .5; r = take('bonus-end') * .5; x[:min(len(x), len(r))] += r[:len(x)]; return x
if __name__ == '__main__':
    what = sys.argv[2:] or ('trailer', 'vertical', 'thumb'); C = json.load(open(D + 'cuts.json'))  # (each part: [film, from, to, 'curtain' or 'hard'])
    if 'trailer' in what: make([title('title', 2.8)] + [t(*c) for c in C['trailer']] + [(still('End-card', 3.4), outro(3.4), 'curtain')], M + 'Trailer.mp4', (1920, 1080))
    if 'vertical' in what: make([title('tallt', 2.3)] + [t(*c) for c in C['vertical']] + [(still('End-card-tall', 3), outro(3), 'curtain')], M + 'Vertical.mp4', (1080, 1920))
    if 'thumb' in what: make([t(*c) for c in C['thumb']], M + 'Animated-thumbnail.mp4', (1920, 1080), mute=True)
