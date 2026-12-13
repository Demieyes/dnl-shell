# Splits the generated dumpster (source/art/dumpster_seat_gen_a.png) into the seat layers:
# back = the whole bin (drawn behind the raccoon), front = the front panel below the inside (drawn over him).
from PIL import Image
import os
here = os.path.dirname(os.path.abspath(__file__))
game = os.path.dirname(os.path.dirname(here))
im = Image.open(os.path.join(game, 'source/art/dumpster_seat_gen_a.png')).convert('RGBA')
im = im.crop(im.getchannel('A').getbbox())          # 960 x 1020
CUT = 470 - 4                                          # the inside ends at y 470 of the full picture (bbox top 4)
scale = 0.6
size = (round(im.width * scale), round(im.height * scale))
back = im.resize(size, Image.LANCZOS)
front = im.copy()
front.paste((0, 0, 0, 0), (0, 0, im.width, CUT))
front = front.resize(size, Image.LANCZOS)
out = os.path.join(game, 'assets/character')
back.save(os.path.join(out, 'seat_back.png'))
front.save(os.path.join(out, 'seat_front.png'))
print(size, 'cut', CUT / im.height)
