"""Captain Squawk, Dec 2026 overhaul, from the game's own art and clips (no new art):
   ui/buy-coin.webp         the Buy coin: his treasure chest in a gold rim
   decor/card-*.webp        him on the bonus's start and total cards
   cards/intro-1, -2.mp4    the title films: Broadside (coins land, he lands, he grabs them all) and the 25,000x
   python3 source/tools/make_ui.py"""
import math, os, glob, subprocess, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/../..')
FONT = '/tmp/fxh/rye.ttf'  # @fontsource/rye latin 400, unpacked with fontTools (flavor=None)
W, H, FPS = 768, 480, 24
C, X, Y = 134, 14, 38
rgba = lambda im: np.asarray(im.convert('RGBA'))
@functools.lru_cache(None)
def sym(n): im = Image.open(f'assets/symbols/{n}.png').convert('RGBA'); return im.crop(im.getchannel('A').getbbox())
def art(n, s, turn=0):
    im = sym(n); k = s / max(im.size); im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS); return im.rotate(turn, Image.BICUBIC, expand=True) if turn else im
@functools.lru_cache(600)
def sprite(n, s, turn=0): return rgba(art(n, max(8, s), turn))
def clip(name, h, speed=1., t=None):
    """his clip as RGBA frames, h pixels high (the clip's canvas), or one frame at t seconds"""
    w = round(h * 900 / 1600 / 2) * 2; h = round(h / 2) * 2; vf = f'setpts=PTS/{speed},fps={FPS},scale={w}:{h}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', *(['-ss', str(t)] if t is not None else []), '-c:v', 'libvpx-vp9', '-i', f'assets/character/{name}.webm', '-vf', vf, *(['-frames:v', '1'] if t is not None else []), '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 4)
@functools.lru_cache(None)
def words(text, size, top=(255, 244, 178), low=(240, 150, 24)):
    f = ImageFont.truetype(FONT, size); b = f.getbbox(text); p = size // 4; w, h = b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p; at = (p - b[0], p - b[1])
    o = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(o); d.text((at[0], at[1] + size * .05), text, font=f, fill=(48, 18, 4), stroke_width=round(size * .12), stroke_fill=(48, 18, 4)); d.text(at, text, font=f, fill=(150, 78, 10), stroke_width=round(size * .05), stroke_fill=(150, 78, 10))
    m = Image.new('L', (w, h)); ImageDraw.Draw(m).text(at, text, font=f, fill=255); g = np.linspace(0, 1, h)[:, None, None]; col = np.array(top) * (1 - g) + np.array(low) * g; o.paste(Image.fromarray(np.repeat(col, w, 1).astype(np.uint8)), (0, 0), m); return rgba(o)
