"""Witch A (source/character/witch-A.png) -> her cut-out, the first frame of every clip, the poster and the H1 symbol.
    python3 source/tools/make_witch.py          (from games/cauldron-queen)
No Layer credits: everything comes from the one picture Dylan picked."""
import cairocffi as cairo
import cv2
import numpy as np

SRC = 'source/character/'
a = cv2.imread(SRC + 'witch-A.png').astype(np.float32)
H, W = a.shape[:2]

# the green bottle in her apron would be keyed away: turquoise instead
y0, y1, x0, x1 = 900, 1000, 400, 480
box = a[y0:y1, x0:x1]
hsv = cv2.cvtColor(box / 255, cv2.COLOR_BGR2HSV)
green = np.clip((hsv[..., 0] - 62) / 12, 0, 1) * np.clip((172 - hsv[..., 0]) / 10, 0, 1) * np.clip((hsv[..., 1] - .15) / .15, 0, 1)
hsv[..., 0] = hsv[..., 0] * (1 - green) + (190 + (hsv[..., 0] - 115) * .3) * green
a[y0:y1, x0:x1] = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR) * 255

# the key: how much greener than her a pixel is, the green taken back out of soft edges
b, g, r = cv2.split(a)
top = np.maximum(r, b)
screen = np.clip((g - top - 12) / 150, 0, 1)
alpha = 1 - screen
alpha[alpha > .96] = 1
alpha[alpha < .05] = 0
un = np.maximum(alpha, .08)[..., None]
clean = np.clip((a - np.array([0, 254, 0], np.float32) * (1 - alpha[..., None])) / un, 0, 255)
clean[..., 1] = np.minimum(clean[..., 1], np.maximum(clean[..., 0], clean[..., 2]) * 1.0 + 4 * (alpha > .99) + 0) * (alpha < 1) + clean[..., 1] * (alpha == 1)
# specks of screen left alone in the air
n, lab, st, _ = cv2.connectedComponentsWithStats((alpha > .1).astype(np.uint8))
for k in range(1, n):
    if st[k, 4] < 40:
        alpha[lab == k] = 0
cut = np.dstack([clean, alpha * 255]).astype(np.uint8)
cv2.imwrite(SRC + 'witch.png', cut)


def place(canvas, sprite, x, y):
    """premultiplied paste, float in and out"""
    h, w = sprite.shape[:2]
    cy, cx = max(0, y), max(0, x)
    ey, ex = min(canvas.shape[0], y + h), min(canvas.shape[1], x + w)
    s = sprite[cy - y:ey - y, cx - x:ex - x]
    k = s[..., 3:4]
    canvas[cy:ey, cx:ex, :3] = canvas[cy:ey, cx:ex, :3] * (1 - k) + s[..., :3]
    if canvas.shape[2] == 4:
        canvas[cy:ey, cx:ex, 3:4] = canvas[cy:ey, cx:ex, 3:4] * (1 - k) + k


pre = cut.astype(np.float32) / 255
pre[..., :3] *= pre[..., 3:4]


def scaled(k, src=pre):
    return cv2.resize(src, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


# every clip starts and ends on this frame: room over the hat, and at the flask side for throws
k = .60
s = scaled(k)
at = (720 - s.shape[1]) // 2 + 14, 1280 - s.shape[0] - 26
first = np.zeros((1280, 720, 3), np.float32)
first[..., 1] = 1
place(first, s, *at)
cv2.imwrite(SRC + 'first-frame.png', (first * 255).round().astype(np.uint8))
# the clips with big moves start from her drawn smaller, so arms, hat and broom stay in the picture (clipZoom 1.3 in game.js)
small = np.zeros((1280, 720, 3), np.float32)
small[..., 1] = 1
q = scaled(k / 1.3)
place(small, q, round(360 + (at[0] - 360) / 1.3), 1280 - 20 - q.shape[0])
cv2.imwrite(SRC + 'first-frame-small.png', (small * 255).round().astype(np.uint8))
still = np.zeros((1280, 720, 4), np.float32)
place(still, s, *at)
out = still.copy()
out[..., :3] = np.where(still[..., 3:4] > 0, still[..., :3] / np.maximum(still[..., 3:4], 1e-3), 0)
cv2.imwrite('assets/character/poster.png', (np.clip(out, 0, 1) * 255).round().astype(np.uint8))

# H1: her portrait in a gold ring, hat and hair breaking out of it
N = 1024
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N)
c = cairo.Context(surf)
cx, cy, R = 512, 590, 392


