"""ui/deck-frame.webp: the board's own neon sign box (assets/frame/reels.png) as a nine-slice (150 px corners) for the menu panel."""
from PIL import Image
A = 'games/bad-ink/assets/'; f = Image.open(A + 'frame/reels.png').convert('RGBA'); W, H = f.size; E, C, M = 96, 150, 100
o = Image.new('RGBA', (2 * C + M, 2 * C + M)); X, Y = W // 2 + 11, H // 2 + 7  # a stretch with no scratch in it, so nothing smears
xs = ((0, E, 0, C), (X, X + 1, C, M), (W - E, W, C + M, C)); ys = ((0, E, 0, C), (Y, Y + 1, C, M), (H - E, H, C + M, C))
for x0, x1, x, w in xs:
    for y0, y1, y, h in ys:
        if w == M and h == M: continue
        o.paste(f.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS), (x, y))
o.save(A + 'ui/deck-frame.webp', lossless=True)
