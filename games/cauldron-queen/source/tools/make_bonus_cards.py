"""Her on the cards that open and close the bonus (decor/card-start.webp, card-end.webp), cut out finely.   python3 source/tools/make_bonus_cards.py"""
import sys, cv2, numpy as np
from PIL import Image
sys.path.insert(0, 'source/tools'); from fine_key import fine
for out, film, n in (('card-start', 'M4', 35), ('card-end', 'bigwin', 38)):
    c = cv2.VideoCapture(f'source/character/{film}-green.mp4')
    for _ in range(n + 1): f = c.read()[1]
    im = Image.fromarray(cv2.cvtColor(fine(f, (1152, 2016)), cv2.COLOR_BGRA2RGBA)); im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 24)).getbbox())
    im = im.resize((round(im.width * 1500 / im.height), 1500), Image.LANCZOS); im.save(f'assets/decor/{out}.webp', quality=88, method=6); print(out, im.size)
