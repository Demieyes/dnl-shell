# Cuts the fires painted into the bonus backgrounds into transparent overlays, so the game can
# animate the painted fire itself (no extra flames). Flame pixels: bright, saturated, red to yellow
# or pink. Writes assets/decor/painted_fire_<set>_<n>.png and prints the boxes for game.js.
import os
import numpy as np
from PIL import Image, ImageFilter

here = os.path.dirname(os.path.abspath(__file__))
game = os.path.dirname(os.path.dirname(here))
BOXES = {  # picture fractions x0, y0, x1, y1
    'wide': ('backgrounds/bonus.jpg', [(0.0, 0.27, 0.15, 0.67), (0.875, 0.38, 1.0, 0.69)]),
    'tall': ('backgrounds/bonus.portrait.jpg', [(0.0, 0.70, 0.18, 0.86), (0.83, 0.71, 1.0, 0.87)]),
}
for name, (src, boxes) in BOXES.items():
    im = Image.open(os.path.join(game, 'assets', src)).convert('RGB')
    W, H = im.size
    for n, (x0, y0, x1, y1) in enumerate(boxes):
        box = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))
        crop = im.crop(box)
        hsv = np.asarray(crop.convert('HSV')).astype(float)
        h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
        flame = (((h >= 34) & (h < 62) & (v > 0.8)) | ((h > 290) & (v > 0.7)) | ((h < 34) & (v > 0.96) & (s > 0.55))) & (s > 0.3)
        mask = Image.fromarray((flame * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2))
        out = crop.convert('RGBA')
        out.putalpha(mask)
        path = f'decor/painted_fire_{name}_{n}.png'
        out.save(os.path.join(game, 'assets', path))
        print(name, n, path, [round(x0, 3), round(y0, 3), round(x1, 3), round(y1, 3)], 'flame share', round(flame.mean(), 3))
