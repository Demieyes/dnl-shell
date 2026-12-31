"""Full Service: the game's stills from the painted sheets in source/art (made in ChatGPT, 31 Dec 2026, prompts in source/prompts.json).
    python3 games/full-service/source/tools/make_assets.py        (from the repo root)"""
import cv2, numpy as np
from PIL import Image, ImageFilter
G = 'games/full-service/'; A = G + 'source/art/'; OUT = G + 'assets/'

def clean(path):
    """The sheet with its faint haze gone: the generator leaves specks at 1 to 5% round everything."""
    a = np.array(Image.open(path).convert('RGBA')).astype(np.float32); a[..., 3] = np.clip((a[..., 3] - 14) / 234, 0, 1) * 255
    return a.astype(np.uint8)

def pieces(path, join=9, least=2500, wide=0):
    """The separate things on a sheet, in reading order. `join`: px a loose drop or bubble may stand off and still belong."""
    a = clean(path); m = (a[..., 3] > 40).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((join, wide or join), np.uint8)))
    out = []
    for i in range(1, n):
        if st[i][4] < least: continue
        p = a.copy(); p[lab != i] = 0; im = Image.fromarray(p); out.append((cen[i], im.crop(im.getbbox())))
    return out

def grid(path, cols, rows, **k):
    W, H = Image.open(path).size; got = pieces(path, **k)
    return [max((im for (x, y), im in got if int(x * cols / W) == c and int(y * rows / H) == r), key=lambda im: im.width * im.height, default=None) for r in range(rows) for c in range(cols)]

def fit(im, box, size, at=(0.5, 0.5)):
    k = min(box[0] / im.width, box[1] / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    cv = Image.new('RGBA', size); cv.alpha_composite(im, (round((size[0] - im.width) * at[0]), round((size[1] - im.height) * at[1]))); return cv

def edge(im, px=5, color=(43, 16, 12)):
    """An even dark line round a symbol, so all eleven stand off the board the same way."""
    a = np.array(im); al = a[..., 3]; big = cv2.GaussianBlur(cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1,) * 2)), (3, 3), 0)
    under = np.zeros_like(a); under[..., :3] = color; under[..., 3] = big; u = Image.fromarray(under); u.alpha_composite(im); return u

if __name__ == '__main__':
    hi, lo, small = grid(A + '5.png', 3, 2, join=3), grid(A + '6.png', 3, 2, join=5), pieces(A + '17.png', join=3, wide=91)
    small = [im for _, im in sorted(small, key=lambda p: p[0][1])]; big = [im for _, im in sorted(pieces(A + '16.png', join=3, wide=91), key=lambda p: p[0][1])]
    print('signs', len(small), 'wins', len(big), 'symbols', [x and x.size for x in hi + lo])
    car = pieces(A + '18.png')[0][1]
    wild_word, fs_word, total, suds, mid, sup, full = small[:7]
    low = [x for x in lo if x]
    def word(sym, w, width, y):   # a raised word across the symbol (studio rule: the wild and the bonus symbol say what they are)
        w = w.resize((width, round(w.height * width / w.width)), Image.LANCZOS); sym.alpha_composite(w, ((512 - width) // 2, y - w.height // 2)); return sym
    syms = {'H1': (car, 500), 'H2': (hi[1], 492), 'H3': (hi[2], 470), 'H4': (hi[3], 484), 'L1': (low[0], 498), 'L2': (low[1], 476), 'L3': (low[2], 484), 'L4': (low[3], 480), 'L5': (low[4], 484)}
    for k, (im, s) in syms.items(): edge(fit(im, (s, s), (512, 512))).save(OUT + f'symbols/{k}.png')
    w = edge(fit(hi[4], (440, 440), (512, 512), (0.5, 0.1))); word(w, edge(fit(wild_word, (480, 190), (500, 210)), 3), 500, 418).save(OUT + 'symbols/W.png')
    s = edge(fit(hi[5], (500, 440), (512, 512), (0.5, 0.2)))
    # FREE over SPINS, so both words are big enough to read on a phone
    half = [im for _, im in sorted(pieces(A + '17.png', join=3), key=lambda p: (round(p[0][1] / 60), p[0][0]))][1:3]
    word(s, edge(fit(half[0], (300, 105), (314, 119)), 3), 314, 356); word(s, edge(fit(half[1], (380, 112), (394, 126)), 3), 394, 446); s.save(OUT + 'symbols/S.png')

    # the washed reel, one symbol wide and four tall, and the foam
    fx = [im for _, im in sorted(pieces(A + '9.png', join=7), key=lambda p: p[0][0])]; print('fx', [f.size for f in fx])
    fx[0].resize((360, 1440), Image.LANCZOS).save(OUT + 'symbols/wash.png')
    import os; os.makedirs(OUT + 'decor', exist_ok=True)
    for i, f in enumerate(fx[1:4]): fit(f, (290, 290), (300, 300)).save(OUT + f'decor/foam-{i + 1}.png')

    # scenes: the wide one keeps its roof and forecourt; both a little calmer behind the board is the shell's own work
    for n, wide, tall in (('base', '3', '4'), ('bonus', '14', '15')):
        im = Image.open(A + wide + '.png').convert('RGB'); h = round(im.width * 9 / 16); t = round((im.height - h) * 0.42)
        im.crop((0, t, im.width, t + h)).resize((2560, 1440), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)).save(OUT + f'backgrounds/{n}.jpg', quality=90)
        im = Image.open(A + tall + '.png').convert('RGB'); w9 = round(im.height * 9 / 16); l = (im.width - w9) // 2
        im.crop((l, 0, l + w9, im.height)).resize((1440, 2560), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)).save(OUT + f'backgrounds/{n}.portrait.jpg', quality=90)

    # frame: its opening is measured, and the numbers go in game.js frameArt
    f = clean(A + '8.png' if False else A + '7.png'); im = Image.fromarray(f); im = im.crop(im.getbbox()); a = np.array(im)[..., 3]; H, W = a.shape
    x0 = next(x for x in range(W // 2, 0, -1) if a[H // 2, x] > 30) + 1; x1 = next(x for x in range(W // 2, W) if a[H // 2, x] > 30)
    y0 = next(y for y in range(H // 2, 0, -1) if a[y, W // 2] > 30) + 1; y1 = next(y for y in range(H // 2, H) if a[y, W // 2] > 30)
    k = 1153 / (x1 - x0); ky = 922 / (y1 - y0); im = im.resize((round(W * k), round(H * ky)), Image.LANCZOS); p = Image.new('RGBA', (im.width + 24, im.height + 24)); p.paste(im, (12, 12)); im = p; im.save(OUT + 'frame/reels.png')  # (a margin, so no bolt is shaved by the picture's edge)
    print('frameArt size', im.size, 'window', [round(x0 * k) + 12, round(y0 * ky) + 12, 1153, 922])

    lg = Image.fromarray(clean(A + '8.png')); lg = lg.crop(lg.getbbox()); fit(lg, (1160, 590), (1200, 600)).save(OUT + 'titles/logo.png')
    fit(total, (940, 270), (1000, 300)).save(OUT + 'titles/total-win.png')
    for slot, im in ((1, suds), (7, mid), (8, sup), (3, full)): fit(im, (980, 280), (1000, 300)).save(OUT + f'titles/feature-{slot}.png')
    for tier, im in zip(('nice', 'amazing', 'epic', 'mega', 'insane', 'max'), big): fit(im, (1360, 470), (1400, 500)).save(OUT + f'banners/{tier}.png')
