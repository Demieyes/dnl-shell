"""The truck with its whole windshield and the trucker out of the driver's side window (Dylan, 25 Dec 2026: "should be out the side
windows not the windshield"). The clean left half of the painted cab is mirrored; he is cut from source/clips/first.png and stands
leaning out behind the exhaust stack, the door shut (from the front its side is not seen). Called by make_assets.py. Writes decor/cab.webp and cab-solo.webp with him in them, the same two empty, and him alone (its right 480 x 480)."""
import cv2, numpy as np
from PIL import Image
W, H, AX, MAN, AT, LEAN = 1170, 867, 449, 590, (630, -10), -24
def whole(src):
    c = np.array(src.convert('RGBA'))[:, :AX].astype(np.float32); y, x = np.mgrid[0:H, 0:AX].astype(np.float32)
    cv2.fillPoly(c, [np.array([(168, 0), (124, 0), (131, 8), (139, 18), (146, 30), (168, 30)], np.int32)], (0, 0, 0, 0))  # scraps of the trailer beside the pipe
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
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8)
    # a dark outline all round, as the rest of the drawing has: it also finishes the hem where the door used to cover him
    wide = cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))).astype(np.float32), (0, 0), 1.2); a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.2); im = (im * a[..., None] + np.array([12, 9, 26]) * (1 - a[..., None])).astype(np.uint8); a = wide
    return Image.fromarray(np.dstack([im[..., ::-1], (a * 255).astype(np.uint8)]), 'RGBA').resize((MAN, MAN), Image.LANCZOS).rotate(LEAN, expand=True, resample=Image.BICUBIC)
def paste(q, at): o = np.zeros((H, W, 4), np.float32); q = np.array(q).astype(np.float32); y0 = max(0, at[1]); x1 = min(W, at[0] + q.shape[1]); part = q[y0 - at[1]:, :x1 - at[0]]; o[y0:y0 + part.shape[0], at[0]:x1] = part[:H - y0]; return o
def under(top, below): a = top[..., 3:] / 255; b = below[..., 3:] / 255 * (1 - a); al = a + b; return np.dstack([(top[..., :3] * a + below[..., :3] * b) / np.maximum(al, 1e-3), al * 255])
def build(solo_src, up_src, out='assets/decor/'):
    plain, up = whole(solo_src), whole(up_src); m = trucker(); L = paste(m, (AT[0] - (m.width - MAN) // 2, AT[1] - (m.height - MAN) // 2))
    for q in (plain, up): q[130:366, 799:, 3] = 0  # his mirror would stand in front of his face
    L[..., 3] *= 1 - plain[..., 3] / 255; L[:, :745, 3] = 0
    pic = lambda q: Image.fromarray(q.clip(0, 255).astype(np.uint8), 'RGBA')
    for q, n in ((plain, 'cab-solo'), (up, 'cab')): pic(q).save(f'{out}{n}-empty.webp', quality=88, method=6); pic(under(L, q)).save(f'{out}{n}.webp', quality=88, method=6)
    pic(L[:480, 690:]).save(out + 'trucker.webp', quality=88, method=6); print('truck', W, H)
