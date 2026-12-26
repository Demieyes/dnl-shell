"""The five low symbols: one family, five different peppers, each with its own shape and mark (as Goat's runes and Trash
Alley's cans). Drawn in the look of source/symbols.png: thick dark outline, flat colour, one hard shadow, white highlights.
Run from the repo root: python3 games/hot-mess/source/tools/make_peppers.py"""
import math
import cairocffi as cairo
import cv2, numpy as np
from PIL import Image
OUT = 'games/hot-mess/assets/symbols/'; N = 1536; K = N / 100
DARK = (38 / 255, 5 / 255, 7 / 255); hexc = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def spline(c, pts, close=True, t=.5):
    n = len(pts); P = lambda i: pts[i % n] if close else pts[max(0, min(n - 1, i))]
    c.move_to(*pts[0])
    for i in range(n if close else n - 1):
        a, b, d, e = P(i - 1), P(i), P(i + 1), P(i + 2)
        c.curve_to(b[0] + (d[0] - a[0]) * t / 3 * 1.0, b[1] + (d[1] - a[1]) * t / 3, d[0] - (e[0] - b[0]) * t / 3, d[1] - (e[1] - b[1]) * t / 3, d[0], d[1])
    if close: c.close_path()

def layer(draw):
    s = cairo.ImageSurface(cairo.FORMAT_A8, N, N); c = cairo.Context(s); c.scale(K, K); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); draw(c); s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(N, s.get_stride())[:, :N].astype(np.float32) / 255

class Art:
    def __init__(self): self.rgb = np.zeros((N, N, 3), np.float32); self.a = np.zeros((N, N), np.float32)
    def put(self, m, col): self.rgb = self.rgb * (1 - m[..., None]) + np.array(col) * m[..., None]; self.a = np.maximum(self.a, m)

def shade(m, dx, dy, r=0):
    """the part of a shape on its shadow side: what an offset copy of the shape leaves uncovered"""
    M = np.float32([[1, 0, -dx * K], [0, 1, -dy * K]]); q = cv2.warpAffine(m, M, (N, N)); return np.clip(m - q, 0, 1)

def blob(art, pts, col, dark, light=(5.5, 5.5), lw=4.4, t=.5, folds=()):
    path = lambda c: spline(c, pts, t=t); fill = layer(lambda c: (path(c), c.fill())); line = layer(lambda c: (path(c), c.set_line_width(lw), c.stroke()))
    art.put(np.maximum(fill, line), DARK); inner = np.clip(fill - line, 0, 1); art.put(inner, hexc(col)); art.put(np.minimum(shade(fill, light[0], light[1]), inner), hexc(dark))
    for f in folds:  # a crease: a tapering dark-coloured line on the body
        art.put(np.minimum(layer(lambda c: (spline(c, f[0], False), c.set_line_width(f[1]), c.stroke())), inner), hexc(dark))
    return inner

def stem(art, cap, tail, w=7.5):
    """the cap with its points, and the curled stalk"""
    s = lambda width: layer(lambda c: (spline(c, tail, False), c.set_line_width(width), c.stroke()))
    art.put(s(w + 4), DARK); body = s(w); art.put(body, hexc('7fe012')); art.put(np.minimum(shade(body, 1.7, 1.6), body), hexc('48ad0a'))
    path = lambda c: spline(c, cap, t=.42); f = layer(lambda c: (path(c), c.fill())); l = layer(lambda c: (path(c), c.set_line_width(4), c.stroke())); art.put(np.maximum(f, l), DARK); i = np.clip(f - l, 0, 1); art.put(i, hexc('7fe012')); art.put(np.minimum(shade(f, 2.4, 2.6), i), hexc('48ad0a'))
    art.put(np.minimum(np.clip(s(w) - .0, 0, 1), layer(lambda c: (c.arc(tail[0][0], tail[0][1], w * .62, 0, 7), c.fill()))), hexc('7fe012'))

def shine(art, inner, x, y, L, w, ang, dot=True):
    def d(c):
        c.save(); c.translate(x, y); c.rotate(ang); c.scale(L, w); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill()
        if dot: c.arc(x - math.cos(ang) * (L + w * 1.9), y - math.sin(ang) * (L + w * 1.9), w * .62, 0, 7); c.fill()
    art.put(np.minimum(layer(d), inner), (1, 1, 1))

