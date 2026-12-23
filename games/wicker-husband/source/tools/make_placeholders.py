"""Placeholder art drawn in code until the Layer set: a slim fence-wood frame for the 5x5 board and the five move symbols."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
random.seed(5)
A = '../../assets/'
FONT = next(f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',))
# frame: 1272 square around a 1200 window (36 px sides), so nearly all of the height is board
S, W = 1272, 1200
b = (S - W) // 2
im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, S - 1, S - 1), 26, fill=(62, 32, 12, 255))
d.rounded_rectangle((5, 5, S - 6, S - 6), 22, fill=(168, 100, 44, 255))
for i in range(260):
    side = i % 4; t = random.randint(20, S - 220); o = random.randint(8, b - 6); L = random.randint(60, 200); c = random.choice([(140, 80, 32, 255), (190, 120, 58, 255), (120, 66, 26, 255)])
    d.line([(t, o), (t + L, o)] if side == 0 else [(t, S - o), (t + L, S - o)] if side == 1 else [(o, t), (o, t + L)] if side == 2 else [(S - o, t), (S - o, t + L)], fill=c, width=2)
d.rounded_rectangle((b - 7, b - 7, S - b + 6, S - b + 6), 12, outline=(242, 194, 90, 255), width=5)
d.rectangle((b, b, S - b - 1, S - b - 1), fill=(0, 0, 0, 0))
for x in (19, S - 19):
    for y in (19, S // 2, S - 19):
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(60, 60, 66, 255)); d.ellipse((x - 7, y - 8, x + 5, y + 4), fill=(190, 194, 204, 255))
im.save(A + 'frame/reels.png')
# move symbols: a bright starburst tile with a simple drawing
def tile(name, col, dark, art):
    n = 512; t = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((26, 26, 486, 486), 54, fill=(28, 13, 5, 255)); d.rounded_rectangle((40, 40, 472, 472), 44, fill=dark)
    m = Image.new('L', (n, n), 0); ImageDraw.Draw(m).rounded_rectangle((40, 40, 472, 472), 44, fill=255)
    r = Image.new('RGBA', (n, n), (0, 0, 0, 0)); rd = ImageDraw.Draw(r)
    for k in range(12):
        a = k * math.pi / 6; rd.polygon([(256, 256), (256 + 420 * math.cos(a), 256 + 420 * math.sin(a)), (256 + 420 * math.cos(a + .26), 256 + 420 * math.sin(a + .26))], fill=col)
    t.paste(r, (0, 0), Image.composite(r.getchannel('A'), Image.new('L', (n, n), 0), m)); d = ImageDraw.Draw(t); art(d); t.save(A + f'symbols/{name}.png')
O = (28, 13, 5, 255)
def poly(d, p, f, w=12): d.polygon(p, fill=f); d.line(p + [p[0], p[1]], fill=O, width=w, joint='curve')
def fire(d):
    poly(d, [(256, 96), (330, 200), (360, 180), (386, 300), (340, 400), (172, 400), (126, 300), (160, 210), (200, 250)], (255, 122, 26, 255)); poly(d, [(262, 220), (316, 310), (296, 392), (216, 392), (200, 320)], (255, 214, 74, 255), 8)
def cup(d):
    poly(d, [(160, 150), (352, 150), (320, 400), (192, 400)], (222, 40, 40, 255)); d.ellipse((150, 118, 362, 182), fill=(250, 250, 250, 255), outline=O, width=12); d.ellipse((176, 134, 336, 168), fill=(240, 180, 50, 255)); d.line((178, 270, 336, 270), fill=(160, 20, 20, 255), width=8)
def flop(d):
    d.ellipse((130, 150, 382, 340), fill=(226, 166, 80, 255), outline=O, width=12)
    for k in range(-3, 4): d.arc((130 + k * 12, 150, 382 + k * 12, 340), 60, 120, fill=(150, 92, 36, 255), width=6)
    d.ellipse((244, 240, 268, 264), fill=O)
    for x in (110, 180, 256, 332, 402): d.line((x, 372, x + (x - 256) // 3, 424), fill=(255, 240, 190, 255), width=16)
def mower(d):
    poly(d, [(120, 300), (150, 220), (330, 220), (380, 300), (380, 350), (120, 350)], (214, 44, 38, 255)); d.line((330, 224, 420, 110), fill=O, width=18)
    for x in (170, 330): d.ellipse((x - 44, 316, x + 44, 404), fill=(40, 40, 44, 255), outline=O, width=8); d.ellipse((x - 16, 344, x + 16, 376), fill=(220, 220, 220, 255))
def burp(d):
    for x, y, r in ((200, 230, 86), (300, 210, 96), (250, 300, 100), (350, 300, 66)): d.ellipse((x - r - 8, y - r - 8, x + r + 8, y + r + 8), fill=O)
    for x, y, r in ((200, 230, 86), (300, 210, 96), (250, 300, 100), (350, 300, 66)): d.ellipse((x - r, y - r, x + r, y + r), fill=(196, 226, 90, 255))
    d.ellipse((206, 214, 238, 252), fill=O); d.ellipse((290, 214, 322, 252), fill=O); d.ellipse((234, 280, 300, 340), fill=O)
tile('M1', (255, 172, 60, 255), (190, 52, 14, 255), fire); tile('M2', (255, 226, 130, 255), (226, 146, 28, 255), cup)
tile('M3', (180, 116, 60, 255), (110, 62, 26, 255), flop); tile('M4', (142, 220, 90, 255), (46, 128, 30, 255), mower); tile('M5', (222, 240, 130, 255), (92, 128, 24, 255), burp)
