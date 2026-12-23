# The bonus-menu pictures, the two intro cards and the two intro films, put together from the game's own art:
# the backyard, the board, the symbols and frames of his own clips. Costs nothing and always matches the game.
#   python3 source/tools/make_cards.py [cards] [films]     (from games/wicker-husband; first run key_moves.py, which leaves his frames in /tmp/km_*)
import sys, glob, math, subprocess, functools, numpy as np, cv2
from PIL import Image, ImageFilter
rng = np.random.default_rng(3); LOW, HIGH = ['L1', 'L2', 'L3', 'L4', 'L5'], ['H1', 'H2', 'H3', 'H4']
box = lambda im: im.crop(im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox())
@functools.lru_cache(None)
def sym(n, s): q = box(Image.open(f'assets/symbols/{n}.png').convert('RGBA')); k = s / max(q.size); return q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS)
@functools.lru_cache(400)
def pose(clip, i, h, w0=0):
    """one frame of a clip, scaled so the full 1280-tall canvas is h tall (keeps him the same size through a clip)"""
    L = sorted(glob.glob(f'/tmp/km_{clip}/*.png')); im = Image.open(L[min(len(L) - 1, int(i))]).convert('RGBA'); return im.resize((round(im.width * h / im.height), round(h)), Image.LANCZOS)
frames = lambda clip: len(glob.glob(f'/tmp/km_{clip}/*.png'))
def glow(W, H, spots, colour):
    """soft light: spots = (x, y, radius, strength); worked out at quarter size"""
    q = 4; g = np.zeros((H // q, W // q), np.float32); yy, xx = np.mgrid[0:H // q, 0:W // q].astype(np.float32)
    for x, y, r, a in spots: g += a * np.exp(-((xx - x / q) ** 2 + (yy - y / q) ** 2) / (2 * (r / q) ** 2))
    return cv2.resize(np.clip(g, 0, 1.4), (W, H))[..., None] * np.array(colour, np.float32)
def rays(W, H, cx, cy, colour, turn=0., n=14, a=.35):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); th = np.arctan2(yy - cy, xx - cx) + turn; r = np.hypot(xx - cx, yy - cy) / W
    return (np.clip(np.cos(th * n), 0, 1) ** 1.5 * np.exp(-r * 1.6) * a)[..., None] * np.array(colour, np.float32)
light = lambda im, add: Image.fromarray(np.clip(np.asarray(im.convert('RGB')).astype(np.float32) + add, 0, 255).astype(np.uint8)).convert('RGBA')
LOOK = {'day': ((1, 1, 1), (255, 190, 70)), 'gold': ((1.12, .92, .55), (255, 190, 50)), 'night': ((.30, .42, .82), (90, 200, 255)), 'fire': ((1.05, .42, .24), (255, 120, 30)), 'dusk': ((1.0, .62, .60), (255, 150, 60)), 'lime': ((.45, .82, .42), (190, 255, 80))}
@functools.lru_cache(None)
def yard(W, H, look, soft=5):
    im = Image.open('source/backgrounds/yard.png').convert('RGB'); k = max(W / im.width, H / im.height); im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS); im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(soft))
    a = np.asarray(im).astype(np.float32) * np.array(LOOK[look][0], np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); a *= (1.06 - .55 * (((xx / W - .5) * 1.5) ** 2 + ((yy / H - .5) * 1.3) ** 2))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