MARK = True
def mark(art, draw, col='ffd91a'):
    if not MARK: return
    m = layer(lambda c: draw(c)); art.put(m, hexc(col)); return m

def flame(c, x, y, s, turn=0):
    c.save(); c.translate(x, y); c.rotate(turn); c.scale(s, s)
    c.move_to(0, 10); c.curve_to(-8, 10, -9.5, 3, -6.5, -1.5); c.curve_to(-5.5, 1, -4.5, 1.8, -3.2, 1.8); c.curve_to(-4.5, -4, -1, -9, 3.2, -11.5); c.curve_to(2.4, -7, 4, -5, 6, -2.4); c.curve_to(8.8, 1.4, 8.4, 10, 0, 10); c.close_path()
    c.move_to(.4, 7.4); c.curve_to(3.2, 7.2, 4, 3.6, 1.6, .6); c.curve_to(1.2, 2.6, -.4, 2.6, -1.6, 4); c.curve_to(-2.6, 5.6, -1.6, 7.4, .4, 7.4); c.close_path(); c.restore(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.fill()

def poly(c, pts, x, y, s, turn=0):
    c.save(); c.translate(x, y); c.rotate(turn); c.scale(s, s); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); c.restore(); c.fill_preserve(); c.set_line_width(1.4); c.stroke()

def snow(c, x, y, s):
    c.set_line_width(2.7 * s / 10)
    for i in range(6):
        t = i * math.pi / 3 + .26; u = lambda r, o=0: (x + s * r * math.cos(t + o), y + s * r * math.sin(t + o)); c.move_to(x, y); c.line_to(*u(1.02)); c.stroke()
        for o in (-.42, .42): c.move_to(*u(.56)); c.line_to(*u(.93, o)); c.stroke()

STAR = [(math.sin(i * math.pi / 5) * (10 if i % 2 == 0 else 4.6), -math.cos(i * math.pi / 5) * (10 if i % 2 == 0 else 4.6)) for i in range(10)]
BOLT = [(2.5, -11), (-6.5, 1.5), (-.8, 1.5), (-3.2, 11), (6.8, -2.6), (1, -2.6), (5.2, -11)]

