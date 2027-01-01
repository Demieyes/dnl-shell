"""Full Service: what is painted on the station's signs. The scene came with every sign empty, which looked unfinished (harsh review, 31 Dec 2026).
The long sign says OPEN LATE, the pumps carry a star, and the oval, which the game's own logo half covers, gets a pinstripe and bubbles.
Paints source/art/scene-base.jpg and scene-bonus.jpg (the scenes as make_assets.py cuts them, no words) into assets/backgrounds;
the tiles and launch pictures keep the scene without words. Then: node tools/make-mobile.mjs full-service
    python3 games/full-service/source/tools/make_signage.py"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
G = 'games/full-service/assets/backgrounds/'; X, Y = 1740, 57; Q = 3; FONT = '/home/claude/fonts/TitanOne.ttf'
def layer(size, cx, cy, turn, paint, night):
    """paint on a flat sheet, turn it with the sign, put its middle at cx, cy"""
    im = Image.new('RGBA', (size[0] * Q, size[1] * Q)); paint(ImageDraw.Draw(im), size[0] * Q, size[1] * Q)
    im = im.rotate(turn, Image.BICUBIC, expand=True); return im.resize((im.width // Q, im.height // Q), Image.LANCZOS), X + cx, Y + cy
def put(bg, made, glow=None):
    im, cx, cy = made; at = (round(cx - im.width / 2), round(cy - im.height / 2))
    if glow:
        pad = Image.new('RGBA', bg.size); pad.paste(im, at); a = pad.split()[3].filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.1))); c = Image.new('RGBA', bg.size, glow); c.putalpha(a); bg.alpha_composite(c)
    bg.alpha_composite(im, at)
def words(text, size, fill, edge):
    def paint(d, w, h):
        f = ImageFont.truetype(FONT, size * Q); wide = sum(f.getlength(c) for c in text) + 5 * Q * (len(text) - 1); x = (w - wide) / 2
        for c in text: d.text((x, h / 2), c, font=f, fill=fill, anchor='lm', stroke_width=2 * Q, stroke_fill=edge); x += f.getlength(c) + 5 * Q
    return paint
def star(fill, edge):
    def paint(d, w, h):
        for r, col in ((.46, edge), (.38, fill)): d.polygon([(w / 2 + w * (r if i % 2 == 0 else r * .44) * math.sin(i * math.pi / 5), h / 2 - w * (r if i % 2 == 0 else r * .44) * math.cos(i * math.pi / 5)) for i in range(10)], fill=col)
    return paint
def oval(line, bubble, shine):
    def paint(d, w, h):
        d.ellipse((6, 6, w - 6, h - 6), outline=line, width=4 * Q)
        for x, y, r in ((.70, .60, .17), (.81, .42, .12), (.59, .74, .09), (.88, .62, .065), (.74, .26, .055), (.49, .80, .05)):
            x, y, r = x * w, y * h, r * h; d.ellipse((x - r, y - r, x + r, y + r), fill=bubble, outline=line, width=3 * Q); d.ellipse((x - r * .55, y - r * .6, x - r * .1, y - r * .2), fill=shine)
    return paint
for name, night in (('base', False), ('bonus', True)):
    bg = Image.open(f'games/full-service/source/art/scene-{name}.jpg').convert('RGBA'); assert bg.size == (2560, 1440)
    red, cream, teal = ((226, 30, 110, 255), (255, 244, 214, 255), (64, 214, 214, 255)) if night else ((200, 32, 43, 255), (255, 240, 206, 255), (34, 148, 150, 255))
    put(bg, layer((500, 176), 430, 297, 13.5, oval(red, (*teal[:3], 190), (255, 255, 255, 235)), night))
    put(bg, layer((400, 90), 500, 484, 4.6, words('OPEN LATE', 50, cream, (110, 8, 22, 255) if not night else (255, 120, 190, 255)), night), (255, 240, 200, 255) if night else None)
    for cx, cy in ((357, 738), (532, 738)): put(bg, layer((60, 60), cx, cy, 0, star(red, (90, 14, 20, 255)), night))
    bg.convert('RGB').save(G + name + '.jpg', quality=92); print(name)
