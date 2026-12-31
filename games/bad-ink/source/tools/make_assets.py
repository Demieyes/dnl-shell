# Bad Ink: the game's pictures from the source art (Layer, Muse Image 2.0, 29 Dec 2026; 7 pictures, 2.1 units).
#   python3 games/bad-ink/source/tools/make_assets.py        (from the repo root)
# Symbols, both scenes in both shapes, the logo and the artist's poster. Clips: make_clips.mjs. Frame: make_frame.py.
import os, numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
G = 'games/bad-ink/'; SRC = G + 'source/art/'; OUT = G + 'assets/'

def cut(path):
    im = Image.open(path).convert('RGBA'); return im.crop(im.getbbox())

def on_canvas(im, box, size=512, dy=0):
    im = im.copy(); im.thumbnail(box, Image.LANCZOS)
    cv = Image.new('RGBA', (size, size), (0, 0, 0, 0)); cv.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2 + dy)); return cv

# symbols: the tiger is the top symbol (its first face), then skull, chicken, heart; five ink bottles; wild; bonus
MAP = {'H1': ('tiger/f0', (500, 500)), 'H2': ('sym/H2', (492, 492)), 'H3': ('sym/H3', (500, 500)), 'H4': ('sym/H4', (484, 484)),
       'L1': ('sym/A', (400, 452)), 'L2': ('sym/K', (400, 452)), 'L3': ('sym/Q', (400, 452)), 'L4': ('sym/J', (400, 452)), 'L5': ('sym/T', (400, 452)),
       'W': ('sym/W', (500, 500)), 'S': ('sym/S', (500, 500))}
for k, (src, box) in MAP.items():
    im = Image.open(SRC + src + '.png').convert('RGBA') if src.startswith('tiger') else cut(SRC + src + '.png')
    # squat ink pots: the bottles as drawn were 66 px wide in a 115 px cell and left the board looking empty (30 Dec 2026)
    if k[0] == 'L': im = im.resize((round(im.width * 1.24), im.height), Image.LANCZOS); box = (420, 479)
    on_canvas(im, box).save(OUT + f'symbols/{k}.png')

# the shop, wide and upright
shop = Image.open(SRC + 'shop.png').convert('RGB')

def wall_over(im, box, frm=1300, feather=36):
    # paint plain wall over a box: the same rows of the empty middle wall, soft at the edges
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    patch = im.crop((frm, y0, frm + w, y1))
    # match the wall's brightness round the box, so the patch does not show as a lighter square
    ring = np.concatenate([np.asarray(im.crop((x0 - 24, y0, x0, y1))).reshape(-1, 3), np.asarray(im.crop((x1, y0, min(x1 + 24, im.width), y1))).reshape(-1, 3)]) if x0 >= 24 else np.asarray(im.crop((x0 - 0, y1, x1, min(y1 + 24, im.height)))).reshape(-1, 3)
    gain = np.median(ring, axis=0) / np.maximum(np.median(np.asarray(patch).reshape(-1, 3), axis=0), 1)
    patch = Image.fromarray(np.clip(np.asarray(patch).astype(np.float32) * gain, 0, 255).astype(np.uint8))
    # soft edges, except where the box meets the picture's own edge
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rectangle((feather if x0 > 0 else -99, feather if y0 > 0 else -99, w - feather if x1 < im.width else w + 99, h - feather if y1 < im.height else h + 99), fill=255)
    im.paste(patch, (x0, y0), m.filter(ImageFilter.GaussianBlur(feather / 2)))

# the logo sits top right, so the neon sign there goes; and the DAYS SINCE sign must not hide behind the board:
# wide screens get it where the upper flash sheet hung, phones keep it top left (the crop below starts there)
def haze(im, cx=2460, cy=150, r=600, blur=64):
    # the logo hangs where the neon was: the tubes melt into a round pool of soft pink light (the wall's own shading stays)
    soft = im.filter(ImageFilter.GaussianBlur(blur))
    h, w = im.height, im.width; yy, xx = np.mgrid[0:h, 0:w]
    m = np.clip((1 - np.sqrt((xx - cx) ** 2 + ((yy - cy) * 2.5) ** 2) / r) * 2.6, 0, 1) ** 1.3
    return Image.composite(soft, im, Image.fromarray((m * 255).astype(np.uint8)))

# the DAYS SINCE sign must not hide behind the board: wide screens get it where the upper flash sheet hung;
# phones keep it top left (the upright crop starts there)
sign = shop.crop((1856, 44, 2126, 416))
moved = shop.copy(); wall_over(moved, (1790, 0, 2192, 486), frm=1250, feather=30); wall_over(moved, (1846, 440, 2236, 778), frm=1330, feather=22)
sg = sign.resize((round(270 * 0.8), round(372 * 0.8)), Image.LANCZOS); moved.paste(sg, (2046, 478))
moved = haze(moved); no_neon = haze(shop)
wide = moved.resize((2560, 1446), Image.LANCZOS).crop((0, 3, 2560, 1443))
tall = no_neon.crop((1856, 0, 2720, 1536)).resize((1440, 2560), Image.LANCZOS)

def after_hours(im):
    # the bonus scene: the shop after closing, lamp off, lit by the pink neon and a cold street light
    a = np.asarray(im).astype(np.float32) / 255
    lum = a.mean(-1, keepdims=True)
    night = (a * 0.55 + lum * 0.25) * np.array([0.62, 0.42, 0.95])
    h, w, _ = a.shape; yy, xx = np.mgrid[0:h, 0:w]
    def glow(cx, cy, r, col, k):
        d = np.sqrt(((xx - cx * w) / (r * w)) ** 2 + ((yy - cy * h) / (r * w)) ** 2); return np.clip(1 - d, 0, 1)[..., None] ** 1.6 * np.array(col) * k
    light = glow(0.9, 0.08, 0.62, (1.0, 0.22, 0.6), 0.85) + glow(0.12, 0.3, 0.5, (0.2, 0.55, 1.0), 0.35) + glow(0.5, 1.0, 0.7, (1.0, 0.3, 0.7), 0.28)
    out = np.clip(night * (1 + 1.6 * light) + light * 0.16 * lum * 2, 0, 1)
    return Image.fromarray((out * 255).astype(np.uint8))

for name, im in (('base', wide), ('base.portrait', tall)):
    im.save(OUT + f'backgrounds/{name}.jpg', quality=90)
    after_hours(im).save(OUT + f'backgrounds/{name.replace("base", "bonus")}.jpg', quality=90)

# logo
lg = cut(SRC + 'logo.png'); lg.thumbnail((1160, 580), Image.LANCZOS)
cv = Image.new('RGBA', (1200, 600), (0, 0, 0, 0)); cv.alpha_composite(lg, ((1200 - lg.width) // 2, (600 - lg.height) // 2)); cv.save(OUT + 'titles/logo.png')

# the artist's poster: his idle pose in the clips' canvas, boots on the bottom line
a = cut(SRC + 'artist-idle.png'); s = 985 / a.height; a = a.resize((round(a.width * s), 985), Image.LANCZOS)
cv = Image.new('RGBA', (900, 1600), (0, 0, 0, 0)); cv.alpha_composite(a, (380 - a.width // 2, 1310 - a.height)); cv.save(OUT + 'character/poster.png')
print('symbols, scenes, logo, poster written; artist', a.size)
