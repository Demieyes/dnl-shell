"""The filmed win moves (source/live2/<id>.mp4, the symbol at 540 of 1024 on flat blue, a little under the middle) ->
assets/symbols/live/<id>.webp: 30 frames of 352 px, 6 across. Glow is taken off the blue as see-through light, not as a hard
edge, so fire lights up whatever is behind it. Run from the repo root: python3 .../key_clips.py [ids]
cuts below: the seconds of each clip that are used."""
import os, sys, cv2, numpy as np
from PIL import Image
S, OUT = 'games/hot-mess/source/live2/', 'games/hot-mess/assets/symbols/live/'; F, N, COLS = 352, 30, 6
CUTS = {'L1': (0.12, 3.55)}
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def key(f, bg):
    c = f.astype(np.float32); r, g, b = c[..., 2], c[..., 1], c[..., 0]; R, G, B = bg
    warm = smooth(((r - g) / np.maximum(r, 1) - .06) / .16) * smooth((r - 18) / 40) * (1 - smooth((g - 105) / 60))   # red and orange glow: no blue of its own
    a = warm * (1 - b / B) + (1 - warm) * (1 - np.maximum(0, b - np.maximum(g, r)) / (B - G)); a = np.clip((a - .035) / .965, 0, 1); a = np.maximum(a, 1 - smooth((np.maximum(np.maximum(r, g), b) - 55) / 45))   # the dark outline is solid
    q = np.maximum(a, 1e-3)[..., None]; fg = (np.dstack([r, g, b]) - (1 - a)[..., None] * np.array([R, G, B])) / q
    fg[..., 2] = np.minimum(fg[..., 2], warm * fg[..., 1] * .7 + (1 - warm) * np.maximum(fg[..., 0], fg[..., 1]) * 1.1); hot = smooth((fg[..., 0] - 120) / 80); fg[..., 1] = np.minimum(fg[..., 1], hot * fg[..., 0] * .97 + (1 - hot) * 255); fg = fg.clip(0, 255)
    h, w = a.shape; e = np.minimum(np.minimum(np.arange(w), w - 1 - np.arange(w))[None, :], np.minimum(np.arange(h) * .32, h - 1 - np.arange(h))[:, None]); a = a * smooth(e / 34)
    return np.dstack([fg * a[..., None], a * 255])     # colour already multiplied by its opacity, for clean shrinking
for i in sys.argv[1:] or sorted(p[:-4] for p in os.listdir(S) if p.endswith('.mp4')):
    cap = cv2.VideoCapture(f'{S}{i}.mp4'); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    bg = np.median(np.concatenate([x[:60, :60].reshape(-1, 3) for x in fr[::20]]), axis=0)[::-1]; t0, t1 = CUTS.get(i, (0, len(fr) / 24)); idx = np.linspace(t0 * 24, min(len(fr) - 1, t1 * 24), N).round().astype(int)
    sheet = np.zeros((F * (N // COLS), F * COLS, 4), np.uint8)
    for n, j in enumerate(idx):
        p = cv2.resize(key(fr[j], bg), (F, F), interpolation=cv2.INTER_AREA); al = p[..., 3:]; p[..., :3] = np.where(al > 0, p[..., :3] * 255 / np.maximum(al, 1), 0); y, x = n // COLS * F, n % COLS * F; sheet[y:y + F, x:x + F] = p.clip(0, 255)
    Image.fromarray(sheet).save(f'{OUT}{i}.webp', quality=82, method=5, exact=False); print(i, 'blue', bg, os.path.getsize(f'{OUT}{i}.webp') // 1024, 'KB')
