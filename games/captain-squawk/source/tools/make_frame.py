"""A slimmer reel frame from the same painting (Dec 2026: the old one's corners ate the board). Corners and beams go to 60 %
of their size round the same window; the beams are lengthened by repeating their own rope and rivets.
   python3 source/tools/make_frame.py   (source/frame-wide.png -> assets/frame/reels.png; prints game.frameArt)"""
import os, shutil, numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/../..')
if not os.path.exists('source/frame-wide.png'): shutil.copy('assets/frame/reels.png', 'source/frame-wide.png')
f = Image.open('source/frame-wide.png').convert('RGBA'); W, H = f.size; wx, wy, ww, wh = 141, 169, 1152, 922; C = 216; K = .6
OW, OH = round(ww / K) + wx + (W - wx - ww), round(wh / K) + wy + (H - wy - wh)  # before the scaling down
def longer(strip, need, a, b, axis):
    """a strip made longer: its piece a..b (from one rope knot to the other) put in once more, joined over 24 px"""
    s = np.asarray(strip).astype(np.float32) if axis else np.asarray(strip).astype(np.float32).transpose(1, 0, 2); s = s if not axis else s.transpose(1, 0, 2)
    n = 24; one, two = s[:b], s[a:]; t = np.linspace(0, 1, n)[:, None, None]; j = one[-n:] * (1 - t) + two[:n] * t; q = np.concatenate([one[:-n], j, two[n:]]).transpose(1, 0, 2) if True else 0
    im = Image.fromarray(q.astype(np.uint8)); im = im.resize((need, im.height), Image.LANCZOS); return im if axis else im.transpose(Image.TRANSPOSE)
o = Image.new('RGBA', (OW, OH)); T, L = wy + 12, wx + 12
top, bot = f.crop((C, 0, W - C, T)), f.crop((C, H - (H - wy - wh) - 12, W - C, H)); need = OW - 2 * C
for im, y in ((top, 0), (bot, OH - bot.height)): o.paste(longer(im, need, 300 - C, 1132 - C, 1), (C, y))
lef, rig = f.crop((0, C, L, H - C)), f.crop((W - (W - wx - ww) - 12, C, W, H - C)); need = OH - 2 * C
for im, x in ((lef, 0), (rig, OW - rig.width)):
    q = longer(im.transpose(Image.TRANSPOSE), need, 60, im.height - 60, 1).transpose(Image.TRANSPOSE); o.paste(q, (x, C))
for x, sx in ((0, 0), (OW - C, W - C)):
    for y, sy in ((0, 0), (OH - C, H - C)): o.paste(f.crop((sx, sy, sx + C, sy + C)), (x, y))
o = o.resize((round(OW * K), round(OH * K)), Image.LANCZOS); o.save('assets/frame/reels.png'); print('size', o.size, 'window', [round(wx * K), round(wy * K), ww, wh]); q = Image.new('RGB', o.size, (70, 90, 130)); q.paste(o, (0, 0), o); q.save('/tmp/fxh/frame.jpg')
