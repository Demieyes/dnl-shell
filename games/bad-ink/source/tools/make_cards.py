"""Bad Ink: the menu cards, feature cards and callouts from the painted pairs in source/art/cards (ChatGPT, 31 Dec 2026; they were
labelled placeholders until then). Two cards to a picture; the calm strip at the bottom is where the game sets the title.
    python3 games/bad-ink/source/tools/make_cards.py"""
from PIL import Image
G = 'games/bad-ink/'; SRC = G + 'source/art/cards/'; OUT = G + 'assets/cards/'
PAIRS = {1: (1, 2), 2: (3, 4), 3: (5, 6), 4: (7, 8), 5: (9, None)}   # picture -> feature slots; the tenth picture is Blackout, the five-symbol bonus
for n, (l, r) in PAIRS.items():
    im = Image.open(f'{SRC}{n}.jpg').convert('RGB'); w, h = im.size; mid = w // 2
    for slot, x0 in ((l, 0), (r, mid)):
        if not slot: continue
        c = im.crop((x0 + (6 if x0 else 0), 0, x0 + mid - (0 if x0 else 6), h))
        k = c.width * 760 // 720; d = c.crop((0, 0, c.width, k)); d.resize((720, 760), Image.LANCZOS).save(f'{OUT}deck-{slot}.jpg', quality=92)
        f = c.crop((0, 40, c.width, 40 + c.width * 400 // 640)); f = f.resize((640, 400), Image.LANCZOS); f.save(f'{OUT}feature-{slot}.jpg', quality=92)
        if slot in (7, 6): f.save(f'{OUT}callout-{1 if slot == 7 else 2}.jpg', quality=92)
