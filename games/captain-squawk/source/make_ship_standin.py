"""Kept as a code-drawn fallback: the game now uses a painted ship (source/ship.png, Layer). Captain Squawk: the galleon that sails across the screen between the title screen and the board
(game.titleScreen.exit 'sail'; bow to the right). A stand-in drawn here in the
game's cartoon style: dark oak hull with gold trim, cannon ports, lit stern windows, three masts of billowing
cream sails, a black flag, and a foam crest along the waterline. Swap in a painted ship of the same size and
facing any time (the main mast should sit near the middle: the shell reveals the board behind it)."""
import math, os, cairocffi as cairo

W, H = 1400, 1500
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(surf)
OUT = (0.13, 0.07, 0.03)
WATER = 1290


def outline(width=8):
    c.set_source_rgb(*OUT); c.set_line_width(width); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()


def rope(x1, y1, x2, y2, sag=20):
    c.move_to(x1, y1); c.curve_to(x1 + (x2 - x1) * 0.3, y1 + (y2 - y1) * 0.3 + sag, x1 + (x2 - x1) * 0.7, y1 + (y2 - y1) * 0.7 + sag, x2, y2)
    c.set_source_rgba(0.24, 0.15, 0.08, 0.9); c.set_line_width(4); c.stroke()


def sail(cx, top, w, h, belly=0.16):
    # a square sail full of wind, bulging to the bow (right)
    l, r, b = cx - w / 2, cx + w / 2, top + h
    c.move_to(l, top)
    c.curve_to(l + w * 0.3, top - 14, r - w * 0.3, top - 14, r, top)
    c.curve_to(r + w * belly, top + h * 0.35, r + w * belly, top + h * 0.7, r - 6, b)
    c.curve_to(r - w * 0.3, b + h * 0.12, l + w * 0.3, b + h * 0.12, l + 6, b)
    c.curve_to(l + w * belly * 0.6, top + h * 0.7, l + w * belly * 0.6, top + h * 0.35, l, top)
    c.close_path()
    g = cairo.LinearGradient(l, 0, r + w * belly, 0)
    g.add_color_stop_rgb(0, 0.86, 0.79, 0.64); g.add_color_stop_rgb(0.55, 0.99, 0.95, 0.85); g.add_color_stop_rgb(1, 0.9, 0.82, 0.66)
    c.set_source(g); c.fill_preserve(); outline(7)
    # seams and a patch
    for k in (0.33, 0.66):
        c.move_to(l + w * k, top - 6); c.curve_to(l + w * k + w * belly * 0.5, top + h * 0.4, l + w * k + w * belly * 0.5, top + h * 0.7, l + w * k, b + h * 0.08)
        c.set_source_rgba(0.6, 0.5, 0.36, 0.55); c.set_line_width(3); c.stroke()
    # yard (the spar the sail hangs from)
    c.rectangle(l - 24, top - 16, w + 48, 18); c.set_source_rgb(0.36, 0.2, 0.09); c.fill_preserve(); outline(5)


# ---- masts (behind the sails)
masts = [(420, 230), (750, 40), (1060, 170)]
for x, top in masts:
    c.rectangle(x - 15, top, 30, 1010 - top)
    g = cairo.LinearGradient(x - 15, 0, x + 15, 0); g.add_color_stop_rgb(0, 0.32, 0.17, 0.07); g.add_color_stop_rgb(0.5, 0.52, 0.3, 0.13); g.add_color_stop_rgb(1, 0.3, 0.16, 0.06)
    c.set_source(g); c.fill_preserve(); outline(6)

# rigging from the mast tops to the rails
rope(420, 240, 150, 830, 10); rope(420, 240, 640, 990, 10)
rope(750, 60, 470, 990, 14); rope(750, 60, 1030, 990, 14)
rope(1060, 180, 820, 990, 10); rope(1060, 180, 1385, 815, -10)

# ---- sails
sail(420, 300, 300, 230); sail(420, 560, 360, 250)
sail(750, 120, 400, 300); sail(750, 450, 470, 330)
sail(1060, 240, 320, 240); sail(1060, 510, 380, 270)
# jib from the bowsprit to the fore mast
c.move_to(1080, 230); c.curve_to(1200, 420, 1300, 620, 1370, 840); c.line_to(1110, 860); c.curve_to(1150, 650, 1110, 420, 1080, 230); c.close_path()
c.set_source_rgb(0.95, 0.9, 0.78); c.fill_preserve(); outline(6)

# ---- flag on the main mast
c.move_to(765, 40); c.curve_to(830, 20, 880, 60, 950, 30); c.line_to(945, 125); c.curve_to(880, 150, 830, 110, 765, 130); c.close_path()
c.set_source_rgb(0.1, 0.1, 0.12); c.fill_preserve(); outline(5)
c.arc(850, 78, 20, 0, 2 * math.pi); c.set_source_rgb(0.96, 0.95, 0.9); c.fill()
for a in (0.6, -0.6):
    c.save(); c.translate(850, 102); c.rotate(a); c.rectangle(-28, -4, 56, 8); c.fill(); c.restore()
