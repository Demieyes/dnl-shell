"""Seven Dead Husbands: the menu's pictures, from the game's own paintings and her own rig's poses.
    python3 games/seven-dead-husbands/source/tools/make_cards.py <poses folder>   (film.mts "<clip>:<s>" at scale 1, 1400 x 1700, her at 700,1660)"""
import sys; import cv2, numpy as np
G = 'games/seven-dead-husbands/assets/'; P = sys.argv[1]
def rd(f): return cv2.imread(f, -1).astype(np.float32)
def trim(p): ys, xs = np.where(p[..., 3] > 8); return p[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
# a husband's plaque never stands empty: his multiplier in the game's painted numbers
def plate(p, n):
    import re; d = rd(f'{G}ui/digits.png'); cut = {a.strip("'"): list(map(int, b.split(','))) for a, b in re.findall(r"('.'|\w): \[([\d, ]+)\]", re.search(r'digits: \{(.*)\}', open('games/seven-dead-husbands/game.js').read()).group(1))}
    gs = [d[y:y + h, x:x + w] for x, y, w, h in (cut[c] for c in 'x' + str(n))]; H = max(g.shape[0] for g in gs); o = np.zeros((H, sum(g.shape[1] for g in gs), 4), np.float32); at = 0
    for g in gs: o[H - g.shape[0]:, at:at + g.shape[1]] = g; at += g.shape[1]
    q = p.copy(); cv = q[..., :3]; h = p.shape[0] * .15; put(cv, o, h, p.shape[1] / 2, p.shape[0] * .895); return q
M = {1: 10, 2: 5, 3: 3, 4: 25, 5: 5, 6: 100, 7: 10}
sym = lambda n: plate(husband(n), M[int(n[1])]) if n[0] == 'W' else husband(n)
husband = lambda n: trim(rd(f'{G}symbols/{n}.png') if n in ('H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'S') else rd(f'/home/claude/llm2d/subjects/widow_symbols/layers/{n}/body.png'))
def put(cv, p, h, x, y, turn=0):
    k = h / p.shape[0]; q = p.copy(); q[..., :3] *= q[..., 3:] / 255; w = round(p.shape[1] * k); q = cv2.resize(q, (w, round(h)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    if turn: d = int(np.hypot(*q.shape[:2])) + 4; b = np.zeros((d, d, 4), np.float32); oy, ox = (d - q.shape[0]) // 2, (d - q.shape[1]) // 2; b[oy:oy + q.shape[0], ox:ox + q.shape[1]] = q; q = cv2.warpAffine(b, cv2.getRotationMatrix2D((d / 2, d / 2), turn, 1), (d, d), flags=cv2.INTER_CUBIC).clip(0, 255)
    x, y = round(x - q.shape[1] / 2), round(y - q.shape[0] / 2); H, W = cv.shape[:2]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + q.shape[1], W), min(y + q.shape[0], H); q = q[y0 - y:y1 - y, x0 - x:x1 - x]; r = cv[y0:y1, x0:x1]; r[:] = r * (1 - q[..., 3:] / 255) + q[..., :3]
def scene(n, x, y, w, k=.8): p = rd(f'{G}backgrounds/{n}.jpg')[..., :3]; h = round(w * 760 / 720); return cv2.resize(p[y:y + h, x:x + w], (720, 760), interpolation=cv2.INTER_AREA) * k
pose = lambda n: trim(rd(f'{P}/{n}.png'))
def coffins(): cv = scene('base', 60, 0, 1100); put(cv, sym('S'), 420, 390, 290, -4); put(cv, sym('S'), 330, 150, 380, 12); put(cv, sym('S'), 330, 610, 390, -14); return cv
def road(): cv = scene('base', 1300, 120, 1100); put(cv, sym('W4'), 230, 110, 150, 8); put(cv, sym('W1'), 250, 600, 440, -7); put(cv, pose('pour'), 980, 300, 530); return cv
def last(): cv = scene('base', 60, 0, 1100); [put(cv, sym(f'W{w}'), h, x, y, t) for w, h, x, y, t in ((2, 250, 120, 180, 9), (3, 250, 600, 180, -9), (7, 260, 110, 440, 6), (5, 260, 612, 440, -6), (6, 340, 360, 300, 0))]; return cv
def funeral(): cv = scene('bonus', 0, 60, 1180, .95); put(cv, sym('W7'), 270, 590, 400, -6); put(cv, pose('idle'), 980, 260, 530); return cv
def wake(): cv = scene('bonus', 1380, 60, 1180, .95); put(cv, pose('laugh'), 980, 340, 530); [put(cv, sym(f'W{w}'), 230, x, y, t) for w, x, y, t in ((5, 610, 150, -8), (2, 625, 400, 6), (3, 95, 330, 8))]; return cv
def will(): cv = scene('base', 1300, 120, 1100); put(cv, sym('L4'), 400, 360, 300, 5); put(cv, sym('H2'), 250, 130, 440, 10); put(cv, sym('H1'), 220, 610, 450, -8); return cv
for slot, f in ((1, coffins), (4, road), (5, last), (7, funeral), (8, wake), (9, will)):
    im = f().clip(0, 255).astype(np.uint8); cv2.imwrite(f'{G}cards/deck-{slot}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 92]); s = cv2.resize(im[60:510], (640, 400), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{G}cards/feature-{slot}.jpg', s, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if slot in (4, 7): cv2.imwrite(f'{G}cards/callout-{1 if slot == 4 else 2}.jpg', s, [cv2.IMWRITE_JPEG_QUALITY, 92])
i = pose('idle'); o = np.zeros((1600, 900, 4), np.float32); k = 1420 / i.shape[0]; cv = np.zeros((1600, 900, 3), np.float32); q = i.copy(); q[..., :3] *= q[..., 3:] / 255; q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); q[..., :3] /= np.maximum(q[..., 3:] / 255, 1e-3); x = (900 - q.shape[1]) // 2; o[170:170 + q.shape[0], max(x, 0):max(x, 0) + min(q.shape[1], 900)] = q[:, max(-x, 0):max(-x, 0) + 900]; cv2.imwrite(f'{G}character/poster.png', o.clip(0, 255).astype(np.uint8))
