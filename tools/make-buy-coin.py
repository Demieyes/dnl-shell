"""ui/buy-coin.webp: the Buy Bonus coin, in flat tones: a gold rim, two-colour rays, the game's own face or symbol inside.
  python3 tools/make-buy-coin.py <id> <symbol> <ray colour> <ray colour> [height of the picture, 0 to 1]"""
import math, sys
from PIL import Image, ImageDraw
g, sym, a, b = sys.argv[1:5]; tall = float(sys.argv[5]) if len(sys.argv) > 5 else .66; N = 1024; INK = (44, 18, 4)
im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); d.ellipse((4, 4, N - 4, N - 4), fill=INK); d.ellipse((24, 24, N - 24, N - 24), fill=(214, 140, 28)); d.ellipse((36, 30, N - 36, N - 52), fill=(255, 206, 92)); d.ellipse((78, 78, N - 78, N - 78), fill=INK)
disc = Image.new('RGBA', (N, N), a); k = ImageDraw.Draw(disc)
for i in range(16): t = i * math.tau / 16; n = t + math.tau / 32; k.polygon([(N / 2, N / 2), (N / 2 + 900 * math.cos(t), N / 2 + 900 * math.sin(t)), (N / 2 + 900 * math.cos(n), N / 2 + 900 * math.sin(n))], fill=b)
f = Image.open(f'games/{g}/assets/symbols/{sym}.png').convert('RGBA'); f = f.crop(f.getbbox()); h = int(N * tall); f = f.resize((round(f.width * h / f.height), h), Image.LANCZOS); disc.alpha_composite(f, ((N - f.width) // 2, (N - h) // 2 - 20))
m = Image.new('L', (N, N)); ImageDraw.Draw(m).ellipse((94, 94, N - 94, N - 94), fill=255); im.paste(disc, (0, 0), m); im.resize((300, 300), Image.LANCZOS).save(f'games/{g}/assets/ui/buy-coin.webp', quality=94)