def over(a, q, x, y, k=1.):
    h, w = q.shape[:2]; x, y = int(round(x - w / 2)), int(round(y - h / 2)); x0, y0, x1, y1 = max(0, x), max(0, y), min(a.shape[1], x + w), min(a.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = q[y0 - y:y1 - y, x0 - x:x1 - x]; m = s[..., 3:].astype(np.float32) * (k / 255); a[y0:y1, x0:x1] = (a[y0:y1, x0:x1] * (1 - m) + s[..., :3] * m).astype(np.uint8)
def big(q, k): return cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
def glow(a, spots, colour):
    q = 4; g = np.zeros((H // q, W // q), np.float32); yy, xx = np.mgrid[0:H // q, 0:W // q].astype(np.float32)
    for x, y, r, k in spots: g += k * np.exp(-((xx - x / q) ** 2 + (yy - y / q) ** 2) / (2 * (r / q) ** 2))
    return cv2.add(a, np.clip(cv2.resize(np.clip(g, 0, 1.3), (W, H))[..., None] * np.array(colour, np.float32), 0, 255).astype(np.uint8))
at = lambda r, c: (X + (c + .5) * C, Y + (r + .5) * C)
def back(name):
    im = Image.open(f'assets/backgrounds/{name}.jpg').convert('RGB'); s = max(W / im.width, H / im.height) * 1.12; im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2)); a = np.array(im)[(im.height - H) // 2:, (im.width - W):][:H, :W].copy(); p = np.array(a)
    cv2.rectangle(p, (X - 6, Y - 6), (X + 4 * C + 6, Y + 3 * C + 6), (8, 26, 40), -1); a = cv2.addWeighted(p, .88, a, .12, 0)
    for r in range(3):
        for c in range(4): cv2.rectangle(a, (X + c * C + 4, Y + r * C + 4), (X + c * C + C - 5, Y + r * C + C - 5), (18, 52, 72), -1, cv2.LINE_AA)
    for w, col in ((10, (70, 26, 8)), (6, (206, 128, 38)), (2, (255, 220, 128))): cv2.rectangle(a, (X - 7, Y - 7), (X + 4 * C + 6, Y + 3 * C + 6), col, w, cv2.LINE_AA)
    return a
@functools.lru_cache(None)
def blurred(n): return cv2.GaussianBlur(cv2.copyMakeBorder(sprite(n, C - 22), 24, 24, 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)), (1, 0), sigmaX=.1, sigmaY=9)
def reels(a, old, new, f, stop, gone=()):
    view = a[Y:Y + 3 * C, X:X + 4 * C]; layer = np.array(a)
    for c in range(4):
        end = stop + c * 3
        if 0 <= f < end:
            off = f * .55 * C; strip = [new[r][c][0] for r in range(3)] + [['H1', 'L2', 'H3', 'L4', 'H2', 'L1'][(r + c) % 6] for r in range(6)]
            for k, n in enumerate(strip):
                y = (k * C + off) % (len(strip) * C) - C
                if y < 4 * C: over(layer, blurred(n), X + (c + .5) * C, Y + y + .5 * C)
        else:
            g = new if f >= end else old; b = -10 * math.exp(-(f - end) / 2.2) * math.cos((f - end) * 1.1) if 0 <= f - end < 12 else 0
            for r in range(3):
                n, v = g[r][c]; x, y = at(r, c); hid = .28 if (r, c) in gone else 1; over(layer, sprite(n, C - 22), x, y - b, hid)
                if v and hid == 1: over(layer, words(v, 34), x, y - b + 34)
    view[:] = layer[Y:Y + 3 * C, X:X + 4 * C]
def encode(name, seq):
    p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=640:400:flags=lanczos -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p -movflags +faststart assets/cards/{name}.mp4'.split(), stdin=subprocess.PIPE); n = 10
    for i in range(n): k = (i + 1) / (n + 1); seq[-n + i] = cv2.addWeighted(seq[-n + i], 1 - k, seq[0], k, 0)
    for f in seq: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); Image.fromarray(np.vstack([np.hstack([cv2.resize(seq[int(len(seq) * k / 12)], (384, 240)) for k in range(r * 4, r * 4 + 4)]) for r in range(3)])).save(f'/tmp/fxh/sq-{name}.jpg', quality=88); print(name, len(seq))
