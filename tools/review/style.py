#!/usr/bin/env python3
"""Is this game's art drawn like the games that passed Engine's review, or like the ones it rejected?

    python3 tools/review/style.py <id>          measures the symbols and writes release/<id>/style-contact.jpg
    python3 tools/review/style.py --bench       the numbers of every game reviewed so far

Two measurements per symbol, on a 256 px copy:
  outline   how much of the symbol's edge is a dark line (0 to 1)
  soft      how much of its inside is soft shading (0 to 1). Shown only: it does not tell passed from rejected.
On 26 December 2026 all three passed games scored 0.81 or more on outline and all four rejected ones 0.78 or less.
A good outline score is not enough: Hot Mess's first symbols scored 0.99 and were still too plain and too soft (Dylan, Dec 2026).
Blow each symbol and each win clip up to 500 px beside Goat's: same number of tones, crisp, no effect cut off by its box.
Seven games is a small sample, so the contact sheet decides too: look at it beside both groups before anything ships.
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
PASSED = ['dumpster-fire', 'goat-of-valhalla', 'vampire-husband']
REJECTED = ['captain-squawk', 'wicker-husband', 'cauldron-queen', 'gear-jammer']
NAMES = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4']


def load(game, name):
    for ext in ('png', 'webp'):
        p = ROOT / 'games' / game / 'assets' / 'symbols' / f'{name}.{ext}'
        if p.exists():
            im = Image.open(p).convert('RGBA')
            im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox())
            im.thumbnail((240, 240), Image.LANCZOS)
            out = Image.new('RGBA', (256, 256))
            out.paste(im, ((256 - im.width) // 2, (256 - im.height) // 2))
            return out
    return None


def measure(im):
    a = np.array(im)
    mask = (a[..., 3] > 200).astype(np.uint8)
    k = np.ones((3, 3), np.uint8)
    lab = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2LAB).astype(np.float32)
    light = lab[..., 0] / 255
    ring = cv2.erode(mask, k, iterations=2) - cv2.erode(mask, k, iterations=6)
    # an edge spot counts as outlined when there is something dark within the ring next to it
    dark = cv2.dilate(((light < 0.28) & (mask > 0)).astype(np.uint8), k, iterations=2)
    outline = float((dark[ring > 0]).mean()) if ring.any() else 0
    inside = cv2.erode(mask, k, iterations=7) > 0
    s = cv2.GaussianBlur(lab, (0, 0), 1.2)
    step = np.sqrt(sum(cv2.Sobel(s[..., c], cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(s[..., c], cv2.CV_32F, 0, 1) ** 2 for c in range(3))) / 8
    soft = float(((step > 0.35) & (step < 4))[inside].mean()) if inside.any() else 0
    return outline, soft


def game(id_):
    rows = [measure(im) for im in (load(id_, n) for n in NAMES) if im]
    return tuple(np.mean(rows, axis=0)) if rows else None


def main():
    if '--bench' in sys.argv:
        for label, ids in (('passed', PASSED), ('rejected', REJECTED)):
            for i in ids:
                g = game(i)
                print(f'{label:9} {i:18} outline {g[0]:.2f}  soft {g[1]:.2f}' if g else f'{label:9} {i:18} no symbols')
        return
    id_ = sys.argv[1]
    me = game(id_)
    if not me:
        sys.exit(f'no symbols in games/{id_}/assets/symbols')
    ok = [game(i) for i in PASSED]
    bad = [game(i) for i in REJECTED]
    print(f'{id_}: outline {me[0]:.2f}, soft {me[1]:.2f}')
    print('passed games:   outline %.2f to %.2f, soft %.2f to %.2f' % (min(g[0] for g in ok), max(g[0] for g in ok), min(g[1] for g in ok), max(g[1] for g in ok)))
    print('rejected games: outline %.2f to %.2f, soft %.2f to %.2f' % (min(g[0] for g in bad), max(g[0] for g in bad), min(g[1] for g in bad), max(g[1] for g in bad)))
    failed = me[0] < min(g[0] for g in ok)
    print('FAIL  the outlines are weaker than in any game that passed' if failed else 'PASS  outlined like the games that passed')
    rows = [(f'THIS GAME: {id_}', id_)] + [(f'PASSED: {i}', i) for i in PASSED] + [(f'REJECTED: {i}', i) for i in REJECTED]
    sheet = Image.new('RGB', (180 + 170 * len(NAMES), 180 * len(rows)), '#e9e6e0')
    d = ImageDraw.Draw(sheet)
    for r, (label, i) in enumerate(rows):
        d.rectangle((0, r * 180, sheet.width, r * 180 + 4), fill='#111')
        d.multiline_text((10, r * 180 + 70), label.replace(': ', ':\n'), fill='#111')
        for c, n in enumerate(NAMES):
            im = load(i, n)
            if im:
                im = im.resize((160, 160), Image.LANCZOS)
                sheet.paste(im, (180 + c * 170, r * 180 + 12), im)
    out = ROOT / 'release' / id_ / 'style-contact.jpg'
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    print('look at', out.relative_to(ROOT))
    sys.exit(1 if failed else 0)


main()
