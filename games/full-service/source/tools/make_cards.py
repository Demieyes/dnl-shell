"""Full Service: menu cards, feature cards, callouts, the panel frame and the buy coin, all from the game's own paintings.
    python3 games/full-service/source/tools/make_cards.py"""
import sys; sys.path.insert(0, 'games/full-service/source/tools')
from make_assets import *
from PIL import ImageEnhance, ImageDraw
def pose(n): im = Image.fromarray(clean(A + n + '.png')); return im.crop(im.getbbox())
def shade(im, at, blur=16, dark=130, by=(10, 16)):
    """a soft shadow so she stands off the scene"""
    return at.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * dark // 255)
def put(cv, im, h, x, y, turn=0):
    k = h / im.height; im = im.resize((round(im.width * k), h), Image.LANCZOS)
    if turn: im = im.rotate(turn, Image.BICUBIC, expand=True)
    p = (round(x - im.width / 2), round(y - im.height / 2)); al = Image.new('L', cv.size); al.paste(im.getchannel('A'), p)
    cv.paste(Image.new('RGB', cv.size, (20, 6, 24)), (8, 12), shade(cv, al)); cv.paste(im, p, im)
def scene(n, box, size, soft=3):
    im = Image.open(A + n + '.png').convert('RGB').crop(box).resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(soft)); return ImageEnhance.Brightness(im).enhance(.86)
S = lambda n: (lambda im: im.crop(im.getbbox()))(Image.open(OUT + f'symbols/{n}.png').convert('RGBA'))
F = lambda i: (lambda im: im.crop(im.getbbox()))(Image.open(OUT + f'decor/foam-{i}.png').convert('RGBA'))
W, H = 720, 760
def suds():
    cv = scene('3', (0, 60, 910, 1020), (W, H)); put(cv, pose('10'), 980, 330, 520)
    put(cv, S('S'), 250, 590, 190, -10); put(cv, S('S'), 190, 110, 250, 14)
    for i, x, y, h in ((1, 70, 660, 230), (2, 640, 640, 250), (3, 360, 730, 220)): put(cv, F(i), h, x, y)
    return cv
def midnight():
    cv = scene('14', (120, 60, 1030, 1020), (W, H)); put(cv, pose('2'), 860, 300, 440); put(cv, Image.open(OUT + 'symbols/wash.png').convert('RGBA'), 600, 610, 330, -6)
    for i, x, y, h in ((2, 90, 690, 210), (1, 620, 680, 230)): put(cv, F(i), h, x, y)
    return cv
def supers():
    cv = scene('14', (560, 0, 1470, 960), (W, H)); w = Image.open(OUT + 'symbols/wash.png').convert('RGBA'); put(cv, w, 560, 90, 330, 8); put(cv, w, 560, 640, 330, -8); put(cv, pose('11'), 900, 370, 440)
    for i, x, y, h in ((3, 110, 690, 210), (2, 620, 700, 230)): put(cv, F(i), h, x, y)
    return cv
wash = lambda: Image.open(OUT + 'symbols/wash.png').convert('RGBA')
def double():
    cv = scene('3', (0, 60, 910, 1020), (W, H)); put(cv, wash(), 690, 420, 350, -4); put(cv, wash(), 690, 610, 350, 4); put(cv, pose('2'), 820, 230, 450)
    for i, x, y, h in ((1, 80, 690, 210), (2, 620, 690, 240)): put(cv, F(i), h, x, y)
    return cv
def triple():
    cv = scene('14', (120, 60, 1030, 1020), (W, H)); [put(cv, wash(), 700, x, 330, r) for x, r in ((110, 6), (360, 0), (610, -6))]; put(cv, pose('11'), 800, 360, 480)
    for i, x, y, h in ((3, 90, 690, 230), (1, 630, 690, 230)): put(cv, F(i), h, x, y)
    return cv
for slot, fn in ((1, suds), (4, double), (5, triple), (7, midnight), (8, supers)):
    im = fn(); im.save(OUT + f'cards/deck-{slot}.jpg', quality=92); im.crop((0, 90, 720, 540)).resize((640, 400), Image.LANCZOS).save(OUT + f'cards/feature-{slot}.jpg', quality=92)
    if slot > 6: im.crop((0, 90, 720, 540)).resize((640, 400), Image.LANCZOS).save(OUT + f'cards/callout-{slot - 6}.jpg', quality=92)
# the panel's frame: the reel frame cut to a nine-slice, corners of 150 in 400
f = Image.open(OUT + 'frame/reels.png').convert('RGBA'); k = 1.5; f = f.resize((round(f.width * k), round(f.height * k)), Image.LANCZOS); n = Image.new('RGBA', (400, 400)); w, h = f.size
for (sx, dx) in ((0, 0), (w - 150, 250)):
    for (sy, dy) in ((0, 0), (h - 150, 250)): n.paste(f.crop((sx, sy, sx + 150, sy + 150)), (dx, dy))
for (sy, dy) in ((0, 0), (h - 150, 250)): n.paste((f.crop((w // 2, sy, w // 2 + 100, sy + 150)) if sy else f.crop((w // 2, h - 150, w // 2 + 100, h)).transpose(Image.FLIP_TOP_BOTTOM)), (150, dy))
for (sx, dx) in ((0, 0), (w - 150, 250)): n.paste(f.crop((sx, h // 2, sx + 150, h // 2 + 100)), (dx, 150))
n.save(OUT + 'ui/deck-frame.webp', quality=95)
# the buy coin: her face in a chrome and red ring
N = 1024; c = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(c)
for r, col in ((508, (43, 16, 12)), (490, (246, 246, 250)), (462, (150, 158, 170)), (446, (200, 30, 42)), (400, (255, 207, 74)), (384, (43, 16, 12))): d.ellipse((512 - r, 512 - r, 512 + r, 512 + r), fill=(*col, 255))
face = Image.open(A + '3.png').convert('RGB').crop((0, 0, 560, 560)).resize((N, N)).filter(ImageFilter.GaussianBlur(14)).convert('RGBA'); hd = Image.fromarray(clean(A + '13.png')[512:1024, 0:512]); hd = hd.crop(hd.getbbox()); hd = hd.resize((round(hd.width * 800 / hd.height), 800), Image.LANCZOS); face.alpha_composite(hd, ((N - hd.width) // 2, 175))
m = Image.new('L', (N, N)); ImageDraw.Draw(m).ellipse((512 - 372, 512 - 372, 512 + 372, 512 + 372), fill=255); c.paste(face, (0, 0), m); c.resize((300, 300), Image.LANCZOS).save(OUT + 'ui/buy-coin.webp', quality=94)
