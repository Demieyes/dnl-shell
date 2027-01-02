"""Seven Dead Husbands: the painted lettering, signs, number sheet and curtains, sized for the shell.
    python3 games/seven-dead-husbands/source/tools/make_lettering.py <lettering folder>   (SevenDeadHusbands-Lettering-2.zip, unpacked)"""
import os, sys
import cv2, numpy as np
S, G = sys.argv[1], 'games/seven-dead-husbands/assets/'
rd = lambda f: cv2.imread(f'{S}/{f}', -1).astype(np.float32)
def wr(f, p, q=92): os.makedirs(os.path.dirname(G + f), exist_ok=True); cv2.imwrite(G + f, p.clip(0, 255).round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q])
def trim(p, a=8): ys, xs = np.where(p[..., 3] > a); return p[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def size(p, k):
    q = p.copy(); q[..., :3] *= q[..., 3:] / 255; q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).clip(0, 255); q[..., :3] /= np.maximum(q[..., 3:] / 255, 1e-3); return q.clip(0, 255)
def on(p, w, h, k=1.0, top=None):
    q = size(p, min(w * k / p.shape[1], h * k / p.shape[0])); o = np.zeros((h, w, 4), np.float32); x = (w - q.shape[1]) // 2; y = (h - q.shape[0]) // 2 if top is None else top; o[y:y + q.shape[0], x:x + q.shape[1]] = q; return o
# the letters grow with the win: each title stands a little larger than the last
for n, w in (('nice', .62), ('amazing', .84), ('epic', .9), ('mega', .94), ('insane', .97), ('max', 1)): wr(f'banners/{n}.png', on(trim(rd(f'Transparent/win-{n}.png')), 1400, 500, w))
for n, f in (('coffins', 'feature-1'), ('road', 'feature-4'), ('lastcall', 'feature-5'), ('funeral', 'feature-7'), ('wake', 'feature-8'), ('will', 'feature-9'), ('funeral', 'tier-3'), ('wake', 'tier-4'), ('plot', 'tier-5'), ('total', 'total-win')):
    p = trim(rd(f'Transparent/name-{n}.png')); wr(f'titles/{f}.png', on(p, 1000, 460 if f.startswith('tier') else 300))
for f, t, w in (('sign-max', 'ui/sign-max.webp', 1000), ('tag-1', 'ui/tag-1.webp', 800), ('tag-2', 'ui/tag-2.webp', 800), ('sign-skip', 'ui/skip.webp', 640)):
    p = trim(rd(f'Transparent/{f}.png')); wr(t, size(p, w / p.shape[1]))
# the number sheet, packed close, 200 high, every digit on one line
d = rd('Transparent/digits.png'); c = d.shape[1] // 15; cuts = {}; cells = [d[:, i * c:(i + 1) * c] for i in range(15)]; ys = [np.where(p[..., 3] > 8)[0] for p in cells]; y0, y1 = min(y.min() for y in ys), max(y.max() for y in ys) + 1; k = 192 / (y1 - y0); x = 4; row = []
for ch, p in zip('0123456789.,x+$', cells):
    xs = np.where(p[..., 3] > 8)[1]; q = size(p[y0:y1, xs.min():xs.max() + 1], k); cuts[ch] = (x, q); x += q.shape[1] + 4
o = np.zeros((200, x, 4), np.float32); out = []
for ch, (x0, q) in cuts.items():
    o[4:4 + q.shape[0], x0:x0 + q.shape[1]] = q; r = np.where(q[..., 3] > 8)[0]; out.append(f"{ch if ch.isdigit() or ch == 'x' else repr(ch)}: [{x0}, {4 + r.min()}, {q.shape[1]}, {r.max() + 1 - r.min()}]")
wr('ui/digits.png', o); print(f'digits: {{ width: {x}, height: 200, glyphs: {{ {", ".join(out)} }} }},')
for f, t in (('curtains-wide', 'decor/curtains.webp'), ('curtains-tall', 'decor/curtains.portrait.webp')): wr(t, rd(f'Curtains/{f}.png')[..., :3], 90)
# the films' frame on the title screen: the game's own frame, its corners and rails drawn small (a nine-slice, 150 of 400)
f = rd('../../dnl-shell/' + G + 'frame/reels.png') if os.path.exists(f'{S}/../../dnl-shell/{G}frame/reels.png') else cv2.imread(G + 'frame/reels.png', -1).astype(np.float32)
H, W = f.shape[:2]; o = np.zeros((400, 400, 4), np.float32); a = 150; o[:a, :a] = f[:a, :a]; o[:a, -a:] = f[:a, -a:]; o[-a:, :a] = f[-a:, :a]; o[-a:, -a:] = f[-a:, -a:]; m = W // 2 - 50; o[:a, a:-a] = f[:a, m:m + 100]; o[-a:, a:-a] = f[-a:, m:m + 100]; m = H // 2 - 50; o[a:-a, :a] = f[m:m + 100, :a]; o[a:-a, -a:] = f[m:m + 100, -a:]; wr('ui/deck-frame.webp', o)
