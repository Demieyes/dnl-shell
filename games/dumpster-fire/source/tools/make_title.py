# Feature-title lettering (1000x300, orange-gold gradient, dark brown outline and drop shadow), drawn to match the
# art batch's titles. Used when a title changes: python3 make_title.py "TRASH FIRE" ../../assets/titles/feature-7.png
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
text, out = sys.argv[1], sys.argv[2]
W, H = 1000, 300
FONT = '/home/claude/fonts/titan-one.ttf'
size = 112
while True:
    font = ImageFont.truetype(FONT, size)
    l, t, r, b = font.getbbox(text)
    if r - l <= W - 70 or size <= 60: break
    size -= 4
x = (W - (r - l)) // 2 - l; y = (H - (b - t)) // 2 - t + 6
mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).text((x, y), text, font=font, fill=255)
outline = Image.new('L', (W, H), 0); ImageDraw.Draw(outline).text((x, y), text, font=font, fill=255, stroke_width=14)
shadow = outline.filter(ImageFilter.GaussianBlur(6))
grad = Image.new('RGBA', (W, H))
top, mid, bot = (255, 236, 120), (255, 178, 52), (238, 112, 22)
gl, gt = y + t, y + b
for yy in range(H):
    f = min(1, max(0, (yy - gl) / max(1, gt - gl)))
    c = [int(top[i] + (mid[i] - top[i]) * f * 2) if f < 0.5 else int(mid[i] + (bot[i] - mid[i]) * (f - 0.5) * 2) for i in range(3)]
    ImageDraw.Draw(grad).line([(0, yy), (W, yy)], fill=tuple(c) + (255,))
img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
img.paste(Image.new('RGBA', (W, H), (40, 14, 4, 170)), (6, 10), shadow)
img.paste(Image.new('RGBA', (W, H), (74, 28, 8, 255)), (0, 0), outline)
img.paste(grad, (0, 0), mask)
img.save(out)
print(out, size)
