"""The six buy-menu pictures, 640 x 400, from the game's own finished pieces (free). Each shows what its option does, and none
repeats (harsh review, 25 Dec 2026: four of six were the same truck, cut off). The menu shows a wide band out of the middle, so
what matters keeps between y 70 and 330.     RYE=<Rye font> python3 source/tools/make_cards.py   (the last step)"""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A, RYE, K = 'assets/', os.environ.get('RYE', '/tmp/fxh/rye.ttf'), 2; W, H = 640 * K, 400 * K
rgba = lambda p: Image.open(A + p).convert('RGBA')
def fit(q, h): return q.resize((round(q.width * h * K / q.height), round(h * K)), Image.LANCZOS)
def scene(n, dark=0, warm=(255, 150, 40), ray=(640 * K // 2, 200 * K), rays=.34):
    im = np.array(Image.open(f'{A}decor/road-{n}.jpg').convert('RGB').resize((1536 * K // 2, 1024 * K // 2), Image.LANCZOS)); y0 = 519 * K // 2 - 205 * K; x0 = (im.shape[1] - W) // 2
    im = im[y0:y0 + H, max(0, x0):max(0, x0) + W].astype(np.float32); im = cv2.resize(im, (W, H)); im = cv2.GaussianBlur(im, (0, 0), 2.2 * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); a = np.arctan2(yy - ray[1], xx - ray[0]); d = np.hypot(xx - ray[0], yy - ray[1]) / W
    beam = np.clip(np.sin(a * 11) * 4 + .4, 0, 1) * np.clip(1 - d * 1.15, 0, 1) * rays; glow = np.clip(1 - d * 2.3, 0, 1) ** 1.6 * .75
    im = im * (1 - dark); im = im + (255 - im) * (beam + glow)[..., None] * np.array(warm, np.float32) / 255; im *= (1 - .5 * np.clip(np.hypot((xx / W - .5) * 1.15, (yy / H - .5) * 1.05) - .38, 0, 1) * 1.6)[..., None]
    return Image.fromarray(im.clip(0, 255).astype(np.uint8)).convert('RGBA')
def put(im, q, x, y, h, turn=0, glow=None):
    q = fit(q, h); q = q.rotate(turn, Image.BICUBIC, expand=True) if turn else q; at = (round(x * K - q.width / 2), round(y * K - q.height / 2)); pad = 60 * K; big = Image.new('L', (q.width + 2 * pad, q.height + 2 * pad)); big.paste(q.getchannel('A'), (pad, pad))
    def lay(m, col, dx, dy): o = Image.new('RGBA', im.size); c = Image.new('RGBA', m.size, col); c.putalpha(m); o.paste(c, (at[0] - pad + dx, at[1] - pad + dy), c); im.alpha_composite(o)
    if glow: lay(big.filter(ImageFilter.GaussianBlur(17 * K)).point(lambda v: min(255, int(v * 1.25))), glow, 0, 0)
    lay(big.filter(ImageFilter.GaussianBlur(6 * K)).point(lambda v: int(v * .72)), (6, 4, 14), 5 * K, 11 * K)
    o = Image.new('RGBA', im.size); o.paste(q, at, q); im.alpha_composite(o)
def text(im, t, x, y, px, top=(255, 246, 180), low=(255, 140, 24), edge=(60, 14, 4)):
    f = ImageFont.truetype(RYE, px * K); s = px * K // 8; b = f.getbbox(t, stroke_width=s); w, h = b[2] - b[0], b[3] - b[1]; o = Image.new('RGBA', (w + 8 * s, h + 8 * s)); d = ImageDraw.Draw(o); p = (4 * s - b[0], 4 * s - b[1])
    d.text((p[0], p[1] + s * .7), t, font=f, fill=(*edge, 255), stroke_width=s, stroke_fill=(*edge, 255)); d.text(p, t, font=f, fill=(*edge, 255), stroke_width=s, stroke_fill=(*edge, 255)); m = Image.new('L', o.size); ImageDraw.Draw(m).text(p, t, font=f, fill=255)
    g = np.linspace(0, 1, o.height)[:, None, None]; g = np.clip((g - .22) / .56, 0, 1); c = np.repeat((np.array(top) * (1 - g) + np.array(low) * g).astype(np.uint8), o.width, 1); o.paste(Image.fromarray(c, 'RGB'), (0, 0), m); im.alpha_composite(o, (round(x * K - o.width / 2), round(y * K - o.height / 2)))
def streaks(im, at, n=70, col=(255, 240, 205), seed=3):
    r = np.random.RandomState(seed); o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o)
    for _ in range(n): a = r.uniform(0, 2 * math.pi); p, l = r.uniform(.2, .55) * W, r.uniform(.06, .28) * W; w = r.uniform(1, 4.5) * K; c, s = math.cos(a), math.sin(a); d.polygon([(at[0] * K + c * p, at[1] * K + s * p), (at[0] * K + c * (p + l) - s * w, at[1] * K + s * (p + l) + c * w), (at[0] * K + c * (p + l) + s * w, at[1] * K + s * (p + l) - c * w)], fill=(*col, int(r.uniform(90, 210))))
    im.alpha_composite(o.filter(ImageFilter.GaussianBlur(.8 * K)))
def rings(im, x, y, side, col):
    o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o)
    for i, r in enumerate((95, 130, 166)): d.arc((x * K - r * K, y * K - r * K, x * K + r * K, y * K + r * K), 180 - 34 if side < 0 else -34, 180 + 34 if side < 0 else 34, fill=(*col, 235 - 55 * i), width=(13 - 2 * i) * K)
    im.alpha_composite(o.filter(ImageFilter.GaussianBlur(5 * K))); im.alpha_composite(o)
def crown(h=300):
    s = 4; o = Image.new('RGBA', (400 * s, 260 * s)); d = ImageDraw.Draw(o); P = [(30, 220), (12, 62), (110, 132), (200, 20), (290, 132), (388, 62), (370, 220)]; d.polygon([(x * s, y * s) for x, y in P], fill=(255, 196, 40, 255)); m = o.getchannel('A')
    g = np.linspace(0, 1, o.height)[:, None, None]; c = np.repeat((np.array((255, 240, 140)) * (1 - g) + np.array((228, 126, 10)) * g).astype(np.uint8), o.width, 1); o.paste(Image.fromarray(c, 'RGB'), (0, 0), m); d.line([(x * s, y * s) for x, y in P + P[:2]], fill=(66, 24, 4, 255), width=13 * s, joint='curve')
    d.rounded_rectangle((26 * s, 186 * s, 374 * s, 236 * s), 14 * s, fill=(240, 160, 26, 255), outline=(66, 24, 4, 255), width=11 * s)
    for x, y, r, k in ((12, 58, 19, (230, 30, 40)), (200, 22, 24, (60, 150, 255)), (388, 58, 19, (230, 30, 40)), (90, 211, 15, (60, 150, 255)), (200, 211, 18, (230, 30, 40)), (310, 211, 15, (60, 150, 255))): x = min(max(x, 24), 376); y = max(y, 26); d.ellipse(((x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s), fill=(*k, 255), outline=(66, 24, 4, 255), width=8 * s); d.ellipse(((x - r * .5) * s, (y - r * .6) * s, (x - r * .05) * s, (y - r * .15) * s), fill=(255, 255, 255, 220))
    return o.resize((400, 260), Image.LANCZOS)
S = lambda n: rgba(f'symbols/{n}.png')
truck = rgba('decor/cab-solo.webp')
def save(im, n): im.convert('RGB').resize((640, 400), Image.LANCZOS).save(f'{A}cards/{n}.jpg', quality=92); print(n)
# CB Radio: the call comes over the air, and the motel signs answer three times as often
im = scene('day', .12, ray=(W // 2, 200 * K)); rings(im, 320, 205, -1, (190, 255, 110)); rings(im, 320, 205, 1, (190, 255, 110)); put(im, S('S'), 92, 205, 150, 8, (255, 170, 60)); put(im, S('S'), 548, 205, 150, -6, (255, 170, 60)); put(im, S('L3'), 320, 205, 290, 6, (170, 255, 90)); save(im, 'feature-1')
# Loaded Up: at least two loaded wilds
im = scene('day', .3, (255, 190, 70)); put(im, S('W'), 128, 214, 200, 9, (255, 180, 50)); put(im, S('W'), 512, 214, 200, -9, (255, 180, 50)); put(im, S('W'), 320, 200, 268, 0, (255, 214, 90)); text(im, 'x10', 134, 262, 62); text(im, 'x50', 506, 262, 62); text(im, 'x25', 320, 268, 84); save(im, 'feature-4')
# Pedal Down: flat out
im = scene('night', .35, (255, 70, 30), (int(W * .46), 200 * K), .5); streaks(im, (300, 200), 90); put(im, S('H3'), 236, 205, 330, 14, (255, 96, 20)); put(im, S('H4'), 492, 208, 268, -9, (210, 60, 255)); save(im, 'feature-5')
# Night Haul: the motel sign under the moon, the truck's lamps on the road
im = scene('night', 0, (120, 170, 255), (int(W * .5), 150 * K), .22); put(im, truck, 462, 232, 222, 0, (120, 150, 255)); put(im, S('S'), 170, 200, 300, 4, (255, 180, 70)); save(im, 'feature-7')
# Long Haul: one Big Rig from the first spin
im = scene('night', .2, (90, 170, 255), rays=.5); streaks(im, (320, 200), 46, (200, 230, 255), 8); put(im, S('W'), 118, 206, 160, 10, (255, 180, 50)); put(im, S('W'), 522, 206, 160, -10, (255, 180, 50)); put(im, S('R'), 320, 200, 300, 0, (90, 180, 255)); save(im, 'feature-8')
# King of the Road: the top dog in his crown, a Big Rig on each side
im = scene('night', .25, (255, 190, 60), rays=.55); put(im, S('R'), 112, 214, 214, 8, (90, 180, 255)); put(im, S('R'), 528, 214, 214, -8, (90, 180, 255)); put(im, S('H1'), 320, 232, 286, 0, (255, 200, 80)); put(im, crown(), 322, 118, 92, -7, (255, 220, 100)); save(im, 'feature-9')
