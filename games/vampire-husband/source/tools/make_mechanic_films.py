"""Vampire Husband title films that show the features working, drawn in code from the game's own art (Dylan, Dec 2026:
"the videos don't show anything"). 768x480, 24 fps; each one ends where it began, so it loops with no cut.

  intro-1.mp4  Bat Attack: a wild bat hops from reel 5 to reel 1, one reel per spin, while the other reels spin and land.
  intro-2.mp4  Max Husband: the reels spin and stop one by one on high symbols and four reels of wild bats, then the
               MAX WIN banner bursts in with gold coins.

Usage: python3 make_mechanic_films.py <game assets dir> <out dir>"""
import sys, os, math, subprocess, tempfile, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

A, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 768, 480, 24
SS = 2  # drawn at twice the size, then scaled down
COLS, ROWS = 5, 4

def load(p):
    return Image.open(os.path.join(A, p)).convert('RGBA')

bg = load('backgrounds/base.jpg')
frame = load('frame/reels.png')
poster = load('character/poster.png')
maxban = load('banners/max.png')
SYM = {k: load(f'symbols/{k}.png') for k in ['L1', 'L2', 'L3', 'L4', 'L5', 'H1', 'H2', 'H3', 'H4', 'W', 'S']}
LOWS, HIGHS = ['L1', 'L2', 'L3', 'L4', 'L5'], ['H1', 'H2', 'H3', 'H4']

# layout (at SS): zoomed in on the reels, so the symbols still read in a film about 130 px wide on a phone
win = [124, 232, 1153, 952]
fs = 0.96 * H * SS / (win[3] - win[1]); FH = int(frame.height * fs); FW = int(frame.width * fs)
FX = int((W * SS - (win[2] + win[0]) * fs) / 2); FY = int((H * SS - (win[3] + win[1]) * fs) / 2)
GX, GY = FX + win[0] * fs, FY + win[1] * fs
CW, CH = (win[2] - win[0]) * fs / COLS, (win[3] - win[1]) * fs / ROWS
SYM_PX = int(min(CW, CH) * 0.88)

bgc = bg.resize((int(bg.width * H * SS / bg.height), H * SS)).crop((0, 0, W * SS, H * SS))
ph = int(H * SS * 1.02); pw = int(poster.width * ph / poster.height)
hero = poster.resize((pw, ph))
frame_s = frame.resize((FW, FH))
sym_cache = {k: v.resize((SYM_PX, SYM_PX), Image.LANCZOS) for k, v in SYM.items()}

def plate(key):
    """the game's plates: gold-rimmed for the highs, silver-rimmed velvet for the lows"""
    if key in HIGHS: fill, rim, glow = (42, 15, 30), (242, 181, 58), (138, 16, 48)
    elif key in LOWS: fill, rim, glow = (28, 18, 48), (185, 179, 204), (71, 48, 110)
    else: return None
    s = int(min(CW, CH) * 0.95 * 0.88)
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.18), fill=fill + (235,), outline=rim, width=max(2, int(s * 0.045)))
    m = int(s * 0.07); d.rounded_rectangle([m, m, s - 1 - m, s - 1 - m], radius=int(s * 0.13), fill=glow + (60,))
    return im

plates = {k: plate(k) for k in SYM}

def cell_xy(c, r):
    return GX + c * CW + CW / 2, GY + r * CH + CH / 2

