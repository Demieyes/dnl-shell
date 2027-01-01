"""Ribbit Ronin: the painted pictures (made in Dylan's ChatGPT, 1 Jan 2027; the originals are not in the repo) cut and sized for the shell.
    python3 games/ribbit-ronin/source/tools/make_assets.py <folder with the originals> [scenes symbols frame titles]"""
import os, sys
import cv2, numpy as np
SRC, G = sys.argv[1], 'games/ribbit-ronin/assets/'
def rd(f, mode=-1): p = cv2.imread(f'{SRC}/{f}', mode); assert p is not None, f; return p
def wr(f, p, q=92): os.makedirs(os.path.dirname(G + f), exist_ok=True); cv2.imwrite(G + f, p, [cv2.IMWRITE_JPEG_QUALITY, q]); print(f, p.shape[1::-1])
def grow(p, w, h):
    """flat ink art drawn up: enlarged in two steps, its edges pulled tight again after each, so lines stay lines"""
    while p.shape[1] < w:
        s = min(1.6, w / p.shape[1]); p = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); b = cv2.bilateralFilter(p, 5, 24, 2); soft = cv2.GaussianBlur(b, (0, 0), 1.5 * s); p = np.clip(b.astype(np.float32) * 1.85 - soft.astype(np.float32) * .85, 0, 255); lo, hi = cv2.erode(b, np.ones((3, 3))), cv2.dilate(b, np.ones((3, 3))); p = np.clip(p, lo, hi).astype(np.uint8)
    return cv2.resize(p, (w, h), interpolation=cv2.INTER_AREA)
def crop(p, ratio, at):
    h, w = p.shape[:2]
    if w / h > ratio: nw = round(h * ratio); x = round((w - nw) * at); return p[:, x:x + nw]
    nh = round(w / ratio); y = round((h - nh) * at); return p[y:y + nh]
def trim(p, a=8): ys, xs = np.where(p[..., 3] > a); return p[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def fit(p, w, h, fill=1.0):
    """whole picture in the middle of a w x h canvas"""
    p = p.astype(np.float32); p[..., :3] *= p[..., 3:] / 255; s = min(w * fill / p.shape[1], h * fill / p.shape[0]); q = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC).clip(0, 255)
    o = np.zeros((h, w, 4), np.float32); y, x = (h - q.shape[0]) // 2, (w - q.shape[1]) // 2; o[y:y + q.shape[0], x:x + q.shape[1]] = q; o[..., :3] /= np.maximum(o[..., 3:] / 255, 1e-3); return o.clip(0, 255).round().astype(np.uint8)
def scenes():
    wr('backgrounds/base.jpg', grow(crop(rd('rr-scene.png', 1), 16 / 9, .5), 2560, 1440)); wr('backgrounds/bonus.jpg', grow(crop(rd('ribbit-bonus-wide.png', 1), 16 / 9, .55), 2560, 1440))
    for n in ('base', 'bonus'): wr(f'backgrounds/{n}.portrait.jpg', grow(crop(rd(f'ribbit-{n}-portrait.png', 1), 9 / 16, .5), 1440, 2560))
SIZE = {'H1': .98, 'H2': .96, 'H3': .96, 'H4': .96, 'L1': .9, 'L2': .9, 'L3': .9, 'L4': .9, 'L5': .9, 'W': 1, 'S': 1}
def symbols():
    p = rd('ribbit-wild-bonus.png'); on = (p[..., 3] > 24).any(0); xs = np.flatnonzero(on); gap = np.flatnonzero(~on[xs[0]:xs[-1]]) + xs[0]; mid = int(np.median(gap)); two = {'W': p[:, :mid], 'S': p[:, mid:]}   # (the wild and the bonus symbol, drawn side by side)
    for n, k in SIZE.items():
        if n in two: wr(f'symbols/{n}.png', fit(trim(two[n]), 512, 512, k)); continue
        f = f'cut/{n}.png'; wr(f'symbols/{n}.png', fit(trim(rd(f)), 512, 512, k))
def frame():
    f = rd('rr-frame3.png'); ys, xs = np.where(f[..., 3] > 8); x0, y0 = xs.min(), ys.min(); p = cv2.copyMakeBorder(trim(f), 8, 8, 8, 8, cv2.BORDER_CONSTANT); wr('frame/reels.png', p); print('frameArt: size', p.shape[1::-1], 'window', [140 - x0, 242 - y0, 1224, 1020])
def rows(f, n):
    """a picture of n things, one under the other, cut apart where nothing is drawn"""
    p = rd(f); on = (p[..., 3] > 24).any(1); edge = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); runs = [(a, b) for a, b in zip(edge[::2], edge[1::2]) if b - a > 12]
    while len(runs) > n: i = min(range(len(runs) - 1), key=lambda i: runs[i + 1][0] - runs[i][1]); runs[i:i + 2] = [(runs[i][0], runs[i + 1][1])]
    assert len(runs) == n, runs; return [trim(p[a:b]) for a, b in runs]
def titles():
    wr('titles/logo.png', fit(trim(rd('rr-logo.png')), 1200, 800))
    for f, names in (('ribbit-wins-1.png', ('nice', 'amazing', 'epic')), ('ribbit-wins-2.png', ('mega', 'insane', 'max'))):
        for n, p in zip(names, rows(f, 3)): wr(f'banners/{n}.png', fit(p, 1400, 500, .97))
    total, free, buy = rows('ribbit-wins-3.png', 3); wr('titles/total-win.png', fit(total, 1000, 300)); wr('titles/free-spins.png', fit(free, 1000, 300)); wr('titles/buy-bonus.png', fit(buy, 1000, 300))
