"""ui/deck-frame.webp: the rope corner and beams of source/frame.png as a nine-slice (150 px corners) for the menu panels."""
from PIL import Image, ImageOps
f = Image.open('games/hot-mess/source/frame.png').convert('RGBA'); C, M = 150, 100
bl = f.crop((145, 805, 295, 955)); bot = f.crop((300, 805, 372, 955)).resize((M, 150), Image.LANCZOS); left = f.crop((145, 700, 295, 700 + M))
o = Image.new('RGBA', (2 * C + M, 2 * C + M)); br = ImageOps.mirror(bl); tl = ImageOps.flip(bl)
for im, at in ((bl, (0, C + M)), (br, (C + M, C + M)), (tl, (0, 0)), (ImageOps.mirror(tl), (C + M, 0)), (bot, (C, C + M)), (ImageOps.flip(bot), (C, 0)), (left, (0, C)), (ImageOps.mirror(left), (C + M, C))): o.paste(im, at)
o.save('games/hot-mess/assets/ui/deck-frame.webp', lossless=True); b = Image.new('RGB', o.size, (70, 90, 120)); b.paste(o, (0, 0), o); b.save('/tmp/gf/nf.png')
