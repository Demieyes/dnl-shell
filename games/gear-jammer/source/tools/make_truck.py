"""The truck with its whole windshield and the trucker out of the driver's side window (Dylan, 25 Dec 2026: "should be out the side
windows not the windshield"). The clean left half of the painted cab is mirrored; he is cut from source/clips/first.png and stands
behind the exhaust stack, over the mirror. Called by make_assets.py. Writes decor/cab.webp and cab-solo.webp with him in them, the same two empty, and him alone (all 1170 x 867)."""
import cv2, numpy as np
from PIL import Image
W, H, AX, MAN, AT = 1170, 867, 449, 540, (686, -46)
def whole(src):
    c = np.array(src.convert('RGBA'))[:, :AX].astype(np.float32); y, x = np.mgrid[0:H, 0:AX].astype(np.float32)
    # the two panes meet in the middle: the left one is drawn wider and its pillar halved on the axis
    k = np.clip((x - 186) / (AX - 186), 0, 1); mx = np.where((y > 128) & (y < 324), np.where(x > 186, 186 + k * (420 - 186), x), x)
    c = cv2.remap(c, mx, y, cv2.INTER_LINEAR); o = np.zeros((H, W, 4), np.float32); o[:, :AX] = c; o[:, AX:AX * 2] = c[:, ::-1]; return o
def trucker():
    im = cv2.imread('source/clips/first.png'); m = np.full(im.shape[:2], cv2.GC_BGD, np.uint8)
    P = np.array([(55, 600), (60, 520), (120, 455), (180, 440), (250, 440), (225, 370), (260, 310), (325, 290), (270, 265), (275, 230), (330, 215), (400, 215), (450, 205), (520, 240), (575, 300), (580, 370), (600, 430), (620, 480), (720, 470), (745, 400), (655, 340), (680, 280), (730, 250), (800, 290), (875, 500), (860, 590), (700, 660), (640, 660), (610, 765), (530, 770), (530, 830), (430, 845), (350, 750), (80, 725)], np.int32)
    cv2.fillPoly(m, [P], cv2.GC_PR_FGD); inner = np.zeros_like(m); cv2.fillPoly(inner, [P], 1); m[cv2.erode(inner, np.ones((35, 35), np.uint8)) > 0] = cv2.GC_FGD
    cv2.setRNGSeed(3); cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); a = np.isin(m, (1, 3)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8); a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); # bits of the dark window left round him: solid dark lumps on his edge (his drawn outline is thinner than that)
    dark = cv2.morphologyEx(((im.max(2) < 62) & (a > 0) & (im[..., 1].astype(int) - np.maximum(im[..., 0], im[..., 2]).astype(int) < 5)).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))); edge = cv2.dilate(1 - a, np.ones((9, 9), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
    for k in range(1, n):
        if (edge[lab == k] > 0).any(): a[cv2.dilate((lab == k).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.2)
    return Image.fromarray(np.dstack([im[..., ::-1], (a * 255).astype(np.uint8)]), 'RGBA').resize((MAN, MAN), Image.LANCZOS)
def paste(q, at): o = np.zeros((H, W, 4), np.float32); q = np.array(q).astype(np.float32); y0 = max(0, at[1]); x1 = min(W, at[0] + q.shape[1]); part = q[y0 - at[1]:, :x1 - at[0]]; o[y0:y0 + part.shape[0], at[0]:x1] = part[:H - y0]; return o
def door(c):
    """the open top of his door under him: the hood's own red and stripes, a chrome sill, a dark outline"""
    out = np.float32([(790, 338), (1000, 338), (962, 478), (790, 505)]); src = np.float32([(162, 345), (246, 335), (246, 480), (162, 480)]); red = cv2.warpPerspective(c, cv2.getPerspectiveTransform(src[[1, 0, 3, 2]], out), (W, H), flags=cv2.INTER_CUBIC)
    S = 4; big = np.zeros((H * S // 2, W * S // 2, 4), np.uint8); k = S // 2; pt = lambda q: np.int32(np.array(q) * k)
    shape = [(788, 336), (1000, 336), (1006, 346), (968, 474), (952, 484), (788, 506)]; m = np.zeros(big.shape[:2], np.uint8); cv2.fillPoly(m, [pt(shape)], 255, cv2.LINE_AA); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    o = red.copy(); shade = np.clip(1.08 - (np.mgrid[0:H, 0:W][1] - 790) / 420, .55, 1.1)[..., None]; o[..., :3] = np.clip(o[..., :3] * shade, 0, 255); o[..., 3] = 255
    line = np.zeros(big.shape[:2], np.uint8); cv2.polylines(line, [pt(shape)], True, 255, 7 * k, cv2.LINE_AA); line = cv2.resize(line, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    y = np.mgrid[0:H, 0:W][0]; sill = np.clip((362 - y) / 1.5, 0, 1)[..., None] * m[..., None]; t = np.clip((y - 338) / 24, 0, 1)[..., None]; chrome = np.array([236, 240, 250]) * (1 - t) + np.array([112, 118, 150]) * t; chrome = chrome + 40 * np.sin((np.mgrid[0:H, 0:W][1] / 22))[..., None]; o[..., :3] = o[..., :3] * (1 - sill) + np.clip(chrome, 0, 255) * sill
    low = (np.abs(y - 363) < 2.5)[..., None] * m[..., None]; line = np.maximum(line, low); o[..., :3] = o[..., :3] * (1 - line) + np.array([24, 8, 10]) * line; o[..., 3] = np.maximum(m, line[..., 0]) * 255; return o
def under(top, below): a = top[..., 3:] / 255; b = below[..., 3:] / 255 * (1 - a); al = a + b; return np.dstack([(top[..., :3] * a + below[..., :3] * b) / np.maximum(al, 1e-3), al * 255])
def build(solo_src, up_src, out='assets/decor/'):
    plain, up = whole(solo_src), whole(up_src); D = door(plain); solo, up = under(plain, D), under(up, D); L = paste(trucker(), AT)
    front = np.zeros((H, W), np.float32); front[:366, :802] = 1; front[366:, :745] = 1; L[..., 3] *= 1 - front * (plain[..., 3] / 255); L[:, :745, 3] = 0
    pic = lambda q: Image.fromarray(q.clip(0, 255).astype(np.uint8), 'RGBA')
    for q, n in ((solo, 'cab-solo'), (up, 'cab')): pic(q).save(f'{out}{n}-empty.webp', quality=88, method=6); pic(under(L, q)).save(f'{out}{n}.webp', quality=88, method=6)
    pic(L).save(out + 'trucker.webp', quality=88, method=6); print('truck', W, H)
