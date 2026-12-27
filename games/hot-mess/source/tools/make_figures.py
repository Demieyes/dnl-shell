"""Him on the bonus card and the total card (decor/card-start.webp, card-end.webp): a frame of his bonus clip and one of his dance.
Run from the repo root: python3 games/hot-mess/source/tools/make_figures.py"""
import cv2
from PIL import Image
src = open('games/hot-mess/source/tools/key_gator.py').read(); g = {}; exec(src[:src.index('names = sys.argv')], g)
for clip, i, out in (('bonus', 49, 'start'), ('dance', 33, 'end')):
    im = Image.fromarray(cv2.cvtColor(g['key'](g['frames_of'](clip)[i]), cv2.COLOR_BGRA2RGBA)); im = im.crop(im.getbbox()); im.save(f'games/hot-mess/assets/decor/card-{out}.webp', quality=90, method=6); print(out, im.size)
