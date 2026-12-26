"""The filmed win moves (source/live2/<id>.mp4, on flat blue, magenta or red; make_first_frames.py has each one's layout) ->
assets/symbols/live/<id>.webp: 30 frames of 352 px, 6 across. Glow is taken off the blue as see-through light, not as a hard
edge, so fire lights up whatever is behind it. Run from the repo root: python3 .../key_clips.py [ids]
cuts below: the seconds of each clip that are used."""
import os, sys, cv2, numpy as np
from PIL import Image
S, OUT = 'games/hot-mess/source/live2/', 'games/hot-mess/assets/symbols/live/'; F, N, COLS = 352, 30, 6
# the seconds of each clip that are used; no second number: until it has settled
CUTS = {'L1': (0.12, 3.55), 'L2': (0.75,), 'L3': (0.1,), 'L4': (0.3,), 'L5': (0.85,), 'H1': (1.05,), 'H2': (0.3,), 'H3': (0.15,), 'H4': (0.9,), 'M': (1.0,), 'S': (0.45,)}
# soft light over the flat colour comes out grey: it gets the effect's own colour back, and fades out round, never square
GLOW = {'L2': (120, 205, 255), 'L3': (255, 205, 30), 'L5': (255, 176, 20), 'H4': (255, 190, 50), 'M': (255, 140, 30)}
EXTRA = {}  # {id: [(from, to)]}: seconds left out of the middle
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def key(f, bg, glow=None):
    c = f.astype(np.float32); r, g, b = c[..., 2], c[..., 1], c[..., 0]; R, G, B = bg
    if B > 200 and R < 100: ex, ref, blue = b - np.maximum(g, r), B - max(G, R), True
    elif B > 200: ex, ref, blue = np.minimum(r, b) - g, min(R, B) - G, False
    else: ex, ref, blue = r - np.maximum(g, b), R - max(G, B), False
    warm = smooth(((r - g) / np.maximum(r, 1) - .2) / .2) * smooth((r - 18) / 40) * (1 - smooth((g - 105) / 60)) if blue else np.zeros_like(r)   # red and orange glow: no blue of its own
    a = warm * (1 - b / max(B, 1)) + (1 - warm) * (1 - np.maximum(0, ex - 16) / (ref - 16)); a = np.clip((a - .05) / .95, 0, 1); a = np.maximum(a, 1 - smooth((np.maximum(np.maximum(r, g), b) - 55) / 45))   # the dark outline is solid
    q = np.maximum(a, 1e-3)[..., None]; fg = (np.dstack([r, g, b]) - (1 - a)[..., None] * np.array([R, G, B])) / q
    if blue: fg[..., 2] = np.minimum(fg[..., 2], warm * fg[..., 1] * .7 + (1 - warm) * np.maximum(fg[..., 0], fg[..., 1]) * 1.1); hot = smooth((fg[..., 0] - 120) / 80); fg[..., 1] = np.minimum(fg[..., 1], hot * fg[..., 0] * .97 + (1 - hot) * 255)
    elif B > 200: fg[..., 0] = np.minimum(fg[..., 0], fg[..., 1] * 1.04 + 4)      # ice: nothing in it is redder than it is green
    else: fg[..., 0] = np.minimum(fg[..., 0], np.maximum(fg[..., 1], fg[..., 2]) * 1.02 + 6)
    fg = fg.clip(0, 255)
    h, w_ = a.shape
    if glow:
        # a pixel that is only the flat colour with light in it lies on the line from that colour to the light's: how far along
        # the line it sits is how strong the light is there, and the light keeps its own pure colour
        px = np.dstack([r, g, b]); base = np.array([R, G, B], np.float32); best = np.full(a.shape, 1e9, np.float32); share = np.zeros_like(a)
        for col in (np.array(glow, np.float32), np.array(glow) * .5 + 127, np.array([255., 255., 255.])):
            d = col - base; t = ((px - base) @ d) / (d @ d); res = np.linalg.norm(px - base - t[..., None] * d, axis=2); take = res < best; best = np.where(take, res, best); share = np.where(take, t, share)
        share = cv2.GaussianBlur(share.astype(np.float32), (5, 5), 0); w = cv2.GaussianBlur(((1 - smooth((best - 26) / 26)) * (1 - smooth((share - .62) / .2))).astype(np.float32), (3, 3), 0)
        yy, xx = np.mgrid[0:h, 0:w_]; rr = np.hypot((xx - w_ / 2) / (w_ / 2), (yy - h * .53) / (h / 2)); lit = np.clip((share - .03) / .97, 0, 1) * (1 - smooth((rr - .45) / .5))
        a = a * (1 - w) + lit * w; fg = fg * (1 - w)[..., None] + np.array(glow) * w[..., None]
    e = np.minimum(np.minimum(np.arange(w_), w_ - 1 - np.arange(w_))[None, :], np.minimum(np.arange(h) * .32, h - 1 - np.arange(h))[:, None]); a = a * smooth(e / 34)
    return np.dstack([fg * a[..., None], a * 255])     # colour already multiplied by its opacity, for clean shrinking
for i in sys.argv[1:] or sorted(p[:-4] for p in os.listdir(S) if p.endswith('.mp4')):
    cap = cv2.VideoCapture(f'{S}{i}.mp4'); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    bg = np.median(np.concatenate([x[:60, :60].reshape(-1, 3) for x in fr[:3]]), axis=0)[::-1]; cut = CUTS.get(i, (0,))
    if len(cut) < 2: last = fr[-1].astype(np.int16); mv = [n for n, x in enumerate(fr) if (np.abs(x.astype(np.int16) - last).max(axis=2) > 60).mean() > .0025]; cut = (cut[0], (mv[-1] + 3) / 24)
    t0, t1 = cut; use = [n for n in range(int(t0 * 24), min(len(fr), int(t1 * 24) + 1)) if not any(p <= n / 24 < q for p, q in EXTRA.get(i, []))]; idx = [use[int(round(v))] for v in np.linspace(0, len(use) - 1, N)]; print(i, 'uses', round(t0, 2), round(t1, 2), end=' ')
    sheet = np.zeros((F * (N // COLS), F * COLS, 4), np.uint8)
    for n, j in enumerate(idx):
        p = cv2.resize(key(fr[j], bg, GLOW.get(i)), (F, F), interpolation=cv2.INTER_AREA); al = p[..., 3:]; p[..., :3] = np.where(al > 0, p[..., :3] * 255 / np.maximum(al, 1), 0); y, x = n // COLS * F, n % COLS * F; sheet[y:y + F, x:x + F] = p.clip(0, 255)
    Image.fromarray(sheet).save(f'{OUT}{i}.webp', quality=82, method=5, exact=False); print(i, 'blue', bg, os.path.getsize(f'{OUT}{i}.webp') // 1024, 'KB')
