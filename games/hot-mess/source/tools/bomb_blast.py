"""The filmed blast (30 frames of 352, from the first bomb drawing) with the bomb of the new set in it: before the blast the new bomb
glows up, and it comes back through the smoke.   python3 games/hot-mess/source/tools/bomb_blast.py   (from the repo root; needs the
first sheet, assets/symbols/live/M.webp of commit cfce66e, given as the first argument)"""
import sys, numpy as np
from PIL import Image
G = 'games/hot-mess/assets/symbols/'; F, C = 352, 6; old = Image.open(sys.argv[1]).convert('RGBA'); out = Image.new('RGBA', old.size)
w = round(F / (1024 / 460)); bomb = Image.open(G + 'M.png').convert('RGBA').resize((w, w), Image.LANCZOS); at = ((F - w) // 2, round(F * .5273 - w / 2))
def lit(k):  # k: how white it is
    a = np.array(bomb).astype(float); a[..., :3] += (np.array([255, 236, 170]) - a[..., :3]) * k; return Image.fromarray(a.astype(np.uint8))
for i in range(30):
    box = (i % C * F, i // C * F); f = old.crop((*box, box[0] + F, box[1] + F)); new = Image.new('RGBA', (F, F))
    if i < 5: new.alpha_composite(lit([0, .06, .16, .32, .55][i]), at)
    else:
        if i == 5: new.alpha_composite(lit(.85), at)
        new.alpha_composite(f)
        if i >= 11:  # the old bomb in the smoke is covered as the new one comes back
            b = np.array(bomb).astype(float); b[..., 3] *= min(1, (i - 10) / 3); g = max(0, .5 - (i - 11) * .06); b[..., :3] += (np.array([255, 120, 30]) - b[..., :3]) * g; new.alpha_composite(Image.fromarray(b.astype(np.uint8)), at)
    out.paste(new, box)
out.save(G + 'live/M.webp', quality=88, method=6)
