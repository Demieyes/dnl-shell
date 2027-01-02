"""Seven Dead Husbands' symbols on one 440 canvas each, the backdrop's tint cleaned off their edges; the watch's hands lifted off its face.
    python3 prep.py <art folder>"""
import sys, json, os, cv2, numpy as np
A = sys.argv[1]; C = 440
M = {'H1': 'Regular/Emerald-Ring', 'H2': 'Regular/Poison', 'H3': 'Regular/Martini', 'H4': 'Regular/Pocket-Watch', 'L1': 'Regular/Pearls', 'L2': 'Regular/Rose', 'L3': 'Regular/Cigar', 'L4': 'Regular/Letter', 'S': 'Special/Bonus',
     'W1': 'Special/Banker', 'W2': 'Special/Hunter', 'W3': 'Special/Dancer', 'W4': 'Special/Driver', 'W5': 'Special/Magician', 'W6': 'Special/Strongman', 'W7': 'Special/Captain'}
def star(n=72):
    y, x = np.mgrid[:n, :n].astype(np.float32); x = (x - n / 2 + .5) / (n / 2); y = (y - n / 2 + .5) / (n / 2); d = np.sqrt(np.abs(x)) + np.sqrt(np.abs(y)); a = np.clip((1.0 - d) * n * .5, 0, 1); return np.dstack([np.full((n, n), v, np.float32) for v in (225, 250, 255)] + [a * 255])
def dot(n=28): y, x = np.mgrid[:n, :n].astype(np.float32) - n / 2 + .5; r = np.hypot(x, y); return np.dstack([np.full((n, n), 255, np.float32)] * 3 + [np.clip(n / 2 - 1 - r, 0, 1) * 255])
for k, f in M.items():
    p = cv2.imread(f'{A}/{f}.png', -1).astype(np.float32); h, w = p.shape[:2]; c = np.zeros((C, C, 4), np.float32); y, x = (C - h) // 2, (C - w) // 2; c[y:y + h, x:x + w] = p
    near = 1 - np.clip((cv2.distanceTransform((c[..., 3] > 128).astype(np.uint8), cv2.DIST_L2, 5) - 3) / 5, 0, 1); m = np.clip(np.minimum(c[..., 0], c[..., 2]) - c[..., 1] - 4, 0, None) * near * (k != 'L2'); c[..., 0] -= m; c[..., 2] -= m
    d = f'layers/{k}'; os.makedirs(d, exist_ok=True); L = []
    def save(n, q, x=0, y=0): cv2.imwrite(f'{d}/{n}.png', q.clip(0, 255).round().astype(np.uint8)); L.append({'file': n + '.png', 'name': n, 'x': x, 'y': y})
    if k == 'H4':
        cx, cy = 190, 258; yy, xx = np.mgrid[:C, :C]; r = np.hypot(xx - cx, yy - cy); dark = ((c[..., :3].max(2) < 120) & (r < 112)).astype(np.uint8); n, lab = cv2.connectedComponents(dark); hand = (lab == lab[cy + 8, cx - 11]) if lab[cy + 8, cx - 11] else None
        if hand is None or hand.sum() < 300: s = [(lab == i).sum() for i in range(1, n)]; hand = lab == 1 + int(np.argmax(s))
        gone = (cv2.dilate(hand.astype(np.uint8), np.ones((11, 11))) > 0) & (r < 109); ang = np.arctan2(yy - cy, xx - cx); face = c.copy()
        for t in (.24, -.24): src = np.dstack([cv2.remap(c[..., i], (cx + r * np.cos(ang + t)).astype(np.float32), (cy + r * np.sin(ang + t)).astype(np.float32), cv2.INTER_LINEAR) for i in range(3)]); ok = gone & (src.min(2) > 150); face[ok, :3] = src[ok]; gone &= ~ok
        face[gone, :3] = np.median(c[(r > 30) & (r < 75) & ~hand][:, :3], 0); tick = (c[..., :3].max(2) < 120) & (r > 84) & (r < 112) & ~hand; face[tick, :3] = c[tick, :3]
        save('body', face)
        def hand_(n_, tip, w):
            q = np.zeros((C * 4, C * 4), np.uint8); v = np.array(tip, float) - (cx, cy); l = np.hypot(*v); v /= l; nrm = np.array([-v[1], v[0]]); P = lambda s_, o_: ((np.array([cx, cy]) + v * s_ + nrm * o_) * 4).astype(int)
            cv2.fillPoly(q, [np.array([P(-12, w), P(l * .72, w * .8), P(l * .78, w * 1.7), P(l, 0), P(l * .78, -w * 1.7), P(l * .72, -w * .8), P(-12, -w)])], 255); g = cv2.resize(q, (C, C), interpolation=cv2.INTER_AREA).astype(np.float32); save(n_, np.dstack([np.full((C, C), 28.), np.full((C, C), 24.), np.full((C, C), 22.), g]).astype(np.float32))
        hand_('hour', (145, 188), 4.5); hand_('minute', (268, 190), 4); hub = c.copy(); hub[..., 3] = np.clip(14.5 - r, 0, 1) * 255; save('hub', hub)
    elif k == 'S':   # the lid cut off the box along its own dark outline; the box carried on behind it, in shadow
        edge = np.interp(np.arange(C), [0, 20, 155, 418, C], [244, 245, 324, 266.5, 262]); xx = np.arange(C)[None].repeat(C, 0); lid = np.clip(edge[:, None] - xx + .5, 0, 1).astype(np.float32); q = c.copy(); q[..., 3] *= lid
        box = c.copy(); mx = np.where(xx < edge[:, None] + 8, 2 * (edge[:, None] + 8) - xx, xx).astype(np.float32); box = np.dstack([cv2.remap(c[..., i], mx, np.arange(C, dtype=np.float32)[:, None].repeat(C, 1), cv2.INTER_LINEAR) for i in range(4)])
        far = np.clip((edge[:, None] - xx) / 60, 0, 1); box[..., :3] *= (1 - .55 * far)[..., None]; box[..., 3] *= (xx > edge[:, None] - 74) * (np.arange(C)[:, None] > 44) * (np.arange(C)[:, None] < 410); save('box', box); save('body', q)
    else: save('body', c)
    save('star', star(), 184, 184); save('dot', dot(), 206, 206)
    json.dump({'width': C, 'height': C, 'layers': L}, open(f'{d}/layers.json', 'w'))