def paste_c(dst, im, x, y, alpha=1.0, scale=1.0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 1.0:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    dst.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

def draw_symbol(dst, key, x, y, scale=1.0, glow=0.0):
    if plates.get(key) is not None: paste_c(dst, plates[key], x, y, scale=scale)
    if glow > 0:
        g = sym_cache[key].getchannel('A').filter(ImageFilter.GaussianBlur(10))
        gi = Image.new('RGBA', g.size, (255, 214, 90, 0)); gi.putalpha(g.point(lambda v: int(v * glow)))
        paste_c(dst, gi, x, y, scale=scale * 1.15)
    paste_c(dst, sym_cache[key], x, y, scale=scale)

def reel_strip(seed, n=24):
    rng = random.Random(seed)
    return [rng.choice(LOWS * 2 + HIGHS) for _ in range(n)]

def draw_reel_spin(dst, c, offset, strip):
    """a spinning reel: the strip scrolled by offset (in cells), smeared downward"""
    layer = Image.new('RGBA', (int(CW), int(CH * ROWS)), (0, 0, 0, 0))
    base = int(math.floor(offset)); frac = offset - base
    for i in range(-1, ROWS + 1):
        k = strip[(base - i) % len(strip)]
        y = (i + frac) * CH + CH / 2
        tmp = Image.new('RGBA', layer.size, (0, 0, 0, 0))
        draw_symbol(tmp, k, CW / 2, y)
        layer.alpha_composite(tmp)
    arr = np.array(layer)
    arr = cv2.blur(arr, (1, int(CH * 0.45)))
    dst.alpha_composite(Image.fromarray(arr), (int(GX + c * CW), int(GY)))

def base_scene():
    im = bgc.copy()
    dark = Image.new('RGBA', im.size, (10, 4, 20, 70)); im.alpha_composite(dark)
    # the reel window's dark backing, as in the game
    ImageDraw.Draw(im).rectangle([GX, GY, GX + CW * COLS, GY + CH * ROWS], fill=(18, 8, 28, 235))
    return im

def finish(im, hero_dx=0):
    im.alpha_composite(frame_s, (FX, FY))
    return im

def board_clip():
    """a mask so spinning symbols stay inside the reel window"""
    m = Image.new('L', (W * SS, H * SS), 0)
    ImageDraw.Draw(m).rectangle([GX, GY, GX + CW * COLS, GY + CH * ROWS], fill=255)
    return m

CLIP = board_clip()

def compose(grid_draw):
    im = base_scene()
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    grid_draw(layer)
    a = layer.getchannel('A'); layer.putalpha(Image.fromarray(np.minimum(np.array(a), np.array(CLIP))))
    im.alpha_composite(layer)
    return im

def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

def out_frame(im, tmp, f):
    im.convert('RGB').resize((W, H), Image.LANCZOS).save(f'{tmp}/{f:03d}.png')

def encode(tmp, dst):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%03d.png', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], check=True)

def bat_attack(dst):
    """a wild bat hops from reel 5 to reel 1; between hops the other reels spin and land"""
    rng = random.Random(4)
    grids = [[[rng.choice(LOWS * 2 + HIGHS) for _ in range(ROWS)] for _ in range(COLS)] for _ in range(6)]
    strips = [reel_strip(10 + c) for c in range(COLS)]
    BAT_ROW = 1
    HOP = 30  # frames per hop: spin 16, land 4, hop 10
    N = 18 + 4 * HOP + 26  # rest, four hops, then the bat flies off and the start fades back in
    tmp = tempfile.mkdtemp()
    start = None
    for f in range(N):
        def draw(layer, f=f):
            if f < 18:
                g, batc, spin, hopt = grids[0], 4, -1, 0
            elif f < 18 + 4 * HOP:
                k = (f - 18) // HOP; t = (f - 18) % HOP
                g = grids[k] if t < 16 else grids[k + 1]
                batc = 4 - k
                spin = t if t < 16 else -1
                hopt = (t - 20) / 10 if t >= 20 else 0
                land = (t - 16) / 4 if 16 <= t < 20 else None
            else:
                g, batc, spin, hopt = grids[4], 0, -1, 0
            for c in range(COLS):
                if spin >= 0 and c != batc:
                    # spin, settling over the last frames
                    draw_reel_spin(layer, c, spin * 0.9 + c * 3.1, strips[c])
                    continue
                for r in range(ROWS):
                    # the bat's own cell stays empty while it sits there; once it jumps, the symbol under it shows
                    if c == batc and r == BAT_ROW and not hopt > 0: continue
                    x, y = cell_xy(c, r)
                    bounce = 0
                    if f >= 18 and f < 18 + 4 * HOP:
                        t = (f - 18) % HOP
                        if 16 <= t < 20 and c != batc: bounce = math.sin((t - 16) / 4 * math.pi) * CH * 0.08
                    draw_symbol(layer, g[c][r], x, y + bounce)
            # the bat: hops along an arc to the next reel, glowing
            if f < 18 + 4 * HOP:
                x0, y0 = cell_xy(batc, BAT_ROW)
                if hopt > 0:
                    x1, y1 = cell_xy(batc - 1, BAT_ROW); e = ease(hopt)
                    x = x0 + (x1 - x0) * e; y = y0 - math.sin(e * math.pi) * CH * 0.7
                    draw_symbol(layer, 'W', x, y, scale=1.0 + 0.18 * math.sin(e * math.pi), glow=0.9)
                else:
                    draw_symbol(layer, 'W', x0, y0, glow=0.45 + 0.35 * math.sin(f / 4))
            else:
                t = (f - 18 - 4 * HOP) / 10
                x0, y0 = cell_xy(0, BAT_ROW)
                if t < 1:
                    draw_symbol(layer, 'W', x0 - CW * 1.4 * ease(t), y0 - CH * 0.8 * ease(t), scale=1.0 - 0.3 * t, glow=0.9)
        im = finish(compose(draw))
        if f == 0: start = im.copy()
        # last 12 frames: cross-fade back to the first frame
        if f >= N - 12:
            a = (f - (N - 12) + 1) / 12
            im = Image.blend(im, start, a)
        out_frame(im, tmp, f)
    encode(tmp, dst)

def max_husband(dst):
    """the reels spin, stop one by one on high symbols and four reels of wild bats; MAX WIN bursts in with coins"""
    rng = random.Random(6)
    idle = [[rng.choice(LOWS * 2 + HIGHS) for _ in range(ROWS)] for _ in range(COLS)]
    final = [[HIGHS[r % 4] for r in range(ROWS)]] + [['W'] * ROWS for _ in range(4)]
    strips = [reel_strip(30 + c) for c in range(COLS)]
    STOP = [26, 34, 42, 50, 58]  # the frame each reel lands
    N = 132
    coins = [(rng.uniform(0, W * SS), rng.uniform(-H * SS, 0), rng.uniform(5, 11) * SS, rng.uniform(0, 6.28)) for _ in range(40)]
    tmp = tempfile.mkdtemp(); start = None
    for f in range(N):
        def draw(layer, f=f):
            for c in range(COLS):
                if 8 <= f < STOP[c]:
                    draw_reel_spin(layer, c, (f - 8) * 0.95 + c * 2.3, strips[c]); continue
                g = idle if f < 8 else final
                for r in range(ROWS):
                    x, y = cell_xy(c, r)
                    bounce = 0
                    if STOP[c] <= f < STOP[c] + 5: bounce = math.sin((f - STOP[c]) / 5 * math.pi) * CH * 0.1
                    glow = 0.0
                    if f >= 64 and g[c][r] == 'W': glow = 0.5 + 0.4 * math.sin((f - 64) / 3 + c)
                    draw_symbol(layer, g[c][r], x, y + bounce, glow=glow)
        im = finish(compose(draw))
        if f == 0: start = im.copy()
        if f >= 64:
            # the banner bursts in and breathes, with gold coins falling
            t = (f - 64) / 10
            s = (0.4 + 0.75 * ease(t)) if t < 1 else 1.15 + 0.03 * math.sin((f - 74) / 4)
            dim = Image.new('RGBA', im.size, (8, 2, 14, int(110 * min(1, t)))); im.alpha_composite(dim)
            bw = int(W * SS * 0.8 * s); bh = int(bw * maxban.height / maxban.width)
            paste_c(im, maxban.resize((bw, bh), Image.LANCZOS), W * SS / 2, H * SS * 0.5)
            d = ImageDraw.Draw(im)
            for (cx, cy, rr, ph0) in coins:
                y = cy + (f - 64) * 7 * SS
                yy = y % (H * SS * 1.3) - H * SS * 0.15
                w = abs(math.cos(ph0 + f / 3)) * rr
                d.ellipse([cx - w, yy - rr, cx + w, yy + rr], fill=(255, 205, 60, 255), outline=(170, 110, 20, 255), width=SS)
        if f >= N - 14:
            a = (f - (N - 14) + 1) / 14
            im = Image.blend(im, start, a)
        out_frame(im, tmp, f)
    encode(tmp, dst)

bat_attack(os.path.join(OUT, 'intro-1.mp4'))
max_husband(os.path.join(OUT, 'intro-2.mp4'))
print('ok')
