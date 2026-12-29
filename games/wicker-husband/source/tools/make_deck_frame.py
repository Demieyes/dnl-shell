"""ui/deck-frame.webp: the board's own wooden frame (dark-edged planks, gold inner line, a steel rivet in each corner) drawn
again as a nine-slice for the bonus menu and the title signs: 400 x 400, 150 px corners. Colours are taken from
assets/frame/reels.png.   python3 games/wicker-husband/source/tools/make_deck_frame.py   (from the repo root)"""
import random
from PIL import Image, ImageDraw
Q, N, T = 3, 400, 62                     # supersample, size, the plank's thickness
src = Image.open('games/wicker-husband/assets/frame/reels.png').convert('RGB')
WOOD, GRAIN_D, GRAIN_L = src.getpixel((636, 14)), src.getpixel((636, 4)), src.getpixel((300, 20))
EDGE, GOLD, GOLD_D = (58, 32, 14), (246, 198, 74), (176, 110, 30)
im = Image.new('RGBA', (N * Q, N * Q)); d = ImageDraw.Draw(im); r = random.Random(4)
d.rounded_rectangle([0, 0, N * Q - 1, N * Q - 1], 46 * Q, fill=EDGE)
d.rounded_rectangle([5 * Q, 5 * Q, (N - 5) * Q, (N - 5) * Q], 42 * Q, fill=WOOD)
for _ in range(150):                     # grain: short strokes along each plank
    side, pos, along = r.randrange(4), r.uniform(9, T - 14), r.uniform(20, N - 20)
    length, col, w = r.uniform(30, 120), r.choice([GRAIN_D, GRAIN_L, GRAIN_L, GRAIN_L]), r.choice([1, 2, 2, 3])
    a, b = max(12, along - length / 2), min(N - 12, along + length / 2)
    x0, y0, x1, y1 = {0: (a, pos, b, pos), 1: (a, N - pos, b, N - pos), 2: (pos, a, pos, b), 3: (N - pos, a, N - pos, b)}[side]
    d.line([x0 * Q, y0 * Q, x1 * Q, y1 * Q], fill=(*col, 110), width=w * Q)
d.rounded_rectangle([(T - 9) * Q, (T - 9) * Q, (N - T + 9) * Q, (N - T + 9) * Q], 16 * Q, fill=GOLD_D)
d.rounded_rectangle([(T - 6) * Q, (T - 6) * Q, (N - T + 6) * Q, (N - T + 6) * Q], 14 * Q, fill=GOLD)
d.rounded_rectangle([T * Q, T * Q, (N - T) * Q, (N - T) * Q], 9 * Q, fill=EDGE)
hole = Image.new('L', im.size, 255); ImageDraw.Draw(hole).rounded_rectangle([(T + 3) * Q, (T + 3) * Q, (N - T - 3) * Q, (N - T - 3) * Q], 7 * Q, fill=0)
im.putalpha(Image.composite(im.getchannel('A'), Image.new('L', im.size, 0), hole))
for x in (30, N - 30):
    for y in (30, N - 30):               # rivets
        d2 = ImageDraw.Draw(im); d2.ellipse([(x - 13) * Q, (y - 13) * Q, (x + 13) * Q, (y + 13) * Q], fill=(40, 30, 28)); d2.ellipse([(x - 10) * Q, (y - 10) * Q, (x + 10) * Q, (y + 10) * Q], fill=(176, 184, 202))
        d2.ellipse([(x - 7) * Q, (y - 8) * Q, (x + 4) * Q, (y + 3) * Q], fill=(226, 232, 244))
im = im.resize((N, N), Image.LANCZOS); im.save('games/wicker-husband/assets/ui/deck-frame.webp', lossless=True)
b = Image.new('RGB', (N, N), (40, 60, 90)); b.paste(im, (0, 0), im); b.save('/tmp/gl/wh-deckframe.png'); print('deck-frame', im.size)
