"""Bad Ink: the artist's face acts (30 Dec 2026: he wore one expression for ten seconds at a time). Eyes that dart, lids that blink,
squint and droop, a brow that goes up, a jaw that drops and chatters, all put into his drawn rest pose. Only his face: no arm moves.
make_clips.mjs asks for the faces its clips need, by name; this draws each once.
    python3 games/bad-ink/source/tools/face.py <out dir> <height> <face> [<face> ...]
A face: px,py,lidL,lidR,low,brow,jaw   (pupils' move in px; lids 0 open to 1 shut; lower lids; brow up in px; jaw down in px)"""
import os, sys, cv2, numpy as np
from PIL import Image
im = Image.open('games/bad-ink/source/art/artist-idle.png').convert('RGBA'); im = im.crop(im.getbbox())
A = np.asarray(im).astype(np.float32); H, W = A.shape[:2]; YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
INK = np.array([10, 7, 10], np.float32)
EYES = [(793, 311, 88.0, (819, 318), 25), (956, 295, 79.0, (932, 309), 24)]   # middle, radius of the white, pupil and the size to lift out
LDISC = np.hypot(XX - 793, YY - 311)
def soft(d): return np.clip(d + .5, 0, 1)                                     # d: px inside the edge
def lay(a, m, c):
    m = m[..., None]; a[..., :3] = a[..., :3] * (1 - m) + np.asarray(c, np.float32) * m
eye_m = [soft(88 - LDISC), soft(79 - np.hypot(XX - 956, YY - 295)) * soft(LDISC - 95)]
# the eyes without their pupils, and the pupils by themselves
base = A.copy(); rgb = A[..., :3].astype(np.uint8); hole = np.zeros((H, W), np.uint8); pups = []
for cx, cy, r, (x, y), k in EYES:
    cv2.circle(hole, (x, y), k, 255, -1)
    d = np.hypot(XX - x, YY - y); lum = A[..., :3].mean(-1); m = soft(k - 2 - d) * np.maximum(np.clip((200 - lum) / 120, 0, 1), soft(9 - np.hypot(XX - (x - 6), YY - (y - 9))) * soft(17 - d))
    pups.append(m)
