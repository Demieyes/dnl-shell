"""Bad Ink's painted words (free, made in code with tools/signkit.py): the win banners, the Total Win title, every feature's
title and the three bonus tiers. Chunky raised lettering in the game's flat tones (pink ink, cream, gold) with a black outline,
on a splash of ink, so nothing on screen is a plain font or a leftover from the template (the Free Spins card still read
BAT SWARM, 29 Dec 2026).   python3 games/bad-ink/source/tools/make_titles.py [name ...]   (from the repo root)"""
import math, random, sys
sys.path.insert(0, 'tools')
from PIL import Image, ImageDraw, ImageFilter
from signkit import RAISED, fit, raised

A = 'games/bad-ink/assets/'
RAISED['pink'] = dict(face=[(255, 226, 240), (255, 128, 186), (226, 32, 122)], lit=(255, 255, 255), low=(160, 18, 79), side=[(110, 14, 60), (60, 8, 36)])
RAISED['violet'] = dict(face=[(236, 214, 255), (176, 122, 255), (122, 56, 208)], lit=(255, 255, 255), low=(78, 30, 150), side=[(58, 20, 112), (32, 10, 66)])
INK = (20, 12, 20)


def splash(w, h, rgb, seed):
    """An ink splash behind the words: a lumpy blot with drops thrown off it, flat colour and a black outline."""
    rng = random.Random(seed); Q = 2; m = Image.new('L', (w * Q, h * Q), 0); d = ImageDraw.Draw(m)
    cx, cy = w * Q / 2, h * Q / 2
    for i in range(26):
        a = math.tau * i / 26 + rng.uniform(-0.1, 0.1); r = rng.uniform(0.62, 0.98)
        x, y = cx + math.cos(a) * cx * 0.8 * r, cy + math.sin(a) * cy * 0.62 * r; k = rng.uniform(0.1, 0.2) * h * Q
        d.ellipse([x - k, y - k, x + k, y + k], fill=255)
    d.ellipse([cx - cx * 0.74, cy - cy * 0.56, cx + cx * 0.74, cy + cy * 0.56], fill=255)
    for _ in range(9):
        a = rng.uniform(0, math.tau); r = rng.uniform(0.86, 0.98); k = rng.uniform(0.02, 0.05) * h * Q
        x, y = cx + math.cos(a) * cx * r, cy + math.sin(a) * cy * r * 0.9
        d.ellipse([x - k, y - k, x + k, y + k], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(3 * Q)).point(lambda v: 255 if v > 120 else 0)
    edge = m.filter(ImageFilter.MaxFilter(4 * Q + 1))
    out = Image.new('RGBA', (w * Q, h * Q), (0, 0, 0, 0))
    out.paste(Image.new('RGBA', out.size, (*INK, 255)), (0, 0), edge); out.paste(Image.new('RGBA', out.size, (*rgb, 255)), (0, 0), m)
    return out.resize((w, h), Image.LANCZOS)


def make(path, size, lines, blot=None, tilt=-2.5, share=0.9, gap=0.74):
    W, H = size
    words = [raised(text, px, tone) for text, px, tone in lines]
    words = [w.crop(w.getbbox()) for w in words]
    high = int(sum(w.height for w in words) - (1 - gap) * sum(w.height for w in words[1:]))
    block = Image.new('RGBA', (max(w.width for w in words), high), (0, 0, 0, 0)); y = 0
    for w in words:
        block.alpha_composite(w, ((block.width - w.width) // 2, y)); y += int(w.height * gap)
    block = fit(block.rotate(tilt, resample=Image.BICUBIC, expand=True), int(W * share), int(H * share))
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if blot:
        c.alpha_composite(splash(W, H, blot, len(path)))
    c.alpha_composite(block, ((W - block.width) // 2, (H - block.height) // 2)); c.save(A + path)


PINK, DARK, VIO = (226, 32, 122), (58, 16, 74), (96, 40, 170)
B, T = 'banners/', 'titles/'
JOBS = {
    'nice': lambda: make(B + 'nice.png', (1400, 500), [('NICE WIN', 200, 'gold')], blot=DARK),
    'amazing': lambda: make(B + 'amazing.png', (1400, 500), [('AMAZING WIN', 190, 'gold')], blot=DARK),
    'epic': lambda: make(B + 'epic.png', (1400, 500), [('EPIC', 200, 'pink'), ('WIN', 190, 'gold')], blot=DARK),
    'mega': lambda: make(B + 'mega.png', (1400, 500), [('MEGA', 200, 'violet'), ('WIN', 190, 'gold')], blot=DARK),
    'insane': lambda: make(B + 'insane.png', (1400, 500), [('INSANE', 200, 'green'), ('WIN', 190, 'gold')], blot=DARK),
    'max': lambda: make(B + 'max.png', (1400, 500), [('MAX WIN', 220, 'pink')], blot=None),
    'total-win': lambda: make(T + 'total-win.png', (1000, 300), [('TOTAL WIN', 180, 'gold')], share=0.96),
    'feature-1': lambda: make(T + 'feature-1.png', (1000, 300), [('WALK-IN', 150, 'cream'), ('SPECIAL', 150, 'gold')], share=0.98),
    'feature-2': lambda: make(T + 'feature-2.png', (1000, 300), [('REGULARS', 150, 'cream'), ('ONLY', 150, 'pink')], share=0.98),
    'feature-3': lambda: make(T + 'feature-3.png', (1000, 300), [('VIP CHAIR', 170, 'gold')], share=0.96),
    'feature-4': lambda: make(T + 'feature-4.png', (1000, 300), [('TOUCH-UP', 170, 'pink')], share=0.96),
    'feature-5': lambda: make(T + 'feature-5.png', (1000, 300), [('FULL SLEEVE', 160, 'violet')], share=0.96),
    'feature-6': lambda: make(T + 'feature-6.png', (1000, 300), [('MAX INK', 180, 'pink')], share=0.96),
    'feature-7': lambda: make(T + 'feature-7.png', (1000, 300), [('COVER-UP', 170, 'pink')], share=0.96),
    'feature-8': lambda: make(T + 'feature-8.png', (1000, 300), [('SUPER', 120, 'cream'), ('COVER-UP', 160, 'pink')], share=0.98),
    'feature-9': lambda: make(T + 'feature-9.png', (1000, 300), [('MYSTERY', 150, 'green'), ('INK', 160, 'pink')], share=0.98),
    'tier-3': lambda: make(T + 'tier-3.png', (1000, 460), [('COVER-UP', 190, 'pink')], share=0.94),
    'tier-4': lambda: make(T + 'tier-4.png', (1000, 460), [('SUPER', 150, 'cream'), ('COVER-UP', 190, 'pink')], share=0.96),
    'tier-5': lambda: make(T + 'tier-5.png', (1000, 460), [('BLACKOUT', 190, 'violet')], share=0.94),
}
if __name__ == '__main__':
    for n in sys.argv[1:] or JOBS:
        JOBS[n](); print(n, end=' ', flush=True)
    print()
