"""The title screen's three labels as things from his yard (tools/signkit.py; made in code, no credits): ui/sign-max.webp, a
painted cedar board on two ropes; ui/tag-1.webp and tag-2.webp, smaller boards on twine, one for each intro film. The words
are carved from the same gold and silver wood as every other word in the game (make_titles.py).
    python3 source/tools/make_signs.py   (from games/wicker-husband)"""
import sys
sys.path.insert(0, 'source/tools')
sys.path.insert(0, '../../tools')
from PIL import Image
from make_titles import FIRE, GOLD, SILVER, build
from signkit import fit, paste, plank, save

sym = lambda n, s: fit(Image.open(f'assets/symbols/{n}.png').convert('RGBA'), s, s)

c = plank(1100, 478, (40, 160, 1060, 440), 'painted', seed=3, ropes=(290, 810))
paste(c, fit(build([('WIN UP TO', 110, SILVER)], tilt=0), 400, 120), 250, 308)
paste(c, fit(build([('50,000x', 150, GOLD)], tilt=0), 520, 176), 716, 304)
paste(c, sym('L5', 120).rotate(-10, resample=Image.BICUBIC, expand=True), 1010, 392)
save(c, 'assets/ui/sign-max.webp', 1100, turn=-1.4)

for i, (text, tone, pal, turn) in enumerate((('STICKY WICKER', GOLD, 'W', 1.8), ('MAX WICKER', FIRE, 'S', -1.8)), 1):
    c = plank(760, 364, (26, 138, 734, 336), 'painted', seed=10 + i, ropes=(240, 520), rope_wide=9)
    paste(c, fit(build([(text, 120, tone)], tilt=0), 540, 132), 320, 240)
    paste(c, sym(pal, 150).rotate(8 if i == 1 else -8, resample=Image.BICUBIC, expand=True), 664, 274)
    save(c, f'assets/ui/tag-{i}.webp', 760, turn=turn)
print('signs: ui/sign-max.webp, ui/tag-1.webp, ui/tag-2.webp')
