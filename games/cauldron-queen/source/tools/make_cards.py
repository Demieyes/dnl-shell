"""The bonus menu's nine pictures and the two intro cards, put together from the game's own art. She stands right, facing in.
   python3 source/tools/make_cards.py"""
import os, sys, math, shutil, subprocess, functools, numpy as np, cv2
from PIL import Image, ImageFilter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); sys.path.insert(0, 'source/tools')
from make_titles import build, fit, box, PINK, GOLD, GREEN, VIOLET, SLIME
W, H = 1280, 800
@functools.lru_cache(None)
def art(n, s, turn=0):
    q = fit(box(Image.open(f'assets/effects/{n}.webp' if os.path.exists(f'assets/effects/{n}.webp') else f'assets/symbols/{n}.png').convert('RGBA')), s, s); return q.rotate(turn, resample=Image.BICUBIC, expand=True) if turn else q
def pose(clip, t, h):
    """her at second t of a clip, cut out"""
    f = f'/tmp/cq_pose_{clip}.png'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-c:v', 'libvpx-vp9', '-ss', str(t), '-i', f'assets/character/{clip}.webm', '-frames:v', '1', '-pix_fmt', 'rgba', f], check=True)
    q = box(Image.open(f).convert('RGBA')); return q.resize((round(q.width * h / q.height), h), Image.LANCZOS)
def light(im, spots, colour):
    q = 4; g = np.zeros((H // q, W // q), np.float32); yy, xx = np.mgrid[0:H // q, 0:W // q].astype(np.float32)
    for x, y, r, a in spots: g += a * np.exp(-((xx - x / q) ** 2 + (yy - y / q) ** 2) / (2 * (r / q) ** 2))
    return Image.fromarray(np.clip(np.asarray(im.convert('RGB')).astype(np.float32) + cv2.resize(np.clip(g, 0, 1.4), (W, H))[..., None] * np.array(colour, np.float32), 0, 255).astype(np.uint8)).convert('RGBA')
def rays(im, cx, cy, colour, a, n=13):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot(xx - cx, yy - cy) / W; k = np.clip(np.cos(np.arctan2(yy - cy, xx - cx) * n), 0, 1) ** 1.5 * np.exp(-r * 1.7) * a
    return Image.fromarray(np.clip(np.asarray(im.convert('RGB')).astype(np.float32) + k[..., None] * np.array(colour, np.float32), 0, 255).astype(np.uint8)).convert('RGBA')
def scene(name, tint, colour, cx=430, cy=390, a=.6):
    im = Image.open(f'source/backgrounds/{name}.png').convert('RGB'); k = max(W / im.width, H / im.height); im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS); im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(5))
    v = np.asarray(im).astype(np.float32) * np.array(tint, np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v *= (1.0 - .5 * (((xx / W - .5) * 1.5) ** 2 + ((yy / H - .5) * 1.3) ** 2))[..., None]
    im = Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).convert('RGBA'); return rays(light(im, [(cx, cy, 300, a)], colour), cx, cy, colour, a * .6)
def put(im, q, x, y, shade=.6):
    """centred at x, y, cut at the edges, with a soft shadow so it stands off the picture"""
    x, y = int(x - q.width / 2), int(y - q.height / 2); L = Image.new('RGBA', im.size); s = q.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * shade)); L.paste(Image.merge('RGBA', (*[Image.new('L', q.size, v) for v in (16, 2, 22)], s)), (x + 6, y + 14)); im.alpha_composite(L); L = Image.new('RGBA', im.size); L.paste(q, (x, y)); im.alpha_composite(L)
def sparks(im, n, colour, seed, area=(0, 0, W, H)):
    g = np.zeros((H, W), np.float32); r = np.random.default_rng(seed)
    for _ in range(n):
        x, y, s, a = r.uniform(area[0], area[2]), r.uniform(area[1], area[3]), r.uniform(6, 19), r.uniform(.4, 1)
        for dx, dy in ((1, 0), (0, 1)): cv2.line(g, (int(x - dx * s), int(y - dy * s)), (int(x + dx * s), int(y + dy * s)), a, max(1, int(s * .16)), cv2.LINE_AA)
        cv2.circle(g, (int(x), int(y)), max(1, int(s * .3)), a, -1, cv2.LINE_AA)
    k = np.clip(g + cv2.GaussianBlur(g, (0, 0), 4) * 1.4, 0, 1.2); return Image.fromarray(np.clip(np.asarray(im.convert('RGB')).astype(np.float32) + k[..., None] * np.array(colour, np.float32), 0, 255).astype(np.uint8)).convert('RGBA')