def radial(stops, r0, r1, x=cx, y=cy):
    g_ = cairo.RadialGradient(x, y, r0, x, y, r1)
    for t, col in stops:
        g_.add_color_stop_rgba(t, *col)
    return g_


hexa = lambda s_, al=1: tuple(int(s_[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (al,)
c.arc(cx, cy, R, 0, 7); c.set_source(radial([(0, hexa('d65cff')), (.55, hexa('6a1fb0')), (1, hexa('22083f'))], 20, R)); c.fill()
for i in range(18):  # rays
    t = i / 18 * 2 * np.pi
    c.move_to(cx, cy); c.arc(cx, cy, R, t, t + .16); c.close_path(); c.set_source_rgba(1, .75, 1, .13); c.fill()


def ring(front):
    c.save()
    if front:
        c.rectangle(0, cy + 60, N, N); c.clip()
    for rad, wide, cols in ((R, 74, ('2a1204', '2a1204')), (R, 58, ('fff0a8', '8a4b08')), (R, 34, ('ffcf45', 'c67c14')), (R - 8, 8, ('fff7cf', 'e8a52a'))):
        lg = cairo.LinearGradient(cx - R, cy - R, cx + R, cy + R)
        lg.add_color_stop_rgba(0, *hexa(cols[0])); lg.add_color_stop_rgba(.5, *hexa(cols[1])); lg.add_color_stop_rgba(.75, *hexa(cols[0])); lg.add_color_stop_rgba(1, *hexa(cols[1]))
        c.arc(cx, cy, rad, 0, 7); c.set_line_width(wide); c.set_source(lg); c.stroke()
    for i in range(12):  # rivets
        t = i / 12 * 2 * np.pi + .26
        x, y = cx + np.cos(t) * R, cy + np.sin(t) * R
        c.arc(x, y, 17, 0, 7); c.set_source_rgba(*hexa('3a1a06')); c.fill()
        c.arc(x, y, 13, 0, 7); c.set_source(radial([(0, hexa('ffd6f4')), (.4, hexa('ff4fc0')), (1, hexa('8a0f6a'))], 1, 14, x - 3, y - 4)); c.fill()
    c.restore()


def grab():
    surf.flush()
    return np.frombuffer(surf.get_data(), np.uint8).reshape(N, N, 4).astype(np.float32) / 255


ring(False)
card = grab().copy()
bust = pre[0:800, 215:960].copy()
# her raised arm only shows inside the ring
yy, xx = np.mgrid[0:800, 0:745].astype(np.float32)
bust *= (1 - np.clip((45 - xx) / 8, 0, 1) * (yy > 440))[..., None]
kb = 1.17
bs = scaled(kb, bust)
bx, by = int(cx - 395 * kb), int(cy + 70 - 545 * kb)
layer = np.zeros((N, N, 4), np.float32)
place(layer, bs, bx, by)
Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
inside = np.clip(R - 14 - np.hypot(X - cx, Y - cy), 0, 1)
layer *= (1 - (1 - inside) * np.clip((Y - cy + 22) / 26, 0, 1))[..., None]
place(card, layer, 0, 0)
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N); c = cairo.Context(surf)
ring(True)
place(card, grab(), 0, 0)
box = cv2.boundingRect((card[..., 3] > .05).astype(np.uint8))
card = card[box[1]:box[1] + box[3], box[0]:box[0] + box[2]]
z = 500 / max(card.shape[:2])
card = cv2.resize(card, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
sym = np.zeros((512, 512, 4), np.float32)
place(sym, card, (512 - card.shape[1]) // 2, (512 - card.shape[0]) // 2)
sym[..., :3] = np.where(sym[..., 3:4] > 0, sym[..., :3] / np.maximum(sym[..., 3:4], 1e-3), 0)
cv2.imwrite('assets/symbols/H1.png', (np.clip(sym, 0, 1) * 255).round().astype(np.uint8))
