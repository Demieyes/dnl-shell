"""The title screen's three enamel signs: ui/sign-max.webp (what the game can win, with bulbs round it), ui/tag-1.webp and tag-2.webp
(one under each film).      python3 games/full-service/source/tools/make_signs.py     (repo root)"""
import cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = 'games/full-service/assets/'; T = '/home/claude/fonts/TitanOne.ttf'; el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2)
def ramp(stops, v): xs = [s[0] for s in stops]; return np.stack([np.interp(v, xs, [s[1][k] for s in stops]) for k in range(3)], -1)
CHROME = [(0, (255, 255, 255)), (.42, (188, 203, 214)), (.52, (86, 102, 118)), (.6, (150, 166, 178)), (1, (240, 246, 250))]
GOLD = [(0, (255, 251, 205)), (.25, (255, 224, 96)), (.48, (255, 190, 34)), (.52, (188, 100, 8)), (.66, (236, 148, 16)), (1, (255, 226, 120))]
CREAM = [(0, (255, 255, 250)), (.5, (255, 243, 214)), (.55, (240, 214, 170)), (1, (255, 246, 222))]
def solid(m, deep, stops, y0, y1):
    """a mask as polished metal or enamel"""
    y = np.arange(m.shape[0])[:, None] * np.ones((1, m.shape[1])); c = ramp(stops, np.clip((y - y0) / (y1 - y0), 0, 1)); d = np.minimum(cv2.distanceTransform(m, cv2.DIST_L2, 5), deep) / deep
    z = cv2.GaussianBlur((np.sin(d * np.pi / 2) * deep).astype(np.float32), (0, 0), 2.2); gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1) / 8; l = (gx * .45 + gy * .85 + .35) / np.sqrt(gx ** 2 + gy ** 2 + 1)
    c = c * np.clip(.62 + l * .75, .3, 1.45)[..., None]; k = np.clip((l - .72) / .25, 0, 1)[..., None]; return np.clip(c + (255 - c) * k * .8, 0, 255)
def lay(cv, m, c, blur=1): a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), blur)[..., None]; cv[..., :3] = cv[..., :3] * (1 - a) + c * a; cv[..., 3:] = np.maximum(cv[..., 3:], a * 255)
def pill(w, h, box, r): im = Image.new('L', (w, h)); ImageDraw.Draw(im).rounded_rectangle(box, r, fill=1); return np.array(im)
def words(cv, text, size, x, y, stops, side=(128, 26, 20)):
    h, w = cv.shape[:2]; im = Image.new('L', (w, h)); ImageDraw.Draw(im).text((x, y), text, font=ImageFont.truetype(T, size), fill=1, anchor='mm'); m = np.array(im); b = cv2.dilate(m, el(4)); s = b.copy()
    for k in range(1, size // 9): s |= np.roll(b, k, 0)
    lay(cv, cv2.dilate(s, el(6)), np.array((46, 12, 14)) * np.ones((h, w, 3))); lay(cv, s, np.array(side) * np.ones((h, w, 3))); q = size * .37; lay(cv, m, solid(m, 9, stops, y - q, y + q))
def sign(w, h, face, lit, bulbs=False):
    """chrome rim, enamel face with a soft light over its upper half"""
    cv = np.zeros((h, w, 4)); r = h // 2; e = 14
    lay(cv, pill(w, h, (e - 8, e - 8, w - e + 8, h - e + 8), r), np.array((46, 12, 14)) * np.ones((h, w, 3))); m = pill(w, h, (e, e, w - e, h - e), r); lay(cv, m, solid(m, 13, CHROME, e, h - e))
    n = e + 24; m = pill(w, h, (n - 5, n - 5, w - n + 5, h - n + 5), r); lay(cv, m, np.array((46, 12, 14)) * np.ones((h, w, 3))); m = pill(w, h, (n, n, w - n, h - n), r); lay(cv, m, ramp([(0, lit), (.5, face), (1, tuple(int(v * .62) for v in face))], np.arange(h)[:, None] * np.ones((1, w)) / h))
    if bulbs:
        k = e + 12; L, R = h / 2, w - h / 2; rad = h / 2 - k - 30; run = 2 * (R - L) + 2 * math.pi * rad; count = round(run / 46)
        for i in range(count):
            d = i / count * run; s = R - L
            if d < s: x, y = L + d, h / 2 - rad
            elif d < s + math.pi * rad: a = (d - s) / rad - math.pi / 2; x, y = R + math.cos(a) * rad, h / 2 + math.sin(a) * rad
            elif d < 2 * s + math.pi * rad: x, y = R - (d - s - math.pi * rad), h / 2 + rad
            else: a = (d - 2 * s - math.pi * rad) / rad + math.pi / 2; x, y = L + math.cos(a) * rad, h / 2 + math.sin(a) * rad
            g = np.exp(-((np.arange(w)[None] - x) ** 2 + (np.arange(h)[:, None] - y) ** 2) / (2 * 15 ** 2)); in_ = cv[..., 3:] / 255; cv[..., :3] += np.array((255, 190, 70)) * g[..., None] * .6 * in_
            m = np.zeros((h, w), np.uint8); cv2.circle(m, (round(x), round(y)), 11, 1, -1); lay(cv, m, np.array((255, 236, 150)) * np.ones((h, w, 3))); m[:] = 0; cv2.circle(m, (round(x - 3), round(y - 3)), 4, 1, -1); lay(cv, m, np.array((255, 255, 255)) * np.ones((h, w, 3)))
    return cv
def save(cv, name, wide): im = Image.fromarray(cv.clip(0, 255).astype(np.uint8)); im = im.crop(im.getbbox()); im.resize((wide, round(im.height * wide / im.width)), Image.LANCZOS).save(A + f'ui/{name}.webp', quality=95)
c = sign(1300, 330, (196, 26, 38), (238, 74, 74), True); words(c, 'WIN UP TO', 84, 362, 160, CREAM, (110, 14, 22)); words(c, '25,000x', 128, 878, 156, GOLD, (110, 14, 22)); save(c, 'sign-max', 1100)
c = sign(900, 210, (12, 108, 124), (44, 168, 182)); words(c, 'PRESSURE WASH', 92, 450, 100, CREAM, (8, 60, 72)); save(c, 'tag-1', 760)
c = sign(900, 210, (120, 20, 92), (206, 58, 148)); words(c, 'MIDNIGHT WASH', 92, 450, 100, CREAM, (70, 10, 58)); save(c, 'tag-2', 760)
# the two washed spins' names, in the size of the painted ones (titles/feature-N.png is 1000 x 300)
for slot, text, face, lit, side in ((4, 'DOUBLE WASH', (12, 108, 124), (44, 168, 182), (8, 60, 72)), (5, 'TRIPLE WASH', (196, 26, 38), (238, 74, 74), (110, 14, 22))):
    c = sign(1300, 330, face, lit, True); words(c, text, 142, 650, 156, GOLD, side); im = Image.fromarray(c.clip(0, 255).astype(np.uint8)); im = im.crop(im.getbbox()); k = min(980 / im.width, 280 / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); cv = Image.new('RGBA', (1000, 300)); cv.paste(im, ((1000 - im.width) // 2, (300 - im.height) // 2)); cv.save(A + f'titles/feature-{slot}.png')
