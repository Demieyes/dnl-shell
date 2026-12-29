"""The title screen's three labels as things from the sauce shack (tools/signkit.py; made in code, no credits): ui/sign-max.webp, a
plank on two ropes with hot sauce run over its top edge; ui/tag-1.webp and tag-2.webp, smaller planks on twine, one for each
intro film, each with its own symbol leaning on it.   python3 games/hot-mess/source/tools/make_signs.py   (from the repo root)"""
import sys
sys.path.insert(0, 'tools')
from PIL import Image
from signkit import RAISED, drips, fit, paste, plank, raised, save

A = 'games/hot-mess/assets/'
SAUCE = (214, 40, 30)
RAISED['ice'] = dict(face=[(255, 255, 255), (214, 246, 255), (140, 220, 248)], lit=(255, 255, 255), low=(44, 142, 206), side=[(22, 104, 172), (14, 66, 124)])
sym = lambda n, s: fit(Image.open(f'{A}symbols/{n}.png').convert('RGBA'), s, s)

c = plank(1100, 484, (40, 160, 1060, 446), 'flat', seed=3, ropes=(290, 810))
drips(c, 430, 700, 160, ((470, 44, 12), (530, 24, 9), (600, 62, 14), (660, 34, 10)), SAUCE, 'flat')
drips(c, 880, 1010, 160, ((915, 30, 10), (970, 50, 12)), SAUCE, 'flat')
paste(c, fit(raised('WIN UP TO', 100, 'cream'), 400, 110), 262, 322)
paste(c, fit(raised('25,000x', 150, 'gold'), 520, 170), 742, 316)
paste(c, sym('L1', 170).rotate(-14, resample=Image.BICUBIC, expand=True), 1030, 396)
save(c, A + 'ui/sign-max.webp', 1100, turn=-1.4)

for i, (text, tone, pal, turn) in enumerate((('PEPPER BOMBS', 'red', 'M', 1.8), ('GHOST PEPPER', 'ice', 'L2', -1.8)), 1):
    c = plank(760, 372, (26, 138, 734, 342), 'flat', seed=10 + i, ropes=(240, 520), rope_wide=9)
    paste(c, fit(raised(text, 120, tone), 560, 124), 330, 246)
    paste(c, sym(pal, 150).rotate(10 if i == 1 else -10, resample=Image.BICUBIC, expand=True), 668, 280)
    save(c, A + f'ui/tag-{i}.webp', 760, turn=turn)
print('signs: ui/sign-max.webp, ui/tag-1.webp, ui/tag-2.webp')