c.set_source_rgb(0.1, 0.1, 0.12); c.arc(843, 75, 5, 0, 7); c.fill(); c.arc(857, 75, 5, 0, 7); c.fill()

# ---- bowsprit
c.move_to(1250, 950); c.line_to(1395, 812); c.set_source_rgb(0.36, 0.2, 0.09); c.set_line_width(22); c.stroke()
c.move_to(1250, 950); c.line_to(1395, 812); c.set_source_rgba(*OUT, 1); c.set_line_width(3); c.stroke()

# ---- hull
def hull_path():
    c.move_to(110, 800)
    c.curve_to(200, 790, 360, 795, 440, 815)
    c.line_to(455, 985)
    c.curve_to(700, 1000, 950, 995, 1130, 975)
    c.curve_to(1220, 960, 1280, 930, 1330, 905)
    c.curve_to(1345, 990, 1290, 1180, 1150, 1340)
    c.line_to(320, 1345)
    c.curve_to(200, 1270, 140, 1050, 110, 800)
    c.close_path()

hull_path()
g = cairo.LinearGradient(0, 800, 0, 1345)
g.add_color_stop_rgb(0, 0.5, 0.27, 0.1); g.add_color_stop_rgb(0.6, 0.38, 0.19, 0.07); g.add_color_stop_rgb(1, 0.22, 0.1, 0.04)
c.set_source(g); c.fill()
# planks, clipped to the hull
c.save(); hull_path(); c.clip()
for y in range(830, 1345, 34):
    c.move_to(80, y); c.curve_to(500, y + 18, 900, y + 14, 1360, y - 40)
    c.set_source_rgba(0.14, 0.06, 0.02, 0.55); c.set_line_width(3); c.stroke()
# gold bands
for y, wd in ((1010, 16), (1150, 12)):
    c.move_to(80, y); c.curve_to(500, y + 18, 900, y + 14, 1360, y - 40)
    c.set_source_rgb(0.95, 0.71, 0.23); c.set_line_width(wd); c.stroke_preserve(); c.set_source_rgb(*OUT); c.set_line_width(2); c.stroke()
c.restore()
hull_path(); outline(9)

# stern castle windows, lit
for i in range(3):
    x = 175 + i * 78
    c.rectangle(x, 860, 50, 62); c.set_source_rgb(1.0, 0.82, 0.38); c.fill_preserve(); outline(5)
    c.move_to(x + 25, 860); c.line_to(x + 25, 922); c.move_to(x, 891); c.line_to(x + 50, 891); c.set_source_rgb(*OUT); c.set_line_width(3); c.stroke()
# gold rail along the deck and castle
c.move_to(110, 800); c.curve_to(200, 790, 360, 795, 440, 815)
c.set_source_rgb(0.95, 0.71, 0.23); c.set_line_width(14); c.stroke()
c.move_to(455, 985); c.curve_to(700, 1000, 950, 995, 1130, 975); c.curve_to(1220, 960, 1280, 930, 1330, 905)
c.set_source_rgb(0.95, 0.71, 0.23); c.set_line_width(14); c.stroke()
# cannon ports with cannons
for i in range(6):
    x, y = 520 + i * 120, 1070 - i * 3
    c.rectangle(x, y, 62, 48); c.set_source_rgb(0.08, 0.04, 0.02); c.fill_preserve(); c.set_source_rgb(0.95, 0.71, 0.23); c.set_line_width(6); c.stroke()
    c.arc(x + 31, y + 24, 14, 0, 2 * math.pi); c.set_source_rgb(0.2, 0.2, 0.24); c.fill_preserve(); outline(3)

# ---- foam crest along the waterline: white blobs that hide the hull bottom
import random
random.seed(7)
c.rectangle(0, WATER + 30, W, H - WATER - 30)
sea = cairo.LinearGradient(0, WATER, 0, H); sea.add_color_stop_rgb(0, 0.1, 0.62, 0.78); sea.add_color_stop_rgb(1, 0.04, 0.38, 0.55)
c.set_source(sea); c.fill()
for i in range(70):
    x = random.uniform(-20, W + 20); y = WATER + random.uniform(-10, 40); r = random.uniform(22, 48)
    c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
for i in range(40):
    x = random.uniform(0, W); y = WATER + random.uniform(50, 180); r = random.uniform(6, 16)
    c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.55); c.fill()

out = os.path.join(os.path.dirname(__file__), '..', 'source', 'ship-standin.png')
surf.write_to_png(out)
print('wrote', os.path.normpath(out))

# soften the sea band's two ends so the strip of water never shows a hard edge as the ship crosses
from PIL import Image
import numpy as np
im = np.asarray(Image.open(out).convert('RGBA')).copy()
x = np.arange(W)
fade = np.clip(np.minimum(x - 40, W - 40 - x) / 160, 0, 1)
rows = slice(WATER - 70, H)
im[rows, :, 3] = (im[rows, :, 3] * fade[None, :]).astype(np.uint8)
Image.fromarray(im).save(out)
