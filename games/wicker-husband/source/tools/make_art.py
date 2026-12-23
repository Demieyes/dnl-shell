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

# the backyard, wide and upright, and its life map for shell/SceneLife.svelte: R sky (clouds drift), G leaves and
# grass (how much they sway), B bulbs (twinkle). The game's own smoke rolls over the painted one.
B = 'assets/backgrounds/'
yard = cv2.imread('source/backgrounds/yard.png'); h, w = yard.shape[:2]
hsv = cv2.cvtColor(yard, cv2.COLOR_BGR2HSV).astype(int); H, Sa, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]; Y, X = np.mgrid[:h, :w]
sky = (((H > 95) & (H < 130) & (V > 120)) | ((Sa < 70) & (V > 170))) & (Y < 400); n, lab, st, _ = cv2.connectedComponentsWithStats(sky.astype(np.uint8))
sky = cv2.morphologyEx((lab == 1 + st[1:, 4].argmax()).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)).astype(np.float32)
leaf = cv2.morphologyEx(((H > 22) & (H < 80) & (Sa > 70)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(np.float32)
leaf *= np.where(Y < 430, np.clip(1.15 - Y / 480, .3, 1), np.where(Y < 660, .45, .3)); leaf[(X > 430) & (X < 655) & (Y > 440) & (Y < 672)] = 0; leaf[(X < 200) & (Y < 520)] = 0
leaf[(X > 380) & (X < 1536) & (Y > 330) & (Y < 480) & (Y > 345)] *= (Y < 400)[(X > 380) & (X < 1536) & (Y > 330) & (Y < 480) & (Y > 345)]
grn = yard[..., 1].astype(np.float32); bulb = ((yard[..., 2] > 240) & (grn > 205) & (grn - cv2.GaussianBlur(grn, (0, 0), 14) > 38) & (yard[..., 0] < 215) & (X > 395) & (Y > 372) & (Y < 476)).astype(np.uint8)
n, lab, st, mid = cv2.connectedComponentsWithStats(cv2.dilate(bulb, np.ones((3, 3), np.uint8))); bulb = np.zeros((h, w), np.float32)
for k in range(1, n):
    if 25 < st[k, 4] < 700: cv2.circle(bulb, (int(mid[k][0]), int(mid[k][1])), 9, 1.0, -1)
life = np.dstack([cv2.GaussianBlur(sky, (0, 0), 2.5), cv2.GaussianBlur(leaf, (0, 0), 5), np.clip(cv2.GaussianBlur(bulb, (0, 0), 5) * 1.6, 0, 1)]).astype(np.float32) * 255

def upright(m, shade=True):
    """the chair-and-grill side, the sky and the tree's crown carried on upwards and the lawn downwards"""
    x0, cw, top, T = 868, 660, 300, 1920; m = cv2.resize(m[:, x0:x0 + cw], (1080, round(864 * 1080 / cw)), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    k = (lambda a, b, n: np.linspace(a, b, n)[:, None, None]) if shade else (lambda a, b, n: 1.0)
    low = T - top - len(m); return np.clip(np.vstack([m[:top][::-1] * k(.84, 1, top), m, m[-low:][::-1] * k(1, .8, low)]), 0, 255).astype(np.uint8)

wide, tall = Image.fromarray(yard[..., ::-1]), Image.fromarray(upright(yard)[..., ::-1])
for n in ('base', 'bonus'): wide.resize((2560, 1440), Image.LANCZOS).save(f'{B}{n}.jpg', quality=86); tall.resize((1440, 2560), Image.LANCZOS).save(f'{B}{n}.portrait.jpg', quality=86)
Image.fromarray(life.astype(np.uint8)).resize((768, 432), Image.LANCZOS).save(f'{B}life.png'); Image.fromarray(upright(life, False)).resize((432, 768), Image.LANCZOS).save(f'{B}life.portrait.png')

# the title, from the cover's lettering: a green glint left by the cut-out turns gold
p = f'{S}logo.png'
if os.path.exists(p):
    im = Image.open(p).convert('RGBA'); a = np.asarray(im).astype(np.float32); g = np.clip((a[..., 1] - a[..., 0] - 4) / 20, 0, 1) * (a[..., 1] > a[..., 2] + 20)
    a[..., 0] += (a[..., 1] * 1.25 - a[..., 0]) * g; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox())
    k = min(1176 / im.width, 588 / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); t = Image.new('RGBA', (1200, 600)); t.alpha_composite(im, ((1200 - im.width) // 2, (600 - im.height) // 2)); t.save('assets/titles/logo.png')
