"""The two looping films on the title screen (game.intro.callouts[].video), from the game's own art and her own clips.
   intro-1  Witch's Brew: three spells in a row, each making more wilds than the last (2, 4, 9)
   intro-2  Max Brew: wilds, then the 50,000x
Her clips all start and end in one pose, so they follow each other with no join.   python3 source/tools/make_films.py"""
import math, subprocess, functools, numpy as np, cv2
from PIL import Image
import make_cards as mc  # (moves to the game's folder)
from make_titles import build, GOLD
W, H, FPS = 768, 480, 24
C, X, Y = 130, 26, 45  # cell, and the board's corner; 4 x 3 big cells, so it still reads at a phone's size
rgba = lambda im: np.asarray(im.convert('RGBA'))
def over(a, q, x, y, k=1.):
    """q (RGBA) onto a (RGB), its middle at x, y"""
    h, w = q.shape[:2]; x, y = int(round(x - w / 2)), int(round(y - h / 2)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = q[y0 - y:y1 - y, x0 - x:x1 - x]; m = s[..., 3:].astype(np.float32) * (k / 255); a[y0:y1, x0:x1] = (a[y0:y1, x0:x1] * (1 - m) + s[..., :3] * m).astype(np.uint8)
@functools.lru_cache(400)
def sprite(n, s, turn=0): return rgba(mc.art(n, max(8, s), turn))
TILE = {'H1': ((143, 61, 16), (217, 138, 42)), 'H2': ((44, 106, 53), (111, 174, 85)), 'H3': ((22, 96, 122), (79, 166, 192)), 'H4': ((125, 31, 76), (200, 90, 140))}  # game.js plates
@functools.lru_cache(40)
def cell(n):
    """a symbol as the board shows it: a high on its coloured tile, a low bare and a little smaller"""
    from PIL import ImageDraw
    k = 3; t = Image.new('RGBA', (C * k, C * k))
    if n in TILE: ImageDraw.Draw(t).rounded_rectangle((9 * k, 9 * k, (C - 9) * k, (C - 9) * k), 20 * k, fill=(*TILE[n][0], 255), outline=(*TILE[n][1], 255), width=3 * k)
    t = t.resize((C, C), Image.LANCZOS); q = mc.art(n, C - 16 if n in TILE or n in 'WS' else C - 30); t.alpha_composite(q, ((C - q.width) // 2, (C - q.height) // 2)); return rgba(t)
def glow(a, spots, colour):
    q = 4; g = np.zeros((H // q, W // q), np.float32); yy, xx = np.mgrid[0:H // q, 0:W // q].astype(np.float32)
    for x, y, r, k in spots: g += k * np.exp(-((xx - x / q) ** 2 + (yy - y / q) ** 2) / (2 * (r / q) ** 2))
    g = cv2.resize(np.clip(g, 0, 1.3), (W, H)); return cv2.add(a, np.clip(g[..., None] * np.array(colour, np.float32), 0, 255).astype(np.uint8))
def her(clip, speed, h=640):
    """every frame of a clip at a speed, on the canvas she has in the game (filmed small, shown 1.3 times as big)"""
    ch = round(h * 1.3 / 2) * 2; cw = round(ch * 768 / 1344 / 2) * 2
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', f'assets/character/{clip}.webm', '-vf', f'setpts=PTS/{speed},fps={FPS},scale={cw}:{ch}', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, ch, cw, 4)
at = lambda r, c: (X + (c + .5) * C, Y + (r + .5) * C)
LOW, HIGH = ['L1', 'L2', 'L3', 'L4', 'L5'], ['H1', 'H2', 'H3', 'H4']
def grid(seed):
    r = np.random.default_rng(seed); g = [[None] * 4 for _ in range(3)]
    for i in range(3):
        for j in range(4): g[i][j] = str(r.choice([n for n in LOW + HIGH + HIGH if n not in (g[i - 1][j] if i else '', g[i][j - 1] if j else '')]))
    return g
def back(name, tint, colour):
    a = np.array(mc.scene(name, tint, colour, cx=450, cy=400, a=.7).convert('RGB').resize((W, H), Image.LANCZOS)); p = np.array(a)
    cv2.rectangle(p, (X - 6, Y - 6), (X + 4 * C + 6, Y + 3 * C + 6), (13, 24, 25), -1); a = cv2.addWeighted(a, .62, np.full_like(a, (16, 12, 18)), .38, 0); a[Y - 6:Y + 3 * C + 7, X - 6:X + 4 * C + 7] = p[Y - 6:Y + 3 * C + 7, X - 6:X + 4 * C + 7]
    for m, w, col in ((13, 20, (52, 30, 18)), (13, 14, (92, 56, 34)), (4, 3, (246, 176, 60)), (22, 3, (246, 176, 60))): cv2.rectangle(a, (X - m, Y - m), (X + 4 * C + m, Y + 3 * C + m), col, w, cv2.LINE_AA)
    return a
def reels(a, old, new, f, start, stop, born, hush):
    """the board at frame f: spinning from start, reel by reel to rest from stop; born = {cell: frame it turned wild}"""
    view = a[Y:Y + 3 * C, X:X + 4 * C]; layer = np.array(a)
    for c in range(4):
        end = stop + c * 2
        if start <= f < end:
            off = (f - start) * .62 * C; strip = [new[r][c] for r in range(3)] + [HIGH[(r + c) % 4] if r % 2 else LOW[(r * 2 + c) % 5] for r in range(6)]
            for k in range(len(strip)):
                y = (k * C + off) % (len(strip) * C) - C
                if -C < y < 4 * C: over(layer, blurred(strip[k]), X + (c + .5) * C, Y + y + .5 * C)
        else:
            g = new if f >= end else old; bump = -9 * math.exp(-(f - end) / 2.2) * math.cos((f - end) * 1.1) if 0 <= f - end < 12 else 0
            for r in range(3):
                if (r, c) not in born or f < born[(r, c)]: over(layer, cell(g[r][c]), X + (c + .5) * C, Y + (r + .5) * C - bump, 1 - hush)
    view[:] = layer[Y:Y + 3 * C, X:X + 4 * C]
@functools.lru_cache(None)
def blurred(n): return cv2.GaussianBlur(cv2.copyMakeBorder(cell(n), 24, 24, 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)), (1, 0), sigmaX=.1, sigmaY=9)
def wilds(a, f, born):
    hot = [(c, (f - b) / FPS) for c, b in born.items() if f >= b]
    if not hot: return a
    a = glow(a, [(*at(*c), 60 + 28 * math.exp(-u * 6), .28 + .95 * math.exp(-u * 6)) for c, u in hot], (120, 255, 60))
    for c, u in hot: over(a, sprite('W', int((C + 4) * (1 + .55 * math.exp(-u * 7) * math.cos(u * 13)))), *at(*c))
    for c, u in hot:  # green drops burst out of the cell
        if u < .55:
            r = np.random.default_rng(c[0] * 9 + c[1]); x, y = at(*c)
            for _ in range(13):
                th, v = r.uniform(0, 6.28), r.uniform(90, 260); px, py = x + math.cos(th) * v * u, y + math.sin(th) * v * u + 330 * u * u; s = r.uniform(3, 8) * (1 - u / .55)
                cv2.circle(a, (int(px), int(py)), max(1, int(s)), (70, 190, 30), -1, cv2.LINE_AA); cv2.circle(a, (int(px - s * .3), int(py - s * .3)), max(1, int(s * .4)), (215, 255, 150), -1, cv2.LINE_AA)
    return a
def encode(name, seq):
    p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=640:400:flags=lanczos -c:v libx264 -preset slow -crf 30 -pix_fmt yuv420p -movflags +faststart assets/cards/{name}.mp4'.split(), stdin=subprocess.PIPE); n = 10
    for i in range(n): k = (i + 1) / (n + 1); seq[-n + i] = cv2.addWeighted(seq[-n + i], 1 - k, seq[0], k, 0)  # the end melts into the start: no jump
    for f in seq: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); mc.Image.fromarray(np.vstack([np.hstack([cv2.resize(seq[int(len(seq) * k / 16)], (384, 240)) for k in range(r * 4, r * 4 + 4)]) for r in range(4)])).save(f'/tmp/fxh/{name}.jpg', quality=88); print(name, len(seq))
def show(a, q): over(a, q, 640, H + 8 - q.shape[0] / 2)

def brew():
    speed, clips = 1.5, (('M1', 1.042), ('M3', 1.333), ('M4', 1.375)); seq = []; at0 = 0; bg = back('midnight', (.75, .75, .95), (150, 255, 70)); old = grid(9)
    cells = ([(1, 1), (2, 2)], [(0, 1), (1, 3), (2, 0), (1, 2)], [(0, 0), (0, 3), (1, 1), (1, 2), (0, 2), (2, 2), (2, 0), (2, 3), (1, 0)])
    for i, (clip, hit) in enumerate(clips):
        q = her(clip, speed); n = len(q); new = grid(20 + i); hit = round(hit / speed * FPS) + 3
        born = {c: hit + int(k * (1.6 if i < 2 else .9)) for k, c in enumerate(cells[i])}
        for f in range(n):
            a = np.array(bg)
            reels(a, old, new, f, 0 if i else -99, 7 if i else -20, {} if f < 7 else born, .0)
            a = wilds(a, f, born)
            t = (f - hit) / FPS
            if i == 0:
                for k, c in enumerate(cells[0] + [(0, 3), (2, 0), (0, 0)]):  # frogs fall in
                    u = (f - hit + 7 - k * 2) / 9
                    if 0 < u < 2.4: x, y = at(*c); over(a, sprite(f'frog{k % 3}', 128, (k * 23) % 40 - 20), x, y - 420 * (1 - min(u, 1)) ** 1 - (60 * math.sin(math.pi * (u - 1) / 1.4) if u > 1 else 0), 1 if u < 1.5 else max(0, (2.4 - u) / .9) * (0.0 if k < 2 else 1))
            if i == 1 and -.12 < t < .42:  # the cat's paw rakes across
                u = (t + .12) / .54; over(a, sprite('paw', 330, -12), 720 - 760 * u, 60 + 300 * u)
                for k in range(3): x = 700 - 640 * u + k * 46; cv2.line(a, (int(x + 150), int(20 + 250 * u)), (int(x + 10), int(80 + 300 * u)), (255, 150, 225), 5, cv2.LINE_AA)
            if i == 2 and 0 <= t < .7: a = glow(a, [(X + 2 * C, Y + 1.5 * C, 80 + 380 * t, .42 * (1 - t / .7))], (150, 255, 60))
            show(a, q[f]); seq.append(a)
        old = [r[:] for r in new]
    encode('intro-1', seq)
def top():
    q = her('bigwin', 1.); bg = back('shop', (1.1, .85, .6), (255, 190, 70)); new = grid(41); seq = []; n = len(q)
    order = [(1, 1), (2, 3), (0, 2), (2, 0), (1, 3), (2, 1), (0, 0), (0, 3), (1, 2)]; born = {c: 9 + k * 4 for k, c in enumerate(order)}
    t = mc.fit(build([('50,000x', 200, GOLD)], seed=30), 540, 210); slam = 50; r = np.random.default_rng(4); coins = [(r.uniform(0, 560), r.uniform(0, 1), r.uniform(.5, 1.1), r.uniform(4, 9)) for _ in range(60)]
    for f in range(n):
        a = np.array(bg); reels(a, new, new, f, -99, -20, born, 0); a = wilds(a, f, born)
        if f >= slam:
            u = (f - slam) / FPS; a = cv2.addWeighted(a, 1 - .66 * min(1, u * 4), np.zeros_like(a), 0, 0); a = glow(a, [(X + 2 * C, Y + 1.5 * C, 150, .2 + .7 * math.exp(-u * 6))], (255, 190, 70))
            for x, ph, v, s in coins:  # gold sparks rain
                y = ((ph + v * u) % 1) * 520 - 20; cv2.circle(a, (int(x), int(y)), int(s), (255, 190, 60), -1, cv2.LINE_AA); cv2.circle(a, (int(x - s * .3), int(y - s * .3)), max(1, int(s * .4)), (255, 246, 190), -1, cv2.LINE_AA)
            k = 1 + .5 * math.exp(-u * 7) * math.cos(u * 12) + .015 * math.sin(u * 9); over(a, rgba(t.resize((int(t.width * k), int(t.height * k)), Image.BILINEAR)), X + 2 * C, Y + 1.5 * C)
        show(a, q[f]); seq.append(a)
    encode('intro-2', seq)
brew(); top()