HIM = 645
def him(a, q): over(a, q, 652, H + 30 - q.shape[0] / 2)
def broadside():
    q = clip('bigwin', HIM, 1.25); n = min(len(q), 126); bg = back('base'); old = [[('H2', ''), ('L1', ''), ('H4', ''), ('L3', '')], [('L4', ''), ('H1', ''), ('L2', ''), ('H3', '')], [('H3', ''), ('L5', ''), ('H1', ''), ('L2', '')]]
    new = [[('C', '25x'), ('H1', ''), ('C', '50x'), ('H3', '')], [('H2', ''), ('C', '100x'), ('L2', ''), ('P', '')], [('C', '15x'), ('H4', ''), ('C', '250x'), ('L1', '')]]
    coins = [(r, c, v) for r in range(3) for c, (s, v) in enumerate(new[r]) if s == 'C']; coins.sort(key=lambda k: k[1]); px, py = at(1, 3); go = 40; seq = []; r = np.random.default_rng(3)
    for f in range(n):
        a = np.array(bg); fly = {(k[0], k[1]): (f - go - i * 4) / 11 for i, k in enumerate(coins)}; reels(a, old, new, f, 12, [k for k, u in fly.items() if u > 0]); landed = sum(u >= 1 for u in fly.values())
        if f > 24: a = glow(a, [(px, py, 70, .3 + .25 * math.sin(f * .5))], (255, 190, 60)); over(a, sprite('P', int((C - 14) * (1 + .13 * math.exp(-max(0, (f - go - 11) % 4) / 2) * (0 < landed < 5)))), px, py)
        for (rr, c, v) in coins:
            u = fly[(rr, c)]
            if 0 < u < 1: x, y = at(rr, c); e = u * u; over(a, sprite('C', int(104 * (1 - .45 * u)), int(u * 300) // 10 * 10), x + (px - x) * e, y + (py - y) * e - 90 * math.sin(math.pi * u))
        if landed:
            t = [15, 100 + 25, 390, 440][0]; total = sum(int(k[2][:-1]) for i, k in enumerate(coins) if fly[(k[0], k[1])] >= 1); s = 1 + .22 * math.exp(-((f - go - 11) % 4 if landed < 5 else f - go - 27) / 3); over(a, big(words(f'{total}x', 96), s), X + 2 * C, Y + 1.5 * C + 4)
        him(a, q[f]); seq.append(a)
    encode('intro-1', seq)
def top():
    q = clip('win', HIM, 1.15); n = min(len(q), 130); bg = back('bonus'); g = [[('H1', ''), ('C', '100x'), ('H1', ''), ('P', '')], [('C', '500x'), ('W', ''), ('H2', ''), ('C', '250x')], [('H1', ''), ('C', '50x'), ('W', ''), ('H1', '')]]; seq = []; rn = np.random.default_rng(4); drops = [(rn.uniform(0, 560), rn.uniform(0, 1), rn.uniform(.5, 1.1), int(rn.uniform(26, 58)), int(rn.uniform(0, 36)) * 10) for _ in range(26)]; t = words('25,000x', 128); slam = 26
    for f in range(n):
        a = np.array(bg); reels(a, g, g, f + 99, -20)
        if f >= slam:
            u = (f - slam) / FPS; a = cv2.addWeighted(a, 1 - .62 * min(1, u * 4), np.zeros_like(a), 0, 0); a = glow(a, [(X + 2 * C, Y + 1.5 * C, 150, .22 + .75 * math.exp(-u * 6))], (255, 185, 60))
            for x, ph, v, s, turn in drops: over(a, sprite('C', s, (turn + int(u * 120) * 2) // 20 * 20 % 360), x, ((ph + v * u) % 1) * 560 - 40, min(1, u * 4))
            over(a, big(t, (505 / t.shape[1]) * (1 + .5 * math.exp(-u * 7) * math.cos(u * 12) + .015 * math.sin(u * 9))), X + 2 * C, Y + 1.5 * C)
        him(a, q[f]); seq.append(a)
    encode('intro-2', seq)
def coin():
    S = 720; c = S / 2; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); r = np.hypot(xx - c, yy - c) / c; th = np.arctan2(yy - c, xx - c); a = np.zeros((S, S, 4), np.float32)
    def ring(r0, r1, col): m = np.clip((r - r0) * c, 0, 1) * np.clip((r1 - r) * c, 0, 1); a[..., :3] = a[..., :3] * (1 - m[..., None]) + col * m[..., None]; a[..., 3] = np.maximum(a[..., 3], m * 255)
    sh = (.5 + .5 * np.cos(th + 2.2))[..., None]; A = lambda *k: np.array(k, np.float32)
    ring(-1, .985, A(52, 20, 6)); ring(.80, .955, A(150, 84, 18) * (1 - sh) + A(255, 226, 120) * sh); ring(.835, .90, A(255, 214, 96) * (1 - sh) + A(168, 96, 24) * sh); ring(-1, .80, A(6, 44, 62) + np.clip(1.05 - r * 1.05, 0, 1)[..., None] * A(40, 170, 180))
    d = np.clip(a, 0, 255).astype(np.uint8).copy()
    for k in range(12): x, y = c + math.cos(k * math.pi / 6) * c * .878, c + math.sin(k * math.pi / 6) * c * .878; cv2.circle(d, (int(x), int(y)), 17, (90, 40, 10, 255), -1, cv2.LINE_AA); cv2.circle(d, (int(x), int(y)), 13, (255, 238, 170, 255), -1, cv2.LINE_AA)
    im = Image.fromarray(d); q = art('S', 520); s = Image.new('RGBA', im.size); p = (int(c - q.width / 2), int(c - q.height / 2 - 46)); s.paste((4, 10, 16, 190), p, q.getchannel('A')); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(12)), (0, 12)); im.alpha_composite(q, p); os.makedirs('assets/ui', exist_ok=True); im.resize((300, 300), Image.LANCZOS).save('assets/ui/buy-coin.webp', quality=92)
def cards():
    for name, c, t in (('start', 'win', 2.2), ('end', 'bigwin', 2.5)):
        im = Image.fromarray(clip(c, 1600, t=t)[0]); im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 40)).getbbox()); im = im.resize((round(im.width * 1000 / im.height), 1000), Image.LANCZOS); im.save(f'assets/decor/card-{name}.webp', quality=88); print(name, im.size)
if __name__ == '__main__': coin(); cards(); broadside(); top()
