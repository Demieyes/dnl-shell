"""Full Service: launch pictures for X and the rest, from the game's own art. 1600x900, 1080x1080, 1080x1920.
    python3 games/full-service/source/tools/make_launch.py <out folder>"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFilter
G = 'games/full-service/assets/'; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
op = lambda p: Image.open(p).convert('RGBA')
her = op('release/full-service/media/FullService-Wide-FG.png'); her = her.crop(her.getbbox())
logo = op(G + 'titles/logo.png'); logo = logo.crop(logo.getbbox()); sign = op(G + 'ui/sign-max.webp'); sign = sign.crop(sign.getbbox())
foam = [op(G + f'decor/foam-{i}.png') for i in (1, 2, 3)]
def fit(im, w=None, h=None):
    k = w / im.width if w else h / im.height; return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
def drop(cv, im, x, y, blur=14, dark=120):
    """im with its middle at x and its foot at y, a soft shadow behind"""
    at = (round(x - im.width / 2), round(y - im.height)); sh = Image.new('RGBA', cv.size); a = Image.new('L', cv.size); a.paste(im.split()[3], (at[0] + 6, at[1] + 10)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * dark // 255)); cv.alpha_composite(sh)
    lay = Image.new('RGBA', cv.size); lay.paste(im, at); cv.alpha_composite(lay)
def suds(cv, deep, size):
    W, H = cv.size
    for row, lift in ((0, 1.0), (1, .5)):
        n = math.ceil(W / (size * .55)) + 1
        for i in range(n):
            f = fit(foam[(i * 2 + row) % 3], w=round(size * (1 + .18 * math.sin(i * 2.3 + row)))); x = i * size * .55 + row * size * .25; y = H + size * .22 - deep * lift * (.8 + .2 * math.sin(i * 1.7 + row * 2))
            lay = Image.new('RGBA', cv.size); lay.paste(f, (round(x - f.width / 2), round(y - f.height / 2))); cv.alpha_composite(lay)
def jet(cv, a, b, width):
    """water from her nozzle, a to b, over a soft glow"""
    g = Image.new('RGBA', cv.size); d = ImageDraw.Draw(g); pts = []
    for i in range(61):
        t = i / 60; pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 4 * (t - t * t) * cv.height * .05))
    for col, w0, w1 in (((120, 220, 240, 150), 1.5, 2.3), ((196, 246, 255, 230), 1, 1.5), ((255, 255, 255, 255), .45, .6)):
        for i, (x, y) in enumerate(pts): r = width * (w0 + (w1 - w0) * i / 60) / 2; d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.2)))
def sheet(name, size, bg, her_h, her_x, her_y, logo_w, logo_at, sign_w, sign_at, foam_d, foam_s, shift=.5, hit=None):
    im = op(G + f'backgrounds/{bg}.jpg' if 'portrait' in bg else f'games/full-service/source/art/scene-{bg}.jpg'); k = max(size[0] / im.width, size[1] / im.height); im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS)
    x = round((im.width - size[0]) * shift); cv = im.crop((x, 0, x + size[0], size[1]))
    h = fit(her, h=her_h); drop(cv, h, her_x, her_y)
    if hit: jet(cv, (her_x - h.width / 2 + h.width * .79, her_y - her_h + her_h * .195), hit, size[0] * .009)
    drop(cv, fit(logo, w=logo_w), *logo_at); drop(cv, fit(sign, w=sign_w), *sign_at)
    if hit:
        for i, (dx, dy, s) in enumerate(((0, 0, 1), (-.7, .25, .7), (.7, .2, .75), (.1, .5, .8))): f = fit(foam[i % 3], w=round(foam_s * .62 * s)); drop(cv, f, hit[0] + dx * foam_s * .4, hit[1] + dy * foam_s * .3 + f.height / 2, 8, 70)
    suds(cv, foam_d, foam_s); cv.convert('RGB').save(f'{out}/{name}.jpg', quality=93)
sheet('FullService-X-1600x900', (1600, 900), 'base', 800, 430, 880, 700, (1080, 560), 560, (1080, 745), 90, 300)
sheet('FullService-Square-1080', (1080, 1080), 'base', 800, 320, 1060, 560, (770, 480), 470, (790, 650), 100, 280, .62)
sheet('FullService-Story-1080x1920', (1080, 1920), 'base.portrait', 1030, 500, 1850, 860, (540, 650), 620, (540, 800), 170, 420)
sheet('FullService-Midnight-1600x900', (1600, 900), 'bonus', 800, 430, 880, 700, (1080, 560), 560, (1080, 745), 90, 300)
