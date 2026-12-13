"""The fire multiplier's sign (assets/frame/plaque.png), drawn in the reel frame's own look: riveted green metal
with rust, a thick dark outline, the label painted on in the game's lettering and a sooty window for the number.
The number itself is drawn by the game on top, in the same lettering as the win amounts.

Usage: python3 source/tools/make_plaque.py <TitanOne.ttf>   (from games/dumpster-fire)
Prints where the number's window is, as fractions of the sign, for game.js `board.plaque`."""
import math
import random
import sys

import cairocffi as cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 600, 300
OUT = (26 / 255, 10 / 255, 14 / 255)  # the frame's outline colour
rnd = random.Random(7)


def chamfer(ctx, x0, y0, x1, y1, c):
    ctx.move_to(x0 + c, y0)
    ctx.line_to(x1 - c, y0)
    ctx.line_to(x1, y0 + c)
    ctx.line_to(x1, y1 - c)
    ctx.line_to(x1 - c, y1)
    ctx.line_to(x0 + c, y1)
    ctx.line_to(x0, y1 - c)
    ctx.line_to(x0, y0 + c)
    ctx.close_path()


def grad(ctx, y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for at, col in stops:
        g.add_color_stop_rgb(at, *(v / 255 for v in col))
    ctx.set_source(g)


surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)
ctx.set_line_join(cairo.LINE_JOIN_ROUND)

# the body: green metal, lit from above
BODY = (16, 24, 584, 288)
chamfer(ctx, *BODY, 38)
grad(ctx, BODY[1], BODY[3], [(0, (92, 222, 110)), (0.35, (52, 178, 76)), (1, (26, 112, 48))])
ctx.fill_preserve()
ctx.set_source_rgb(*OUT)
ctx.set_line_width(10)
ctx.stroke()
# a highlight streak along the top, as on the frame's bars
ctx.set_source_rgba(1, 1, 1, 0.28)
ctx.rectangle(120, 40, 360, 10)
ctx.fill()
# rust: ragged orange patches creeping in from the edges
for cx, cy, r in [(60, 270, 34), (520, 276, 30), (300, 284, 22), (566, 120, 22), (34, 150, 20)]:
    ctx.save()
    chamfer(ctx, BODY[0] + 5, BODY[1] + 5, BODY[2] - 5, BODY[3] - 5, 34)
    ctx.clip()
    pts = []
    for k in range(14):
        a = k / 14 * math.tau
        rr = r * rnd.uniform(0.55, 1.1)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.7))
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(190 / 255, 92 / 255, 30 / 255)
    ctx.fill_preserve()
    ctx.set_source_rgb(120 / 255, 50 / 255, 18 / 255)
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()

# the window for the number: sooty, sunk into the plate
WIN = (78, 108, 522, 266)
chamfer(ctx, WIN[0] - 6, WIN[1] - 6, WIN[2] + 6, WIN[3] + 6, 26)
ctx.set_source_rgba(1, 1, 1, 0.22)  # the lit lower lip of the hole
ctx.fill()
chamfer(ctx, *WIN, 22)
g = cairo.RadialGradient(300, 230, 20, 300, 200, 260)
g.add_color_stop_rgb(0, 70 / 255, 26 / 255, 12 / 255)  # the fire's glow from below
g.add_color_stop_rgb(1, 18 / 255, 8 / 255, 8 / 255)
ctx.set_source(g)
ctx.fill_preserve()
ctx.set_source_rgb(*OUT)
ctx.set_line_width(7)
ctx.stroke()
# shadow under the top edge of the hole
ctx.save()
chamfer(ctx, *WIN, 22)
ctx.clip()
sh = cairo.LinearGradient(0, WIN[1], 0, WIN[1] + 40)
sh.add_color_stop_rgba(0, 0, 0, 0, 0.7)
sh.add_color_stop_rgba(1, 0, 0, 0, 0)
ctx.set_source(sh)
ctx.paint()
ctx.restore()

# rivets, as on the frame
for bx, by in [(50, 66), (550, 66), (50, 246), (550, 246)]:
    ctx.arc(bx, by, 15, 0, math.tau)
    ctx.set_source_rgb(*OUT)
    ctx.fill()
    ctx.arc(bx, by, 11, 0, math.tau)
    rg = cairo.RadialGradient(bx - 4, by - 5, 1, bx, by, 12)
    rg.add_color_stop_rgb(0, 0.95, 0.95, 0.95)
    rg.add_color_stop_rgb(0.5, 0.66, 0.66, 0.68)
    rg.add_color_stop_rgb(1, 0.38, 0.38, 0.42)
    ctx.set_source(rg)
    ctx.fill()

buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
rgba = np.stack([buf[..., 2], buf[..., 1], buf[..., 0], buf[..., 3]], -1).astype(np.float32)
a = rgba[..., 3:4] / 255
rgba[..., :3] = np.where(a > 0, rgba[..., :3] / np.maximum(a, 1e-6), 0)
img = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA')

# the label, painted on in the game's lettering: cream with the dark edge
font = ImageFont.truetype(sys.argv[1], 42)
label = 'FIRE MULTI'
tw = font.getbbox(label)[2]
layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(layer)
x, y = (W - tw) / 2, 48
d.text((x, y + 3), label, font=font, fill=(26, 10, 14, 255), stroke_width=5, stroke_fill=(26, 10, 14, 255))
d.text((x, y), label, font=font, fill=(255, 238, 180, 255), stroke_width=5, stroke_fill=(26, 10, 14, 255))
img.alpha_composite(layer)
img.save('assets/frame/plaque.png')
print('window:', [round(WIN[0] / W, 3), round(WIN[1] / H, 3), round(WIN[2] / W, 3), round(WIN[3] / H, 3)])