y0, y1, x0, x1 = 180, 420, 680, 1060
base[y0:y1, x0:x1, :3] = cv2.inpaint(rgb[y0:y1, x0:x1], hole[y0:y1, x0:x1], 5, cv2.INPAINT_TELEA)
def moved(a, dx, dy): return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), flags=cv2.INTER_LINEAR)
# the jaw: from between the two rows of teeth down to his chin; it hangs from the left, so the right side drops furthest
JAW = np.array([(738, 640), (752, 628), (776, 609), (812, 600), (857, 601), (862, 606), (905, 604), (942, 603), (958, 601), (972, 612), (970, 640), (948, 650), (930, 654), (918, 676), (927, 702), (908, 742), (872, 760), (828, 758), (786, 750), (752, 726), (716, 698), (700, 690), (728, 660)], np.int32)
jm = np.zeros((H, W), np.uint8); cv2.fillPoly(jm, [JAW], 255, cv2.LINE_AA); jm = jm.astype(np.float32) / 255
drop = np.clip(.35 + .65 * (XX - 720) / 220, .35, 1)
def face(px, py, lidL, lidR, low, brow, jaw):
    a = base.copy()
    for (cx, cy, r, p, k), m, e in zip(EYES, pups, eye_m):
        dx, dy = (px, py) if k == 25 else (px * .85, py * .85)
        m2 = moved(m, dx, dy) * e; src = moved(A[..., :3], dx, dy); a[..., :3] = a[..., :3] * (1 - m2[..., None]) + src * m2[..., None]
    for (cx, cy, r, p, k), e, lid in zip(EYES, eye_m, (lidL, lidR)):
        u = np.clip((XX - cx) / r, -1, 1); arc = np.sqrt(1 - u * u) * r
        shade = np.clip((YY - (cy - r)) / (2 * r), 0, 1)[..., None]
        skin = np.array([190, 138, 188], np.float32) * (1 - shade) + np.array([142, 88, 140], np.float32) * shade
        if low > .02:
            y = cy + arc * (1 - 2 * low); lay(a, soft(YY - y) * e, skin * .92); lay(a, soft(3.5 - np.abs(YY - y)) * e, INK)
        if lid > .02:
            y = cy + arc * (2 * lid - 1) * (.86 if lid > .5 else 1)
            m = soft(y - YY) * e; a[..., :3] = a[..., :3] * (1 - m[..., None]) + skin * m[..., None]
            if lid > .9: m = soft(YY - y) * e; a[..., :3] = a[..., :3] * (1 - m[..., None]) + skin * .88 * m[..., None]
            y2 = cy + arc * (2 * lid * .62 - 1); lay(a, soft(2 - np.abs(YY - y2)) * e * .7 * (arc > r * .35), INK)
            lay(a, soft(5 - np.abs(YY - y)) * e, INK)
    if jaw > .5:
        d = jaw * drop; Yi = YY - d                                            # each column slides down by its own amount
        src = cv2.remap(a, XX, Yi, cv2.INTER_LINEAR); m = cv2.remap(jm, XX, Yi, cv2.INTER_LINEAR)
        line = np.interp(XX[0], [738, 752, 776, 812, 857, 862, 905, 958], [646, 630, 610, 600, 601, 606, 604, 602])[None, :]
        gap = jm * (XX < 960) * soft(line + d + 6 - YY); lay(a, gap, (58, 10, 22))
        a[..., 3] *= 1 - jm * (YY > 648) * (XX > 880)                          # where his chin was: it has gone down
        a[..., 3] = np.maximum(a[..., 3], gap * 255)
        if jaw > 14:                                                           # his tongue lies on the lower teeth
            ty = 606 + d; t = soft((1 - ((XX - 885) / 62) ** 2 - ((YY - ty - 8) / (.55 * jaw + 6)) ** 2) * 22) * gap; lay(a, t, INK)
            t = soft((1 - ((XX - 885) / 56) ** 2 - ((YY - ty - 8) / (.55 * jaw + 1)) ** 2) * 22) * gap; lay(a, t, (226, 96, 104))
        edge = soft(5 - np.abs(XX - (955 + .06 * (YY - 600)))) * (YY > 598) * (YY < 606 + d); lay(a, edge, INK); a[..., 3] = np.maximum(a[..., 3], edge * 255)
        top = soft(3 - np.abs(YY - np.interp(XX[0], [740, 776, 812, 857, 862, 950], [636, 609, 600, 601, 606, 603])[None, :])) * (XX > 745) * (XX < 955); lay(a, top, INK)
        o = m * src[..., 3] / 255; al = o + a[..., 3] / 255 * (1 - o)
        a[..., :3] = (src[..., :3] * o[..., None] + a[..., :3] * (a[..., 3] / 255 * (1 - o))[..., None]) / np.maximum(al, 1e-4)[..., None]; a[..., 3] = al * 255
    if abs(brow) > .5:
        w = np.clip(1.35 - np.hypot((XX - 780) / 130, (YY - 178) / 42), 0, 1); w = w * w * (3 - 2 * w) * np.clip((214 - YY) / 24, 0, 1)   # never the eye under it
        a = cv2.remap(a, XX, YY + brow * w, cv2.INTER_CUBIC)
    return np.clip(a, 0, 255).astype(np.uint8)
def save(a, path, h):
    f = a.astype(np.float32); f[..., :3] *= f[..., 3:] / 255
    f = np.dstack([np.asarray(Image.fromarray(f[..., c]).resize((round(W * h / H), h), Image.LANCZOS)) for c in range(4)])
    al = np.clip(f[..., 3:], 0, 255); f = np.dstack([np.clip(f[..., :3] / np.maximum(al / 255, 1e-3), 0, 255), al]).round().astype(np.uint8)
    Image.fromarray(f).save(path, compress_level=1)
if __name__ == '__main__':
    out, h = sys.argv[1], int(sys.argv[2]); os.makedirs(out, exist_ok=True)
    for n in sys.argv[3:]: save(face(*map(float, n.split(','))), f'{out}/{n}.png', h)
    print('faces:', len(sys.argv) - 3)