def ghost(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s); c.move_to(-7, 9); c.line_to(-7, -2); c.curve_to(-7, -12.5, 7, -12.5, 7, -2); c.line_to(7, 9); c.curve_to(5.4, 6, 3.6, 6, 2.4, 9); c.curve_to(1, 6, -1, 6, -2.4, 9); c.curve_to(-3.6, 6, -5.4, 6, -7, 9); c.close_path()
    for ex in (-2.7, 2.7): c.new_sub_path(); c.save(); c.translate(ex, -2.6); c.scale(1.35, 2.1); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.close_path()
    c.new_sub_path(); c.save(); c.translate(0, 2.8); c.scale(1.7, 1.9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.close_path(); c.restore(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.fill()

def red():  # a long chilli, hooked tip
    A = Art(); i = blob(A, [(45, 33), (60, 27), (75, 34), (78, 50), (70, 69), (53, 84), (32, 91), (14, 86), (12, 78), (24, 76), (36, 68), (41, 52)], 'f5101c', 'a80410')
    shine(A, i, 50.5, 41, 6.4, 2.7, -1.15); shine(A, i, 24, 81.5, 3.4, 1.3, -.3, False); mark(A, lambda c: flame(c, 60, 57, 1.3, .25))
    stem(A, [(40, 35), (47, 26), (58, 21), (70, 22), (79, 29), (84, 40), (75, 37), (68, 42), (61, 34), (52, 39), (48, 33)], [(62, 25), (62, 15), (69, 8), (78, 9), (80, 16), (74, 19)]); return A
def blue():  # a round, squat cherry pepper
    A = Art(); i = blob(A, [(50, 32), (68, 29), (85, 38), (90, 57), (82, 77), (63, 89), (50, 86), (37, 89), (18, 77), (10, 57), (15, 38), (32, 29)], '1668ff', '0a35c4', folds=[([(29, 86), (21, 74), (19, 60)], 2.2)])
    shine(A, i, 25.5, 47, 7, 3, -1.1); mark(A, lambda c: snow(c, 53, 61, 17), 'ffffff')
    stem(A, [(24, 37), (34, 27), (50, 23), (66, 27), (76, 37), (66, 36), (59, 44), (50, 36), (41, 44), (34, 36)], [(50, 27), (49, 17), (54, 9), (62, 8)]); return A
def green():  # a big blocky bell pepper with lobes
    A = Art(); i = blob(A, [(50, 34), (63, 27), (80, 30), (89, 43), (85, 62), (81, 80), (70, 91), (60, 86), (50, 92), (40, 86), (30, 91), (19, 80), (15, 62), (11, 43), (20, 30), (37, 27)], '1fc21a', '0b7d12', folds=[([(34, 82), (30, 66), (32, 46)], 2.4), ([(67, 82), (72, 66), (70, 46)], 2.4)])
    shine(A, i, 22.5, 47, 7.4, 2.9, -1.3); mark(A, lambda c: poly(c, BOLT, 51, 62, 1.6))
    stem(A, [(26, 34), (36, 27), (50, 24), (64, 27), (74, 34), (65, 36), (58, 43), (50, 38), (42, 43), (35, 36)], [(50, 27), (50, 17), (45, 9), (37, 10)], 9); return A
def purple():  # a wrinkled ghost pepper, wide shoulders and a crooked point
    A = Art(); i = blob(A, [(50, 31), (66, 25), (83, 32), (85, 46), (76, 54), (77, 65), (66, 72), (63, 83), (53, 95), (46, 93), (43, 80), (33, 73), (33, 62), (21, 54), (17, 40), (31, 28)], 'a81df0', '6309a8', folds=[([(38, 73), (46, 70), (51, 74)], 2.1), ([(64, 82), (57, 80), (54, 84)], 2)])
    shine(A, i, 28, 41.5, 5.6, 2.6, -.9); mark(A, lambda c: ghost(c, 53, 52, 1.55), 'ffffff')
    stem(A, [(27, 33), (37, 24), (51, 20), (66, 23), (76, 32), (66, 31), (60, 38), (51, 32), (43, 39), (36, 32)], [(51, 24), (50, 14), (56, 7), (65, 8), (67, 14)]); return A
def orange():  # a habanero: a lantern with a pinched waist and a little tip
    A = Art(); i = blob(A, [(50, 33), (64, 29), (78, 37), (79, 50), (88, 60), (84, 75), (69, 84), (57, 87), (50, 96), (43, 87), (31, 84), (16, 75), (12, 60), (21, 50), (22, 37), (36, 29)], 'ff8a0c', 'd64a04', folds=[([(27, 78), (24, 66), (31, 52)], 2.2), ([(73, 78), (76, 66), (69, 52)], 2.2)])
    shine(A, i, 20.5, 61, 5.2, 2.5, -1.0); shine(A, i, 30, 41, 3.6, 2, -1, False); mark(A, lambda c: poly(c, STAR, 50, 62, 1.45))
    stem(A, [(30, 36), (39, 27), (50, 24), (61, 27), (70, 36), (61, 35), (56, 42), (50, 36), (44, 42), (39, 35)], [(50, 27), (51, 17), (46, 10), (38, 7), (33, 12)]); return A

PEPPERS = {'L1': red, 'L2': blue, 'L3': green, 'L4': purple, 'L5': orange}
def picture(f, marked=True, size=512, art=458):
    """the pepper on its canvas, and where a point of the 0-100 drawing lands on it"""
    global MARK
    MARK = marked; A = f(); im = Image.fromarray(np.dstack([A.rgb * 255, A.a * 255]).clip(0, 255).astype(np.uint8)); box = im.getchannel('A').getbbox(); im = im.crop(box); k = art / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); ox, oy = (size - im.width) // 2, (size - im.height) // 2; o = Image.new('RGBA', (size, size)); o.paste(im, (ox, oy))
    return o, lambda x, y: (ox + (x * K - box[0]) * k, oy + (y * K - box[1]) * k), K * k

if __name__ == '__main__':
    for name, f in PEPPERS.items(): picture(f)[0].save(f'{OUT}{name}.png')
