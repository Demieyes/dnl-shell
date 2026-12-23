# Layer pictures -> game art: symbols (512 px, centred, even size), move cards (rounded tiles), the backyard wide and tall.
#   python3 source/tools/make_art.py            (from games/wicker-husband)
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
S, A = 'source/symbols/', 'assets/symbols/'

def regild(im, name):
    """the cut-out left screen green in soft parts: the cooler's mist turns white, the bonus glow gold"""
    a = np.asarray(im).astype(np.float32); r, g, b, al = [a[..., i] for i in range(4)]
    if name == 'H3':
        m = np.clip((g - np.maximum(r, b) - 6) / 30, 0, 1); lum = np.maximum(g, 0) * .55 + 110
        for c, k in ((r, .95), (g, 1.0), (b, 1.04)): c[:] = c * (1 - m) + np.minimum(lum * k, 255) * m
        al[:] = al * (1 - m * .45)
    if name == 'S':
        h, s, v = cv2.split(cv2.cvtColor((a[..., :3] / 255).astype(np.float32), cv2.COLOR_RGB2HSV))
        m = np.clip((h - 52) / 10, 0, 1) * np.clip((170 - h) / 10, 0, 1) * (s > .2)
        h2 = h * (1 - m) + (40 + (h - 60) * .12) * m; v2 = np.clip(v * (1 + .08 * m), 0, 1)
        a[..., :3] = cv2.cvtColor(cv2.merge([h2, s, v2]).astype(np.float32), cv2.COLOR_HSV2RGB) * 255
    return Image.fromarray(np.clip(np.dstack([a[..., 0], a[..., 1], a[..., 2], al]), 0, 255).astype(np.uint8))

FILL = {'H1': 496, 'H2': 476, 'H3': 480, 'H4': 480, 'W': 506, 'S': 506}
for n in ('H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'W', 'S'):
    p = f'{S}{n}.png'
    if not os.path.exists(p): continue
    im = regild(Image.open(p).convert('RGBA'), n); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox())
    k = FILL.get(n, 440) / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    t = Image.new('RGBA', (512, 512)); t.alpha_composite(im, ((512 - im.width) // 2, (512 - im.height) // 2)); t.save(f'{A}{n}.png')

EDGE = {'M1': (255, 150, 40), 'M2': (255, 210, 80), 'M3': (232, 176, 110), 'M4': (140, 230, 80), 'M5': (214, 238, 96)}
for n, c in EDGE.items():
    p = f'{S}{n}.png'
    if not os.path.exists(p): continue
    q = 1024; im = Image.open(p).convert('RGB').resize((q, q), Image.LANCZOS)
    def box(m, r): z = Image.new('L', (q, q), 0); ImageDraw.Draw(z).rounded_rectangle((m, m, q - 1 - m, q - 1 - m), r, fill=255); return z
    t = Image.new('RGBA', (q, q)); t.paste((26, 12, 5, 255), mask=box(10, 120)); t.paste(c + (255,), mask=box(26, 106))
    inner = box(50, 86); art = im.resize((q - 60, q - 60), Image.LANCZOS); full = Image.new('RGB', (q, q)); full.paste(art, (30, 30)); t.paste(full, mask=inner)
    t.resize((512, 512), Image.LANCZOS).save(f'{A}{n}.png')

y = Image.open('source/backgrounds/yard.png').convert('RGB'); B = 'assets/backgrounds/'
wide = y.resize((1920, 1080), Image.LANCZOS)
# upright: the chair-and-grill side, more sky above and more lawn below
x0, w = 868, 660; mid = y.crop((x0, 0, x0 + w, 864)).resize((1080, round(864 * 1080 / w)), Image.LANCZOS); top = 300; H = 1920
tall = Image.new('RGB', (1080, H)); m = np.asarray(mid).astype(np.float32)
sky = m[:top + 60][::-1] * np.linspace(.84, 1, top + 60)[:, None, None]  # the sky and the tree's crown carried on upwards
sky = np.vstack([sky[60:], sky[-60:]])
low = H - top - mid.height; lawn = m[-max(low, 1) - 40:][::-1]; can = np.zeros((H, 1080, 3), np.float32); can[:top + 60] = sky
f = np.ones((mid.height, 1, 1), np.float32); f[:60, 0, 0] = np.linspace(0, 1, 60); can[top:top + mid.height] = can[top:top + mid.height] * (1 - f) + m * f
if low > 0: can[top + mid.height:] = lawn[:low] * np.linspace(1, .8, low)[:, None, None]
tall = Image.fromarray(np.clip(can, 0, 255).astype(np.uint8))
for n in ('base', 'bonus'): wide.resize((2560, 1440), Image.LANCZOS).save(f'{B}{n}.jpg', quality=86); tall.resize((1440, 2560), Image.LANCZOS).save(f'{B}{n}.portrait.jpg', quality=86)
