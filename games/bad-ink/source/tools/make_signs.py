"""Bad Ink's title-screen labels as shop signs (tools/signkit.py; made in code, no credits): ui/sign-max.webp, a board on two
ropes with pink ink run over its top edge and the wild leaning on it; ui/tag-1.webp and tag-2.webp, smaller boards, one for each
intro film, each with its own symbol.   python3 games/bad-ink/source/tools/make_signs.py   (from the repo root)"""
import sys
sys.path.insert(0, 'tools')
from PIL import Image
from signkit import RAISED, drips, fit, paste, plank, raised, save

A = 'games/bad-ink/assets/'
INK = (226, 32, 122)
RAISED['pink'] = dict(face=[(255, 226, 240), (255, 128, 186), (226, 32, 122)], lit=(255, 255, 255), low=(160, 18, 79), side=[(110, 14, 60), (60, 8, 36)])
sym = lambda n, s: fit(Image.open(f'{A}symbols/{n}.png').convert('RGBA'), s, s)

c = plank(1100, 484, (40, 160, 1060, 446), 'flat', seed=7, ropes=(290, 810))
drips(c, 430, 700, 160, ((470, 44, 12), (530, 24, 9), (600, 62, 14), (660, 34, 10)), INK, 'flat')
drips(c, 880, 1010, 160, ((915, 30, 10), (970, 50, 12)), INK, 'flat')
paste(c, fit(raised('WIN UP TO', 100, 'cream'), 400, 110), 262, 322)
paste(c, fit(raised('50,000x', 150, 'gold'), 520, 170), 742, 316)
paste(c, sym('W', 172).rotate(-12, resample=Image.BICUBIC, expand=True), 1030, 396)
save(c, A + 'ui/sign-max.webp', 1100, turn=-1.4)

for i, (text, tone, pal, turn) in enumerate((('COVER-UP', 'pink', 'L5', 1.8), ('MAX INK', 'gold', 'H1', -1.8)), 1):
    c = plank(760, 372, (26, 138, 734, 342), 'flat', seed=20 + i, ropes=(240, 520), rope_wide=9)
    paste(c, fit(raised(text, 120, tone), 540, 124), 320, 246)
    paste(c, sym(pal, 160).rotate(10 if i == 1 else -10, resample=Image.BICUBIC, expand=True), 668, 276)
    save(c, A + f'ui/tag-{i}.webp', 760, turn=turn)
print('signs: ui/sign-max.webp, ui/tag-1.webp, ui/tag-2.webp')