def signs():
    """the title screen's three painted labels, and the menu's frame (the board's own corners and beams, squared up)"""
    for p, n, w in zip(rows('ribbit-signs.png', 3), ('sign-max', 'tag-1', 'tag-2'), (1100, 760, 760)): cv2.imwrite(f'{G}ui/{n}.webp', cv2.resize(p, (w, round(p.shape[0] * w / p.shape[1])), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 95]); print(n)
    f = cv2.imread(G + 'frame/reels.png', -1); H, W = f.shape[:2]; S = 200; o = np.zeros((400, 400, 4), np.uint8); c = lambda x, y, w=S, h=S, W2=150, H2=150: cv2.resize(f[y:y + h, x:x + w], (W2, H2), interpolation=cv2.INTER_AREA)
    o[:150, :150] = c(0, 0); o[:150, 250:] = c(W - S, 0); o[250:, :150] = c(0, H - S); o[250:, 250:] = c(0, H - S)[:, ::-1]; o[:150, 150:250] = c(S, 0, 133, S, 100, 150); o[250:, 150:250] = c(S, H - S, 133, S, 100, 150); o[150:250, :150] = c(0, S, S, 133, 150, 100); o[150:250, 250:] = c(W - S, S, S, 133, 150, 100)
    cv2.imwrite(G + 'ui/deck-frame.webp', o, [cv2.IMWRITE_WEBP_QUALITY, 95])
def skip():
    p = trim(rd('ribbit-skip.png')); n = max(p.shape[:2]); o = np.zeros((n, n, 4), np.uint8); y, x = (n - p.shape[0]) // 2, (n - p.shape[1]) // 2; o[y:y + p.shape[0], x:x + p.shape[1]] = p
    cv2.imwrite(G + 'ui/skip.webp', cv2.resize(o, (480, 480), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 95]); print('ui/skip.webp')
def names():
    got = dict(zip(('swamp', 'double', 'rage', 'lily', 'moon', 'hunt', 'triple', 'five'), rows('ribbit-names-1.png', 4) + rows('ribbit-names-2.png', 4))); got['max'], got['scroll'] = rows('ribbit-names-3.png', 2)
    for n, k in {1: 'lily', 2: 'moon', 3: 'hunt', 4: 'triple', 5: 'five', 6: 'max', 7: 'swamp', 8: 'double', 9: 'scroll'}.items(): wr(f'titles/feature-{n}.png', fit(got[k], 1000, 300))
    for n, k in {3: 'swamp', 4: 'double', 5: 'rage'}.items(): wr(f'titles/tier-{n}.png', fit(got[k], 1000, 460))
def digits():
    """the painted win numbers: one strip, and the line for game.js"""
    import re
    lines = rows('ribbit-numbers.png', 4); order = ['012345', '6789.,', '$€£¥x+', 'ACMRSGUDTB']; full = rd('ribbit-numbers.png'); on = (full[..., 3] > 24).any(1); edge = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); runs = [(a, b) for a, b in zip(edge[::2], edge[1::2]) if b - a > 40]; assert len(runs) == 4, runs
    H = 200; K = (H - 24) / max(b - a for a, b in runs[:2]); x, out, cuts = 4, [], {}
    for (a, b), chars in zip(runs, order):
        row = full[a:b]; xo = (row[..., 3] > 24).any(0); e = np.flatnonzero(np.diff(np.r_[0, xo.astype(int), 0])); g = [(p, q) for p, q in zip(e[::2], e[1::2]) if q - p > 10]; assert len(g) == len(chars), (chars, g)
        for (p, q), ch in zip(g, chars):
            c = row[:, p:q].astype(np.float32); c[..., :3] *= c[..., 3:] / 255; k = K * (.9 if ch in 'x+' else 1); c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).clip(0, 255); ys = np.where(c[..., 3].max(1) > 8)[0]; c = c[ys.min():ys.max() + 1]
            foot = 12 + (b - a) * K; y = round(foot - c.shape[0]) if ch != ',' else round(foot - c.shape[0] + 12 * K); y = round((H - c.shape[0]) / 2) if ch in 'x+' else min(max(2, y), H - c.shape[0] - 1); c[..., :3] /= np.maximum(c[..., 3:] / 255, 1e-3); out.append((c.clip(0, 255).astype(np.uint8), x, y)); cuts[ch] = [x, y, c.shape[1], c.shape[0]]; x += c.shape[1] + 4
    s = np.zeros((H, x, 4), np.uint8)
    for c, a, t in out: s[t:t + c.shape[0], a:a + c.shape[1]] = c
    wr('ui/digits.png', s); line = f"\tdigits: {{ width: {x}, height: {H}, glyphs: {{ " + ', '.join(f"{k if k.isalnum() else repr(k)}: {v}" for k, v in cuts.items()) + ' } },\n'; p = 'games/ribbit-ronin/game.js'; t = open(p).read(); t, n = re.subn(r'\tdigits: \{ width.*\n', lambda _: line, t); assert n == 1; open(p, 'w').write(t)
if __name__ == '__main__':
    for n in sys.argv[2:] or ('scenes', 'symbols', 'frame', 'titles', 'names', 'digits', 'signs', 'skip'): globals()[n]()
