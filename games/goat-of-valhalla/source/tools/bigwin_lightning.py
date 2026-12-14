import numpy as np, cv2, glob, random, os
from PIL import Image
files = sorted(glob.glob('in/*.png'))
rng = random.Random(7)

def jag(p0, p1, rough, depth=5):
    pts = [np.array(p0, float), np.array(p1, float)]
    for _ in range(depth):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            m = (a + b) / 2
            d = b - a; n = np.array([-d[1], d[0]]); n /= (np.linalg.norm(n) + 1e-6)
            m += n * rng.uniform(-1, 1) * rough * np.linalg.norm(d)
            new += [m, b]
        pts = new
    return np.array(pts, np.int32)

def bolt_paths(p0, p1, rough=0.22, branches=3):
    main = jag(p0, p1, rough)
    paths = [(main, 1.0)]
    for _ in range(branches):
        i = rng.randrange(len(main) // 4, len(main) * 3 // 4)
        s = main[i]; d = (np.array(p1) - np.array(p0)); ang = np.arctan2(d[1], d[0]) + rng.choice([-1, 1]) * rng.uniform(0.4, 0.9)
        L = np.linalg.norm(d) * rng.uniform(0.18, 0.35)
        paths.append((jag(s, s + L * np.array([np.cos(ang), np.sin(ang)]), 0.25, 4), 0.55))
    return paths

def draw(paths, w, h, scale=1.0):
    """cartoon bolt: dark blue outline, light blue body, white core; plus a soft glow."""
    outline = np.zeros((h, w), np.uint8); body = np.zeros((h, w), np.uint8); core = np.zeros((h, w), np.uint8)
    for p, k in paths:
        t = max(2, int(scale * k * 34)); cv2.polylines(outline, [p], False, 255, t + 10, cv2.LINE_AA)
        cv2.polylines(body, [p], False, 255, t, cv2.LINE_AA); cv2.polylines(core, [p], False, 255, max(1, t // 3), cv2.LINE_AA)
    glow = cv2.GaussianBlur(outline, (0, 0), 28 * scale + 4)
    return outline, body, core, glow

def comp(img, outline, body, core, glow, strength=1.0):
    rgb = img[..., :3].astype(np.float32); a = img[..., 3].astype(np.float32) / 255
    def over(color, mask, op):
        nonlocal rgb, a
        m = mask.astype(np.float32) / 255 * op
        rgb = rgb * (1 - m[..., None]) + np.array(color, np.float32) * m[..., None]
        a = a + m * (1 - a)
    over((120, 200, 255), glow, 0.6 * strength)
    over((14, 40, 110), outline, strength)
    over((110, 205, 255), body, strength)
    over((255, 255, 255), core, strength)
    return np.dstack([np.clip(rgb, 0, 255), np.clip(a * 255, 0, 255)]).astype(np.uint8)

def head_box(alpha):
    ys, xs = np.where(alpha > 128); t = ys.min(); sel = ys < t + 170
    return xs[sel].min(), t, xs[sel].max(), t + 170


SLAM = range(48, 56)        # a bolt hits where the hammer hits the ground
STORM = range(67, 101)      # hammer held high: bolts keep striking it
STRIKES = set(range(67, 74)) | set(range(80, 84)) | set(range(91, 95))
for i, f in enumerate(files, 1):
    img = np.array(Image.open(f).convert('RGBA')); h, w = img.shape[:2]
    orig = img[..., 3].copy()
    paths = []; behind = []; fade = 1.0
    if i in SLAM:
        ys, xs = np.where(orig > 128); right = (xs > 700) & (ys > 950)
        tx, ty = (int(xs[right].mean()), int(ys[right].min())) if right.any() else (820, 1350)
        tx = min(tx, w - 110); paths += bolt_paths((w - 100, -10), (tx, ty + 10), 0.08, 0)
        fade = 1.0 if i < 53 else (56 - i) / 3
        flash = np.zeros((h, w), np.uint8); cv2.ellipse(flash, (tx, ty + 40), (160, 90), 0, 0, 360, 255, -1)
        z = np.zeros_like(flash); img = comp(img, z, z, z, cv2.GaussianBlur(flash, (0, 0), 40), 0.8 * fade)
    if i in STORM:
        x0, y0, x1, y1 = head_box(orig); cx, cy = (x0 + x1) // 2, max(40, (y0 + y1) // 2)
        fade = 1.0 if i < 96 else (101 - i) / 5
        aura = np.zeros((h, w), np.uint8); cv2.ellipse(aura, (cx, cy), (int((x1 - x0) * 0.7), 120), 0, 0, 360, 255, -1)
        z = np.zeros_like(aura); img = comp(img, z, z, z, cv2.GaussianBlur(aura, (0, 0), 35), 0.5 * fade)
        if i in STRIKES:
            for sx in (rng.uniform(380, 560), rng.uniform(620, 860)):
                paths += bolt_paths((sx, -10), (cx + 20, cy), 0.2, 3)
            behind = bolt_paths((cx + 60, y1), (130, h - 40), 0.16, 2) + bolt_paths((cx + 140, y1), (w - 120, h - 40), 0.16, 2)
        for _ in range(4):
            ang = rng.uniform(0, 2 * np.pi); r1 = (x1 - x0) * 0.55; r2 = r1 + rng.uniform(70, 150)
            a0 = (cx + r1 * np.cos(ang), cy + r1 * 0.8 * np.sin(ang)); a1 = (cx + r2 * np.cos(ang + 0.5), cy + r2 * 0.8 * np.sin(ang + 0.5))
            paths.append((jag(a0, a1, 0.3, 3), 0.4))
    if behind:
        back = comp(np.zeros_like(img), *draw(behind, w, h, 0.9), strength=fade)
        ga = img[..., 3:4].astype(np.float32) / 255
        rgb = img[..., :3] * ga + back[..., :3] * (1 - ga); al = img[..., 3].astype(np.float32) + back[..., 3] * (1 - ga[..., 0])
        img = np.dstack([rgb, al]).astype(np.uint8)
    if paths:
        img = comp(img, *draw(paths, w, h, 1.0), strength=fade)
    if i in SLAM or i in STORM:
        ramp = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / 70.0, 0, 1)[None, :]
        img[..., 3] = np.where(orig > 0, img[..., 3], (img[..., 3] * ramp).astype(np.uint8))
    Image.fromarray(img).save(f.replace('in/', 'out/'))
