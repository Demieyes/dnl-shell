"""Full Service: the soapy water that comes up the waiting reels in a tease, from Cauldron Queen's make_brew.py in this game's colours.
The brew that boils up the waiting reels (TeaseBrew.svelte), painted by numbers: decor/brew.webp, a repeating 512 px square of rolling
liquid, and decor/brew-bits.webp, 1024 x 512: three foam heaps (0, 256, 512), a glass bubble (768, 0), a drop (896, 0), soft light (768, 256)
and a fade, light at the top (1008, 256).   python3 source/tools/make_suds.py (from the game's folder)"""
import numpy as np, cv2
from PIL import Image
rng = np.random.default_rng(7); N = 512
def cloud(cells, seed):
    r = np.random.default_rng(seed); out = np.zeros((N, N)); amp = 1
    for o in range(2):
        c = cells * 2 ** o; g = r.random((c, c)); g = np.pad(g, 2, mode='wrap'); k = N // c
        big = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)[2 * k:2 * k + N, 2 * k:2 * k + N]; out += amp * big; amp *= .32
    return (out - out.min()) / np.ptp(out)
y, x = np.mgrid[:N, :N].astype(np.float32)
def warp(im, dx, dy): return cv2.remap(np.tile(im, (2, 2)).astype(np.float32), ((x + dx) % N).astype(np.float32), ((y + dy) % N).astype(np.float32), cv2.INTER_LINEAR)
a, b = cloud(4, 1), cloud(4, 2); q = warp(cloud(4, 3), (a - .5) * 150, (b - .5) * 150); q = (q - q.min()) / np.ptp(q)
fold = 1 - np.abs(((q * 2.4) % 1) * 2 - 1); fold = cv2.GaussianBlur(np.tile(fold, (3, 3)).astype(np.float32), (0, 0), 2.6)[N:2 * N, N:2 * N]
stops = np.array([[6, 62, 92], [14, 112, 140], [40, 170, 190], [116, 220, 228], [226, 252, 252]], np.float32); v = np.clip(.16 + .5 * q + .22 * fold ** 2, 0, 1) * 3.25
i = np.clip(v.astype(int), 0, 3); c = stops[i] + (stops[i + 1] - stops[i]) * (v - i)[..., None]
gx = (np.roll(q, -2, 0) - np.roll(q, 2, 0)) * 14 + (np.roll(q, -2, 1) - np.roll(q, 2, 1)) * 7; c = c * (1 + np.clip(gx, -.3, .35)[..., None])
line = np.clip((fold - .87) / .13, 0, 1) ** 2 * np.clip((q - .3) * 2.5, 0, 1); c = c + (np.array([255, 255, 255]) - c) * (line * .55)[..., None]
Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save('assets/decor/brew.webp', quality=86, method=6)

S = 3  # painted at three times the size, then made small
def ball(im, cx, cy, r, glass=False, dark=(46, 142, 176), mid=(168, 232, 244), pale=(255, 255, 255)):
    """a lit ball (foam) or a glass one, over what is there; im is float RGBA, not premultiplied"""
    x0, x1, y0, y1 = int(cx - r - 3), int(cx + r + 4), int(cy - r - 3), int(cy + r + 4); x0, y0 = max(0, x0), max(0, y0); yy, xx = np.mgrid[y0:min(y1, im.shape[0]), x0:min(x1, im.shape[1])]
    u, w = (xx - cx) / r, (yy - cy) / r; d = np.sqrt(u * u + w * w); m = np.clip((1 - d) * r / 1.5, 0, 1); z = np.sqrt(np.clip(1 - d * d, 0, 1))
    lit = np.clip(.52 * z - .42 * u - .66 * w, 0, 1.2) / 1.05; D, M, P = (np.array(k, np.float32) for k in (dark, mid, pale))
    col = np.where(lit[..., None] < .5, D + (M - D) * (lit * 2)[..., None], M + (P - M) * (lit * 2 - 1)[..., None])
    hi = np.exp(-(((u + .36) / .2) ** 2 + ((w + .42) / .14) ** 2)); lo = np.exp(-((d - .84) / .09) ** 2) * np.clip(.35 + .75 * (u * .5 + w * .8), 0, 1)
    col = col + (255 - col) * np.clip(hi * 1.1 + lo * .55, 0, 1)[..., None]; al = m
    if glass: al = m * np.clip(.2 + .8 * np.clip((d - .62) / .3, 0, 1) ** 1.6 + hi + lo * .5, 0, 1)
    p = im[y0:yy[-1, 0] + 1, x0:xx[0, -1] + 1]; oa = p[..., 3:]; na = al[..., None] + oa * (1 - al[..., None]); p[..., :3] = (col * al[..., None] + p[..., :3] * oa * (1 - al[..., None])) / np.maximum(na, 1e-4); p[..., 3:] = na
bits = Image.new('RGBA', (1024, 512))
def put(im, size, at):
    p = im.copy(); p[..., :3] *= p[..., 3:]; p = cv2.resize(p, size, interpolation=cv2.INTER_AREA); p[..., :3] /= np.maximum(p[..., 3:], 1e-4); p[..., 3] *= 255; bits.paste(Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)), at)
for k in range(3):
    im = np.zeros((256 * S, 256 * S, 4), np.float32); im[..., :3] = (150, 220, 236); balls = []
    for _ in range(95):
        ang = rng.uniform(0, np.pi * 2); rad = rng.random() ** .6; bx, by = 128 + np.cos(ang) * rad * 98, 142 + np.sin(ang) * rad * (62 if np.sin(ang) < 0 else 40); br = rng.uniform(9, 30) * (1.15 - .75 * rad); balls.append((by + br * .2, bx, by, br))
    for _, bx, by, br in sorted(balls): ball(im, bx * S, by * S, br * S, glass=rng.random() < .12, **({'dark': (222, 84, 150), 'mid': (255, 178, 214)} if rng.random() < .22 else {}))
    fade = np.clip((205 * S - np.mgrid[:256 * S, :256 * S][0]) / (42. * S), 0, 1); im[..., 3] *= fade; put(im, (256, 256), (k * 256, 0))
im = np.zeros((128 * S, 128 * S, 4), np.float32); im[..., :3] = (255, 205, 232); ball(im, 64 * S, 64 * S, 60 * S, glass=True, dark=(236, 92, 160), mid=(255, 176, 214)); put(im, (128, 128), (768, 0))
im = np.zeros((128 * S, 128 * S, 4), np.float32); im[..., :3] = (150, 220, 236); ball(im, 64 * S, 64 * S, 60 * S, dark=(16, 104, 140), mid=(84, 200, 224), pale=(226, 252, 255)); put(im, (128, 128), (896, 0))
yy, xx = np.mgrid[:240, :240]; d = np.hypot(xx - 119.5, yy - 119.5) / 119.5; g = np.dstack([np.full((240, 240, 3), 255.), 255 * np.clip(1 - d, 0, 1) ** 1.9]); bits.paste(Image.fromarray(g.astype(np.uint8)), (768, 256))
g = np.dstack([np.full((256, 16, 3), 255.), np.repeat(255 * np.linspace(1, 0, 256)[:, None] ** 1.6, 16, 1)]); bits.paste(Image.fromarray(g.astype(np.uint8)), (1008, 256))
bits.save('assets/decor/brew-bits.webp', quality=90, method=6, exact=True)
