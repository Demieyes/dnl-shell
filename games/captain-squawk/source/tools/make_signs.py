"""Captain Squawk's title-screen labels as boards off the ship (tools/signkit.py; made in code, no credits): ui/sign-max.webp, a plank on
two ropes with the treasure chest leaning on it; ui/tag-1.webp and tag-2.webp, a smaller one for each intro film with its own symbol.
    python3 games/captain-squawk/source/tools/make_signs.py   (from the repo root)"""
import sys
sys.path.insert(0, 'tools')
from PIL import Image
from signkit import fit, paste, plank, raised, save

A = 'games/captain-squawk/assets/'
sym = lambda n, s: fit(Image.open(f'{A}symbols/{n}.png').convert('RGBA'), s, s)

c = plank(1100, 484, (40, 160, 1060, 446), 'flat', seed=9, ropes=(290, 810))
paste(c, fit(raised('WIN UP TO', 100, 'cream'), 400, 110), 262, 322)
paste(c, fit(raised('25,000x', 150, 'gold'), 460, 170), 676, 318)
paste(c, sym('P', 176).rotate(-8, resample=Image.BICUBIC, expand=True), 992, 372)
save(c, A + 'ui/sign-max.webp', 1100, turn=-1.4)
for i, (text, tone, pal, turn) in enumerate((('BROADSIDE', 'cream', 'H4', 1.8), ('MAX SQUAWK', 'gold', 'C', -1.8)), 1):
    c = plank(760, 372, (26, 138, 734, 342), 'flat', seed=30 + i, ropes=(240, 520), rope_wide=9)
    paste(c, fit(raised(text, 120, tone), 540, 124), 320, 246)
    paste(c, sym(pal, 160).rotate(10 if i == 1 else -10, resample=Image.BICUBIC, expand=True), 668, 276)
    save(c, A + f'ui/tag-{i}.webp', 760, turn=turn)
print('signs: ui/sign-max.webp, ui/tag-1.webp, ui/tag-2.webp')
