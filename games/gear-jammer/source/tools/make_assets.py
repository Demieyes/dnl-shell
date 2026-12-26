"""Every picture the game needs, cut from source/art and source/style-test. Free: no generation. Run from the game folder:
    python3 source/tools/make_assets.py
Titles and banners are lettered in Rye."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
RYE = os.environ.get('RYE', '/tmp/fxh/rye.ttf'); A = 'assets/'; ART = 'source/art/'
rgba = lambda p: Image.open(p).convert('RGBA')
def trim(im, t=20): return im.crop(im.getchannel('A').point(lambda v: 255 * (v > t)).getbbox())
def fit(im, w, h): f = min(w / im.width, h / im.height); return im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS)
def centred(im, size, w=None, h=None, dy=0): q = fit(im, w or size[0], h or size[1]); o = Image.new('RGBA', size); o.alpha_composite(q, ((size[0] - q.width) // 2, (size[1] - q.height) // 2 + dy)); return o
def save(im, p, **k): os.makedirs(os.path.dirname(A + p), exist_ok=True); (im.convert('RGB') if p.endswith('.jpg') else im).save(A + p, **({'quality': 90} if p.endswith('.jpg') else {'quality': 88, 'method': 6} if p.endswith('.webp') else {}), **k); print(p, im.size)
# ---- symbols
s = np.array(Image.open('source/style-test/symbols.png').convert('RGB')).astype(np.int16); g = s[..., 1] - np.maximum(s[..., 0], s[..., 2]); al = np.clip((150 - g) / 90, 0, 1); al[450:592, 880:1018] = 1
near = cv2.dilate((al < .9).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; s[..., 1] -= np.where(near, np.maximum(g, 0), 0).astype(np.int16); SY = Image.fromarray(np.dstack([s.clip(0, 255), al * 255]).astype(np.uint8), 'RGBA')
BOX = {'TRUCK': (40, 15, 385, 375), 'H3': (800, 15, 1110, 375), 'H4': (1145, 15, 1500, 375), 'L1': (70, 395, 350, 655), 'L2': (440, 395, 720, 655), 'L3': (810, 395, 1095, 655), 'L4': (1180, 395, 1465, 655), 'L5': (60, 700, 355, 965), 'HOOK': (405, 670, 720, 1005), 'S': (770, 670, 1135, 1005)}
TINT = {'L1': (255, 120, 120), 'L2': (255, 178, 96), 'L3': (120, 240, 130), 'L4': (125, 205, 255), 'L5': (208, 140, 255)}
P = rgba(ART + 'props.png'); cut = lambda *b: trim(P.crop(b))
ROO, HORN, NITRO, POLE, CACT, ROCK = cut(60, 0, 470, 500), cut(520, 40, 990, 480), cut(1020, 20, 1536, 500), cut(100, 510, 430, 1024), cut(560, 505, 940, 1024), cut(1000, 640, 1536, 1024)
def sym(n):
    q = trim(SY.crop(BOX[n]), 60)
    if n in TINT: v = np.array(q).astype(np.float32); v[..., :3] = np.clip(v[..., :3] * np.array(TINT[n]) / 255 * 1.08, 0, 255); q = Image.fromarray(v.astype(np.uint8), 'RGBA')
    return q
def whole(im):  # its own pieces only, not a tip of the neighbour's
    q = np.array(im); n, lab, st, _ = cv2.connectedComponentsWithStats((q[..., 3] > 30).astype(np.uint8)); big = st[1:, 4].max(); q[..., 3] = np.where(np.isin(lab, [k for k in range(1, n) if st[k, 4] > big * .02]), q[..., 3], 0); return trim(Image.fromarray(q, 'RGBA'))
NS = rgba(ART + 'symbols.png'); NB = {n: whole(NS.crop(b)) for n, b in {'H1': (90, 0, 500, 362), 'H2': (550, 0, 975, 355), 'H3': (1050, 0, 1450, 356), 'H4': (150, 358, 455, 695), 'L1': (565, 366, 965, 692), 'L2': (1075, 358, 1415, 690), 'L3': (150, 696, 455, 1024), 'L4': (550, 692, 975, 1016), 'L5': (1020, 692, 1450, 1024)}.items()}  # the trucker set (25 Dec 2026)
def shadowed(im): sh = Image.new('RGBA', im.size); sh.paste((0, 0, 10, 130), (6, 14), im.getchannel('A')); sh = sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(im); return sh
for n, q in {**NB, 'S': sym('S')}.items(): save(shadowed(centred(q, (512, 512), 474 if n[0] != 'L' else 452, 474 if n[0] != 'L' else 452)), f'symbols/{n}.png')
def plate(k, c0, c1, edge, art, grow, dy=0):
    o = Image.new('RGBA', (k, k)); d = ImageDraw.Draw(o); t = np.linspace(0, 1, k)[:, None, None]; col = np.repeat((np.array(c0) * (1 - t) + np.array(c1) * t).astype(np.uint8), k, 1); m = Image.new('L', o.size); r = k // 7
    ImageDraw.Draw(m).rounded_rectangle((14, 14, k - 15, k - 15), r, fill=255); o.paste(Image.fromarray(col, 'RGB'), (0, 0), m); d.rounded_rectangle((14, 14, k - 15, k - 15), r, outline=(25, 10, 8, 255), width=k // 26); i = 14 + k // 34; d.rounded_rectangle((i, i, k - 1 - i, k - 1 - i), r - 8, outline=edge, width=k // 30)
    for x in (i + k // 13, k - i - k // 13):
        for y in (i + k // 13, k - i - k // 13): d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=edge, outline=(30, 12, 8, 255), width=3)
    q = fit(art, k * grow, k * grow); at = ((k - q.width) // 2, (k - q.height) // 2 + dy); sh = Image.new('RGBA', o.size); sh.paste((10, 3, 0, 190), (at[0] + k // 40, at[1] + k // 18), q.getchannel('A')); sh = sh.filter(ImageFilter.GaussianBlur(k / 46)); sh.putalpha(Image.fromarray(np.minimum(np.array(sh.getchannel('A')), np.array(m)))); o.alpha_composite(sh)
    o.alpha_composite(q, at); return o
hook, truck = sym('HOOK'), sym('TRUCK')
NO = Image.new('RGBA', (8, 8)); save(plate(512, (150, 74, 24), (66, 26, 10), (255, 190, 60, 255), NO, .1), '../source/live/plate.png'); save(trim(hook), '../source/live/hook.png')
save(plate(512, (150, 74, 24), (66, 26, 10), (255, 190, 60, 255), hook, .66, -58), 'symbols/W.png'); save(plate(512, (150, 74, 24), (66, 26, 10), (255, 190, 60, 255), hook, .8), 'symbols/P.png')
save(plate(1024, (46, 130, 255), (18, 28, 130), (165, 230, 255, 255), truck, .8, -26), 'symbols/R.png')
save(Image.eval(plate(512, (30, 34, 62), (14, 16, 34), (70, 78, 112, 255), Image.new('RGBA', (8, 8)), .1), lambda v: v), 'symbols/X.png'); x = rgba(A + 'symbols/X.png'); x.putalpha(x.getchannel('A').point(lambda v: v * 6 // 10)); save(x, 'symbols/X.png')
# every symbol smeared by its speed, for the turning reels (board.roll)
for n in ('H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'W', 'P', 'S', 'X'):
    q = np.array(rgba(A + f'symbols/{n}.png').resize((192, 192), Image.LANCZOS)).astype(np.float32); q[..., :3] *= q[..., 3:] / 255; q = cv2.copyMakeBorder(q, 24, 24, 0, 0, cv2.BORDER_CONSTANT); q = cv2.blur(q, (1, 43)); al_ = q[..., 3:]; q[..., :3] = np.where(al_ > 1, q[..., :3] * 255 / np.maximum(al_, 1), 0); save(Image.fromarray(q.clip(0, 255).astype(np.uint8), 'RGBA'), f'symbols/blur/{n}.webp')
# ---- the trailer as the board's frame: its rails made taller by repeating a stretch of them, the panel cut out
tr = rgba(ART + 'truck.png'); t = np.array(tr); a, b, bl = 265, 485, 24; ramp = np.linspace(0, 1, bl)[:, None, None]; mix = (t[b - bl:b] * (1 - ramp) + t[a - bl:a] * ramp).astype(np.uint8)
f = np.vstack([t[:b][:-bl], mix, t[a:]])[:669 + b - a]; f = f[20:, 20:1004]; win = [48, 80, 888, 750]  # the window inside the cut, 6 x 5
panel = (f[..., :3].astype(int).sum(2) < 175) & (f[..., 2] > f[..., 0]); m = np.zeros(panel.shape, np.uint8); m[70:-30, 38:-38] = 1; n_, lab, st, _ = cv2.connectedComponentsWithStats((panel & (m > 0)).astype(np.uint8)); big = lab == 1 + st[1:, 4].argmax(); big = cv2.morphologyEx(big.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
print('window found', cv2.boundingRect(big)); hole = cv2.GaussianBlur(big.astype(np.float32), (0, 0), .8); f = f.copy(); f[..., 3] = (f[..., 3] * (1 - hole)).astype(np.uint8); save(Image.fromarray(f, 'RGBA'), 'frame/reels.png')
back = Image.new('RGB', (900, 750), (7, 9, 38)); d = ImageDraw.Draw(back, 'RGBA')
for x in range(6): d.rectangle((x * 150 + 2, 0, x * 150 + 147, 750), fill=(255, 255, 255, 7 if x % 2 else 14))
save(back.convert('RGBA'), 'frame/backing.png')
# ---- the cab, on its own so it can bounce, and the roadside
cab = tr.crop((60, 669, 960, 1536)); raw = cab.copy()
c = np.array(cab)  # the cab standing on its own (wide screens, title, cards): without the trailer's grey struts over its roof
keep = np.zeros(c.shape[:2], np.uint8); cv2.fillPoly(keep, [np.array([(0, 120), (157, 112), (170, 96), (196, 84), (218, 71), (252, 57), (320, 50), (450, 46), (580, 50), (652, 57), (690, 71), (722, 85), (747, 104), (899, 120), (899, 866), (0, 866)])], 1)
for x0, x1, y0 in ((265, 334, 22), (350, 404, 29), (416, 486, 21), (499, 553, 29), (567, 637, 22)): cv2.ellipse(keep, ((x0 + x1) // 2, 60), ((x1 - x0) // 2, 60 - y0), 0, 180, 360, 1, -1); cv2.rectangle(keep, (x0, y0 + 14), (x1, 62), 1, -1)
keep[:, :157] = 1; keep[:, 748:] = 1; keep[:26, 142:160] = 0; keep[:26, 742:762] = 0; keep[:26, :72] = 0; keep[:26, 835:] = 0; keep[:12, :160] = 0; keep[:12, 740:] = 0; cv2.ellipse(keep, (107, 17), (36, 16), 0, 180, 360, 1, -1); cv2.ellipse(keep, (795, 17), (36, 16), 0, 180, 360, 1, -1)
c[..., 3] = (c[..., 3] * cv2.GaussianBlur(keep.astype(np.float32), (0, 0), .7)).astype(np.uint8)
c[:3, :, 3] = 0; n_, lab, st, _ = cv2.connectedComponentsWithStats((c[..., 3] > 60).astype(np.uint8)); c[..., 3] = np.where((lab == 1 + st[1:, 4].argmax()) | (c[..., 3] <= 60), c[..., 3], 0); c[..., 3] = np.where(cv2.dilate((lab == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, c[..., 3], 0)
import sys; sys.path.insert(0, 'source/tools'); import make_truck; make_truck.build(Image.fromarray(c, 'RGBA'), raw); cab = rgba(A + 'decor/cab-solo.webp')
sheet = Image.new('RGBA', (768, 512)); [sheet.alpha_composite(centred(q, (256, 512), 250, 506, 0), (i * 256, 0)) for i, q in enumerate((POLE, CACT))]; r = fit(ROCK, 250, 506); sheet.alpha_composite(r, (512 + (256 - r.width) // 2, 512 - r.height - 3)); save(sheet, 'decor/roadside.webp')
for n in ('day', 'night'): Image.open(f'{ART}highway-{n}.png').convert('RGB').save(f'{A}decor/road-{n}.jpg', quality=88)
# ---- scenes: the still backgrounds (title, cards; the game itself draws its own road, shell/Road.svelte)
def scene(n, W, H, hor, sy, sx): im = np.array(Image.open(f'{ART}highway-{n}.png').convert('RGB')); return Image.fromarray(cv2.warpAffine(im, np.float32([[sx, 0, W / 2 - 768 * sx], [0, sy, hor - 519 * sy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT))
for n, k in (('day', 'base'), ('night', 'bonus')): save(scene(n, 2560, 1440, 760, 1.5, 1.7), f'backgrounds/{k}.jpg'); save(scene(n, 1440, 2560, 1310, 2.55, 1.6), f'backgrounds/{k}.portrait.jpg')
# ---- words in Rye: gold or ice faces, dark red edge
def word(txt, px, top=(255, 246, 180), low=(255, 140, 24), edge=(70, 12, 6), rim=(214, 220, 232)):
    fo = ImageFont.truetype(RYE, px); w = int(fo.getlength(txt)) + px; h = int(px * 1.9); m, o1, o2 = (Image.new('L', (w, h)) for _ in range(3)); at = (px // 2, px // 4)
    ImageDraw.Draw(m).text(at, txt, 255, fo); ImageDraw.Draw(o1).text(at, txt, 255, fo, stroke_width=px // 12, stroke_fill=255); ImageDraw.Draw(o2).text(at, txt, 255, fo, stroke_width=px // 7, stroke_fill=255)
    bb = m.getbbox(); tt = np.clip((np.arange(h) - bb[1]) / (bb[3] - bb[1]), 0, 1)[:, None, None]; col = np.repeat((np.array(top) * (1 - tt) + np.array(low) * tt).astype(np.uint8), w, 1); o = Image.new('RGBA', (w, h)); o.paste(rim + (255,), (0, 0), o2); o.paste(edge + (255,), (0, 0), o1); o.paste(Image.fromarray(col, 'RGB'), (0, 0), m); return trim(o)
def words(lines, px, **c):
    q = [word(t, px, **c) for t in lines]; o = Image.new('RGBA', (max(i.width for i in q), sum(i.height for i in q) - px // 10 * (len(q) - 1))); y = 0
    for i in q: o.alpha_composite(i, ((o.width - i.width) // 2, y)); y += i.height - px // 10
    return o
ICE = dict(top=(236, 250, 255), low=(96, 170, 255), edge=(10, 18, 70)); RED = dict(top=(255, 120, 96), low=(206, 16, 24), edge=(50, 6, 6))
FEAT = {1: ('CB RADIO', {}), 4: ('LOADED UP', {}), 5: ('PEDAL DOWN', RED), 7: ('NIGHT HAUL', ICE), 8: ('LONG HAUL', {}), 9: ('KING OF THE ROAD', RED)}
for n, (w, c) in FEAT.items(): save(centred(word(w, 200, **c), (1000, 300), 960, 270), f'titles/feature-{n}.png')
[save(centred(words(w.split('|'), 260, **c), (1000, 460), 960, 440), f'titles/tier-{n}.png') for n, w, c in ((4, 'NIGHT HAUL', ICE), (5, 'LONG HAUL', {}), (6, 'KING OF|THE ROAD', RED))]; save(centred(word('TOTAL WIN', 200), (1000, 300), 960, 270), 'titles/total-win.png')
for n, w, c in (('nice', 'NICE HAUL', {}), ('amazing', 'BIG HAUL', {}), ('epic', 'EPIC HAUL', {}), ('mega', 'MEGA HAUL', RED), ('insane', 'INSANE HAUL', RED), ('max', 'MAX WIN', ICE)): save(centred(word(w, 260, **c), (1400, 500), 1320, 440), f'banners/{n}.png')
logo = trim(rgba(ART + 'logo.png')); save(fit(logo, 1100, 1100), 'titles/logo.png')
# ---- cards: small scenes made of the game's own pieces
def card(n, bits, size=(640, 400)):
    im = scene(n, 640, 400, 190, .5, .5).convert('RGBA')
    for q, x, y, h in bits: q = fit(q, 9999, h); im.alpha_composite(q, (round(x - q.width / 2), max(0, round(y - q.height / 2)))) if x - q.width / 2 >= 0 else im.paste(q, (round(x - q.width / 2), round(y - q.height / 2)), q)
    return im
R, W = rgba(A + 'symbols/R.png'), rgba(A + 'symbols/W.png'); man = trim(tr.crop((566, 750, 960, 1052)))
save(card('day', [(cab, 320, 250, 400), (NB['L3'], 100, 130, 190)]), 'cards/feature-1.jpg'); save(card('night', [(cab, 320, 250, 390)]), 'cards/feature-7.jpg')
def numbered(q, v): q = q.copy(); w = fit(word(v, 150, rim=(60, 20, 8)), 400, 190); q.alpha_composite(w, ((q.width - w.width) // 2, round(q.height * .56))); return q
save(card('day', [(numbered(W, 'x10'), 120, 215, 190), (numbered(W, 'x50'), 520, 215, 190), (numbered(W, 'x25'), 320, 200, 240)]), 'cards/feature-4.jpg'); save(card('night', [(numbered(W, 'x50'), 110, 130, 150), (numbered(W, 'x100'), 530, 130, 150), (cab, 320, 250, 330)]), 'cards/feature-5.jpg')
save(card('night', [(R, 520, 130, 170), (cab, 270, 250, 360)]), 'cards/feature-8.jpg'); save(card('night', [(R, 170, 200, 280), (R, 470, 200, 280)]), 'cards/feature-9.jpg')
save(card('day', [(numbered(W, 'x10'), 100, 110, 150), (numbered(W, 'x25'), 540, 110, 150), (R, 320, 235, 270)]), 'cards/callout-1.jpg'); save(card('night', [(R, 320, 210, 320)]), 'cards/callout-2.jpg')
for i in (2, 3, 6):
    for p in (f'cards/feature-{i}.jpg', f'titles/feature-{i}.png'):
        if os.path.exists(A + p): os.remove(A + p)
save(centred(cab, (900, 1600), 880, 1200, 330), 'character/poster.png'); save(fit(cab, 1000, 1000), 'decor/card-start.webp'); save(fit(cab, 1000, 1000), 'decor/card-end.webp')
for x in 'MZ':
    if os.path.exists(f'{A}symbols/{x}.png'): os.remove(f'{A}symbols/{x}.png')
# ---- the buy button's face: the truck coming out of the night, in a riveted gold rim
k = 600; o = Image.new('RGBA', (k, k)); d = ImageDraw.Draw(o); d.ellipse((4, 4, k - 5, k - 5), fill=(150, 88, 10, 255)); d.ellipse((14, 14, k - 15, k - 15), fill=(255, 200, 66, 255)); d.ellipse((44, 44, k - 45, k - 45), fill=(140, 78, 8, 255))
bg = scene('night', 500, 500, 250, .62, .62).convert('RGBA'); bg.alpha_composite(fit(truck, 420, 420), (40, 62)); m = Image.new('L', (500, 500)); ImageDraw.Draw(m).ellipse((4, 4, 495, 495), fill=255); o.paste(bg, (50, 50), m)
for i in range(12): a = i * np.pi / 6; x, y = k / 2 + np.cos(a) * 271, k / 2 + np.sin(a) * 271; d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(255, 244, 200, 255), outline=(120, 66, 6, 255), width=4)
save(o.resize((300, 300), Image.LANCZOS), 'ui/buy-coin.webp')