GRID = [['L3', 'H2', 'L1', 'L5', 'H4'], ['L2', 'L4', 'H3', 'L2', 'L1'], ['H1', 'L1', 'L5', 'H2', 'L3'], ['L4', 'H4', 'L2', 'L1', 'L5'], ['H3', 'L3', 'L4', 'H1', 'L2']]  # GRID[row][reel]
@functools.lru_cache(None)
def frame(B): return Image.open('assets/frame/reels.png').convert('RGBA').resize((B, B), Image.LANCZOS)
def board(im, x, y, B, grid, hot=(), dim=.0, pop={}, colour=(255, 200, 60), blur=()):
    """the 5x5 board at x,y; hot = lit cells (row, reel); pop = {(row, reel): scale}; blur = reels still spinning {reel: offset}"""
    pad = B * .036; c = (B - 2 * pad) / 5; panel = Image.new('RGBA', (B, B)); panel.paste((26, 15, 10, 255), (int(pad * .6), int(pad * .6), int(B - pad * .6), int(B - pad * .6)))
    from PIL import ImageDraw
    d = ImageDraw.Draw(panel)
    for r in range(5):
        for k in range(5): d.rounded_rectangle((pad + k * c + 3, pad + r * c + 3, pad + (k + 1) * c - 3, pad + (r + 1) * c - 3), c * .14, fill=(150, 74, 14, 255) if (r, k) in hot else (62, 40, 26, 255), outline=(*colour, 255) if (r, k) in hot else (255, 230, 180, 40), width=max(2, int(c * (.045 if (r, k) in hot else .015))))
    for r in range(5):
        for k in range(5):
            n = grid[r][k]
            if not n or k in blur and (r, k) not in hot: continue
            s = int(c * (.94 if n in ('W', 'S') else .84) * pop.get((r, k), 1)); q = sym(n, max(4, s))
            if dim and (r, k) not in hot: q = Image.merge('RGBA', (*[ch.point(lambda v: int(v * (1 - dim))) for ch in q.split()[:3]], q.getchannel('A')))
            panel.alpha_composite(q, (max(0, int(pad + (k + .5) * c - q.width / 2)), max(0, int(pad + (r + .5) * c - q.height / 2))))
    for k in blur:  # a reel in motion: its symbols streaked downwards
        strip = Image.new('RGBA', (int(c), B)); off = blur[k]
        for j in range(-1, 6): q = sym((LOW + HIGH)[(j * 5 + k * 3) % 9], int(c * .84)); yy = int((j + off % 1) * c + pad + c / 2 - q.height / 2); strip.alpha_composite(q, (int((c - q.width) / 2), max(0, yy))) if yy < B - q.height and yy > -q.height else None
        a = cv2.blur(np.asarray(strip).astype(np.float32) * np.concatenate([np.repeat(np.asarray(strip)[..., 3:] / 255., 3, 2), np.ones((B, int(c), 1))], 2), (1, int(c * .55))); al = a[..., 3:]; a[..., :3] = a[..., :3] / np.maximum(al / 255, .004)
        st = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); mask = np.zeros((B, int(c)), np.uint8); mask[int(pad):int(B - pad)] = 255
        for r in range(5):
            if (r, k) in hot: mask[int(pad + r * c):int(pad + (r + 1) * c)] = 0
        st.putalpha(Image.fromarray((np.asarray(st.getchannel('A')).astype(np.uint16) * mask // 255).astype(np.uint8))); panel.alpha_composite(st, (int(pad + k * c), 0))
    im.alpha_composite(Image.new('RGBA', im.size)); sh = Image.new('L', im.size, 0); sh.paste(150, (x + 8, y + 14, min(im.width, x + B + 8), min(im.height, y + B + 14))); sh = sh.resize((im.width // 8, im.height // 8)).filter(ImageFilter.GaussianBlur(3)).resize(im.size); im.alpha_composite(Image.merge('RGBA', (*[Image.new('L', im.size, 0)] * 3, sh)))
    im.alpha_composite(panel, (x, y)); im.alpha_composite(frame(B), (x, y)); return lambda r, k: (x + pad + (k + .5) * c, y + pad + (r + .5) * c, c)
def stand(im, p, x, y):
    """places him, cutting whatever is past the edge, with a soft dark edge so he reads against the yard"""
    a = p.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .5)); L = Image.new('RGBA', im.size); L.paste(Image.merge('RGBA', (*[Image.new('L', p.size, 6)] * 3, a)), (int(x) + 8, int(y) + 8)); im.alpha_composite(L); L = Image.new('RGBA', im.size); L.paste(p, (int(x), int(y))); im.alpha_composite(L)
def spark(im, n, area, colour, seed, size=(6, 16), t=0.):
    g = np.zeros((im.height, im.width), np.float32); r = np.random.default_rng(seed); x0, y0, x1, y1 = area
    for _ in range(n):
        x, y, s, ph = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(*size), r.random(); a = .35 + .65 * max(0, math.sin(2 * math.pi * (t * 2 + ph))) ** 2
        for dx, dy in ((1, 0), (0, 1)): cv2.line(g, (int(x - dx * s), int(y - dy * s)), (int(x + dx * s), int(y + dy * s)), a, max(1, int(s * .16)), cv2.LINE_AA)
        cv2.circle(g, (int(x), int(y)), max(1, int(s * .3)), a, -1, cv2.LINE_AA)
    return light(im, np.clip(g + cv2.GaussianBlur(g, (0, 0), 4) * 1.4, 0, 1.2)[..., None] * np.array(colour, np.float32))

W, H = 1280, 800; X, Y, B = 520, 28, 744
def base(look, cx=880, cy=400, a=.5): im = yard(W, H, look); return light(im, glow(W, H, [(cx, cy, 330, a)], LOOK[look][1]) + rays(W, H, cx, cy, LOOK[look][1], a=a * .55))
def save(im, name): im.convert('RGB').resize((640, 400), Image.LANCZOS).save(f'assets/cards/{name}.jpg', quality=90); print(name, end=' ', flush=True)
def grid(**put):
    g = [r[:] for r in GRID]
    for k, v in put.items():
        for r, c in v: g[r][c] = k
    return g
def scene(look, put, clip, i, h=1240, x=-60, y=30, sparks=20, dim=.0, drop=False, seed=1):
    im = base(look); hot = [c for v in put.values() for c in v]; at = board(im, X, Y, B, grid(**put), hot, dim, {c: 1.14 for c in hot}); spots = [at(*c) for c in hot]; col = LOOK[look][1]
    im = light(im, glow(W, H, [(x_, y_, s * .62, .20) for x_, y_, s in spots], col))
    if drop:  # the light each wild falls in
        beam = np.zeros((H, W), np.float32)
        for x_, y_, s in spots: beam[int(Y + 26):int(y_ - s * .42), int(x_ - s * .30):int(x_ + s * .30)] = np.linspace(.05, .75, max(1, int(y_ - s * .42) - int(Y + 26)))[:, None]
        im = light(im, cv2.GaussianBlur(beam, (0, 0), 9)[..., None] * np.array((255, 190, 60), np.float32))
    for x_, y_, s in spots: im = spark(im, 5, (x_ - s * .5, y_ - s * .5, x_ + s * .5, y_ + s * .5), (255, 244, 190), int(x_ + y_), (8, 20))
    stand(im, pose(clip, i, h), x, y); return spark(im, sparks, (0, 0, W, H), col, seed)
def cards():
    three = [(1, 1), (2, 2), (3, 4)]
    save(scene('day', dict(S=[(1, 0), (2, 2), (3, 4)]), 'idle', 16, 1300, -70, -160, seed=1), 'feature-1')
    im = base('night', 860, 380, .8); 
    for x, c, s in ((745, (120, 210, 255), 380), (1080, (255, 180, 60), 380)): im = light(im, glow(W, H, [(x, 330, 170, .8)], c)); q = sym('S', s); im.alpha_composite(q, (int(x - q.width / 2), int(330 - q.height / 2)))
    stand(im, pose('M4', frames('M4') * .60, 1240), -110, -110); save(spark(im, 46, (0, 0, W, H), (190, 235, 255), 2), 'feature-2')
    im = base('fire', 850, 400, 1.0); im = light(im, glow(W, H, [(850, 400, 260, 1.)], (255, 170, 40))); q = sym('S', 740); im.alpha_composite(q, (int(850 - q.width / 2), int(400 - q.height / 2))); stand(im, pose('bigwin', frames('bigwin') * .25, 1190), -50, -110); save(spark(im, 60, (0, 0, W, H), (255, 220, 130), 3), 'feature-3')
    save(scene('day', dict(W=[(2, 1), (1, 2)]), 'M4', frames('M4') * .60, 1240, -60, -150, dim=.35, drop=True, seed=4), 'feature-4')
    save(scene('dusk', dict(W=[(2, 1), (1, 2), (2, 3)]), 'bonus', frames('bonus') * .6, 1480, -180, -340, dim=.35, drop=True, seed=5), 'feature-5')
    g = [['H1', 'H2', 'H4', 'H3', 'H1'], ['H3', 'W', 'H1', 'W', 'H4'], ['H1', 'H4', 'W', 'H1', 'H2'], ['H2', 'H1', 'H3', 'H4', 'H1'], ['H4', 'H3', 'H2', 'H1', 'H3']]; im = base('gold', a=1.); hot = [(1, 1), (2, 2), (1, 3)]; at = board(im, X, Y, B, g, hot, 0, {c: 1.14 for c in hot}); im = light(im, glow(W, H, [(*at(*c)[:2], 95, .2) for c in hot], (255, 200, 60)))
    stand(im, pose('bigwin', frames('bigwin') * .25, 1190), -50, -110); t = Image.open('assets/titles/feature-6.png').convert('RGBA'); save(spark(im, 80, (0, 0, W, H), (255, 236, 150), 6), 'feature-6')
    sticky = [(1, 2), (2, 1), (2, 3), (1, 4), (4, 2)]
    save(scene('gold', dict(W=sticky), 'bonus', frames('bonus') * .6, 1480, -180, -340, dim=.45, seed=7), 'feature-7')
    save(scene('night', dict(W=sticky + [(3, 4), (0, 3), (3, 2), (0, 1)]), 'M2', frames('M2') * .25, 1300, -40, -270, dim=.35, sparks=50, seed=8), 'feature-8')
    im = base('lime', 850, 400, .9); im = light(im, glow(W, H, [(850, 420, 230, 1.)], (200, 255, 110))); q = sym('H3', 640); im.alpha_composite(q, (int(860 - q.width / 2), int(470 - q.height / 2)))
    from make_titles import build, LIME
    m = build([('?', 330, LIME)], tilt=6); m = m.resize((int(m.width * 470 / m.height), 470), Image.LANCZOS); im = light(im, glow(W, H, [(860, 260, 150, .7)], (220, 255, 120))); im.alpha_composite(m, (int(860 - m.width / 2), 22)); stand(im, pose('tease', frames('tease') * .4, 1480), -190, -380); save(spark(im, 50, (0, 0, W, H), (225, 255, 170), 9), 'feature-9')
    import shutil; shutil.copy('assets/cards/feature-7.jpg', 'assets/cards/callout-1.jpg'); shutil.copy('assets/cards/feature-6.jpg', 'assets/cards/callout-2.jpg')
def encode(name, seq):
    w, h = 768, 480; p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {w}x{h} -r 24 -i - -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart assets/cards/{name}.mp4'.split(), stdin=subprocess.PIPE)
    seq = [np.asarray(f.convert('RGB').resize((w, h), Image.LANCZOS)) for f in seq]; n = 10  # the last frames melt into the first, so it loops without a jump
    for i in range(n): a = (i + 1) / (n + 1); seq[-n + i] = cv2.addWeighted(seq[-n + i], 1 - a, seq[0], a, 0)
    for f in seq: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); Image.fromarray(np.vstack([np.hstack([cv2.resize(seq[int(len(seq) * k / 12)], (384, 240)) for k in range(r * 4, r * 4 + 4)]) for r in range(3)])).save(f'/tmp/wh/{name}.jpg'); print(name, len(seq))
def film(name, look, clip, h, x, y, plan, total, g, boom=None, caption=None, shift=0):
    """plan = {frame: [cells that turn wild]}; between them the other reels spin. Wilds never leave: that is the feature"""
    out, hot, born = [], [], {}; col = LOOK[look][1]; n = frames(clip); back = base(look, a=.7); keys = sorted(plan)
    for f in range(total):
        im = back.copy()
        if f in plan: born.update({c: f for c in plan[f]})
        pop = {c: (lambda u: 1.12 + 1.0 * math.exp(-u * 5) * math.cos(u * 9) if u < 1.2 else 1.12)((f - b) / 24) for c, b in born.items()}; hot = list(born); grid_ = [r[:] for r in g]
        for r, k in hot: grid_[r][k] = 'W'
        spin = {}
        for a in keys[1:]:  # half a second of spin ahead of each new set
            for k in range(5):
                stop = a - 9 + k * 2
                if a - 24 <= f < stop: spin[k] = (f - a) * .37 + k * .3
        shake = lambda: 0 if not boom or not boom <= f < boom + 14 else int(rng.integers(-9, 10) * (1 - (f - boom) / 14)); dx, dy = shake(), shake()
        at = board(im, X + dx, Y + dy, B, grid_, hot, .25 if hot else 0, pop, blur=spin); im = light(im, glow(W, H, [(*at(*c)[:2], at(*c)[2] * (.62 + .25 * math.exp(-(f - born[c]) / 7)), .16 + .75 * math.exp(-(f - born[c]) / 5)) for c in hot] or [(0, 0, 9, 0)], col))
        for c in hot:
            u = (f - born[c]) / 24
            if u < .8:  # straw and sparks fly off as it lands
                r_ = np.random.default_rng(c[0] * 7 + c[1]); lay = np.array(im.convert('RGB')); cx, cy, s = at(*c)
                for _ in range(26): th, v = r_.uniform(0, 6.28), r_.uniform(.5, 2.1); px, py = cx + math.cos(th) * v * s * u * 1.6, cy + math.sin(th) * v * s * u * 1.6 + 260 * u * u; L = s * .13 * (1 - u); cv2.line(lay, (int(px), int(py)), (int(px + math.cos(th + u * 5) * L), int(py + math.sin(th + u * 5) * L)), (255, int(r_.integers(170, 235)), 70), 4, cv2.LINE_AA)
                im = Image.fromarray(lay).convert('RGBA')
        stand(im, pose(clip, min(n - 1, max(0, f + shift) % n if total > n + 30 else max(0, f + shift)), h), x, y)
        if caption and f >= caption[1]: u = (f - caption[1]) / 24; k = 1 - .35 * math.exp(-u * 6) * math.cos(u * 10); c = caption[0]; c = c.resize((int(c.width * k), int(c.height * k)), Image.BILINEAR); L = Image.new('RGBA', im.size); L.paste(c, (int(X + B / 2 - c.width / 2), int(Y + B - 100 - c.height / 2))); im.alpha_composite(L)
        out.append(spark(im, 22, (0, 0, W, H), col, 5, t=f / total))
    encode(name, out)
def films():
    from make_titles import build, FIRE
    film('intro-1', 'gold', 'M2', 1300, -22, -90, {33: [(2, 1), (0, 2), (3, 3)], 74: [(1, 4), (4, 2)], 108: [(0, 3), (3, 1)]}, 140, GRID, boom=33)
    top = [['H1', 'H2', 'H4', 'H3', 'H1'], ['H3', 'H1', 'H1', 'H2', 'H4'], ['H1', 'H4', 'H2', 'H1', 'H2'], ['H2', 'H1', 'H3', 'H4', 'H1'], ['H4', 'H3', 'H2', 'H1', 'H3']]
    c = build([('50,000x', 200, FIRE)], tilt=3); c = c.resize((700, int(c.height * 700 / c.width)), Image.LANCZOS)
    film('intro-2', 'fire', 'bigwin', 1190, -50, -110, {14: [(1, 1)], 26: [(2, 2)], 38: [(0, 3)]}, 100, top, boom=38, caption=(c, 48), shift=-24)
if __name__ == '__main__':
    todo = sys.argv[1:] or ['cards', 'films']
    if 'cards' in todo: cards()
    if 'films' in todo: films()