def save(im, n): im.convert('RGB').resize((640, 400), Image.LANCZOS).save(f'assets/cards/{n}.jpg', quality=90); print(n, end=' ', flush=True)
her = lambda im, clip, t, h=880, x=1010, y=None: put(im, pose(clip, t, h), x, y or 60 + h / 2)
DAY, NIGHT, P, G, V, Y = (1, .9, 1), (.75, .75, .95), (255, 90, 200), (150, 255, 70), (170, 110, 255), (255, 190, 70)

def cards():
    im = scene('midnight', (.55, .6, 1.15), (120, 150, 255)); [put(im, art('S', s, r), x, y) for x, y, s, r in ((190, 470, 330, 10), (690, 470, 330, -10), (440, 380, 440, 0))]; her(im, 'idle', .6); save(sparks(im, 40, (200, 215, 255), 1), 'feature-1')
    im = scene('midnight', NIGHT, G, a=.8); im = light(im, [(260, 400, 190, .7)], G); im = light(im, [(630, 400, 190, .8)], P); put(im, art('S', 430, 7), 250, 400); put(im, art('S', 430, -7), 640, 400); her(im, 'bonus', 2.0); save(sparks(im, 46, (215, 255, 170), 2), 'feature-2')
    im = scene('shop', DAY, P, a=1.); im = light(im, [(430, 400, 260, .9)], Y); put(im, art('S', 690), 430, 400); her(im, 'bigwin', 1.4); save(sparks(im, 60, (255, 225, 150), 3), 'feature-3')
    im = scene('shop', DAY, P, a=.7); [put(im, art(n, 400, r), x, y) for n, x, y, r in (('M1', 250, 410, 9), ('M5', 620, 400, -7))]; her(im, 'M4', 1.2, x=1040); save(sparks(im, 34, (255, 200, 240), 4), 'feature-4')
    im = scene('midnight', NIGHT, G, a=1.); [put(im, art(n, s, r), x, y) for n, x, y, r, s in (('M2', 150, 250, 14, 300), ('M3', 720, 250, -14, 300), ('M4', 215, 575, 8, 320), ('M5', 660, 575, -8, 320), ('M1', 435, 400, 0, 380))]; her(im, 'M1', 1.1, h=900, x=1030); save(sparks(im, 60, (215, 255, 150), 5), 'feature-5')
    im = scene('shop', (1.1, .85, .6), Y, a=1.2); [put(im, art(n, 270, r), x, y) for n, x, y, r in (('H4', 150, 210, 12), ('H1', 700, 210, -12), ('H2', 430, 180, 0), ('W', 170, 650, 8), ('W', 690, 650, -8))]; put(im, fit(build([('50,000x', 200, GOLD)], seed=30), 800, 270), 430, 420); her(im, 'bigwin', 1.4, x=1040); save(sparks(im, 80, (255, 236, 150), 6), 'feature-6')
    im = scene('shop', DAY, P, a=.7); [put(im, art(n, s, r), x, y) for n, x, y, s, r in (('M2', 170, 430, 330, 13), ('M3', 690, 430, 330, -13), ('M1', 430, 380, 430, 0))]; her(im, 'idle', .6); save(sparks(im, 36, (255, 205, 245), 7), 'feature-7')
    im = scene('midnight', NIGHT, G, a=.9); put(im, art('H3', 600), 420, 450); put(im, art('frog0', 260, 18), 170, 200); put(im, art('frog1', 250, -16), 690, 210); her(im, 'M4', .6, x=1040); save(sparks(im, 60, (215, 255, 160), 8), 'feature-8')
    im = scene('shop', (.8, .7, 1.15), V, a=1.); put(im, art('H3', 590), 420, 520); q = build([('?', 330, VIOLET)], seed=31, tilt=6); im = light(im, [(420, 250, 150, .7)], V); put(im, fit(q, 500, 430), 420, 245); her(im, 'tease', 1.5); save(sparks(im, 50, (225, 195, 255), 9), 'feature-9')
    for a, b in ((7, 1), (6, 2)): shutil.copy(f'assets/cards/feature-{a}.jpg', f'assets/cards/callout-{b}.jpg')
if __name__ == '__main__': cards()
