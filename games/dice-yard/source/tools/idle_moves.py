"""Dice Yard: what every dice does while it waits (Dylan, 29 Dec 2026: "None of the dice have idle animations"). Made in code from its own picture
(tools/spritekit.py; free), beside its filmed win: symbols/live/<ID>2.webp. Each does something only it would do, starts and ends at rest.
Run from the repo root:  python3 games/dice-yard/source/tools/idle_moves.py [SYMBOL ...]"""
import math, os, sys
os.environ.setdefault('SPRITE_CANVAS', '640'); os.environ.setdefault('SPRITE_OUT', '208')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
from spritekit import *  # noqa: F401,F403
import spritekit as K
INK = (18, 10, 8)
def lids(t, colour, eyes, *at):
    """The eyes shut for a moment at each time in `at`, drawn clean on the picture before it moves: a lid in the face's colour, a thick closed line.
    eyes: (x, y, half width, half height, tilt) each."""
    k = max(window(t, a, a + 0.12, 0.045) for a in at)
    if k < 0.3: return None
    def pre(img):
        L = Layer()
        for x, y, w, h, tilt in eyes:
            a = np.linspace(0, TAU, 30); c, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            at_ = lambda u, v: (P(x + u * c - v * s_), P(y + u * s_ + v * c))
            L.poly([at_(w * math.cos(b), h * math.sin(b)) for b in a], colour)
            L.line([at_(w * 0.86 * math.cos(b), h * 0.1 + h * 0.62 * math.sin(b)) for b in np.linspace(math.pi * 0.95, math.pi * 0.05, 14)], S * 0.03, INK)
        return over(img, L.a)
    return pre
def pupils(eyes, dx, dy, r):
    """Round eyes looking somewhere else: the white is painted over the old pupil, then the pupil at its new place."""
    def pre(img):
        L = Layer()
        for x, y in eyes:
            L.circle(P(x), P(y), S * r * 1.32, (255, 255, 255)); L.circle(P(x + dx), P(y + dy), S * r, INK); L.circle(P(x + dx - 0.012), P(y + dy - 0.02), S * r * 0.3, (255, 255, 255))
        return over(img, L.a)
    return pre
def keyed(t, keys):
    out = 0.0
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1: out = v0 + (v1 - v0) * float(smooth(t0, min(t1, t0 + 0.07), t))
    return out
def frames(n, move):
    img = still('dice-yard', n); out = []
    for i in range(N):
        t = i / N; st = move(t); base = st['pre'](img) if st.get('pre') else img
        sym = warp(base, st['moves']); back, front = Layer(), Layer()
        if st.get('back'): st['back'](back)
        if st.get('front'): st['front'](front)
        f = np.clip(over(over(back.a, sym), front.a), 0, 1) * EDGE; f = cv2.resize(f, (OUT, OUT), interpolation=cv2.INTER_AREA); al = np.maximum(f[..., 3:4], 1e-6)
        out.append(Image.fromarray((np.concatenate([np.clip(f[..., :3] / al, 0, 1), f[..., 3:4]], 2) * 255 + 0.5).astype(np.uint8), 'RGBA'))
    return out

# H1 the golden rooster: struts, his comb flops, he looks one way and the other, the gold tooth catches the light
def H1(t):
    e = env(t)
    return dict(pre=lids(t, (255, 204, 12), [(0.262, 0.622, 0.15, 0.098, 2), (0.522, 0.627, 0.15, 0.098, -2)], 0.18, 0.66), moves=[part(Ell(0.55, 0.17, 0.27, 0.19), (0.52, 0.31), rot=13 * wig(t, 2) * e, sy=1 + 0.1 * abs(wig(t, 2)) * e),
        body(rot=4.5 * wig(t, 1) * e, sy=1 + 0.03 * abs(wig(t, 2)) * e, dy=-0.02 * abs(wig(t, 2)) * e)],
        front=lambda L: star(L, P(0.42), P(0.8), S * 0.11 * window(t, 0.4, 0.72, 0.12), 40 * t, (255, 255, 240), INK, 3))
# H2 the milk can: something is boiling in there: the lid rattles and hops, steam gets out, one eyebrow goes up
def H2(t):
    e = env(t); r = abs(wig(t, 4)) * window(t, 0.15, 0.85, 0.1)
    return dict(pre=lids(t, (205, 206, 210), [(0.272, 0.605, 0.112, 0.088, 4), (0.52, 0.605, 0.112, 0.088, -4)], 0.06, 0.8), back=lambda L: [puff(L, P(x + 0.1 * d * (t - t0)), P(0.2 - 0.34 * (t - t0)), S * (0.03 + 0.1 * (t - t0)), (255, 255, 255), window(t, t0, t0 + 0.4, 0.12), INK, 4) for x, d, t0 in ((0.28, -1.2, 0.18), (0.72, 1.2, 0.34), (0.3, -1, 0.5))],
        moves=[part(Ell(0.5, 0.13, 0.33, 0.155, feather=0.3), (0.5, 0.25), dy=-0.05 * r, rot=6 * wig(t, 2) * window(t, 0.15, 0.85, 0.1)),
        part(Ell(0.475, 0.49, 0.13, 0.07), (0.475, 0.5), dy=-0.035 * window(t, 0.3, 0.75, 0.1), rot=-9 * window(t, 0.3, 0.75, 0.1)),
        body(rot=1.6 * math.sin(TAU * 6 * t) * e, sx=1 + 0.025 * r, sy=1 - 0.02 * r)])
# H3 the hay bale: chews his straw, breathes deep, bits of hay float off
def H3(t):
    e = env(t); c = wig(t, 3)
    return dict(moves=[part(Ell(0.13, 0.8, 0.2, 0.115, feather=0.3), (0.29, 0.735), rot=8 * c * e), part(Ell(0.36, 0.735, 0.12, 0.08), (0.36, 0.74), sy=1 + 0.25 * c * e, dx=0.012 * c * e),
        part(Ell(0.36, 0.56, 0.25, 0.08), (0.36, 0.6), dy=-0.022 * abs(c) * e), body(sx=1 + 0.045 * wig(t, 1.5) * e, sy=1 - 0.035 * wig(t, 1.5) * e, rot=2.5 * wig(t, 1) * e)],
        front=lambda L: [L.line([(P(x + 0.07 * math.sin(9 * (t - t0))), P(y + 0.55 * (t - t0))), (P(x + 0.07 * math.sin(9 * (t - t0)) + 0.075), P(y + 0.55 * (t - t0) - 0.035))], 9, (255, 206, 60), window(t, t0, t0 + 0.42, 0.08), INK, 4) for x, y, t0 in ((0.68, 0.18, 0.12), (0.86, 0.3, 0.34), (0.1, 0.22, 0.46))])
# H4 the crate: the sprout sways and stretches, his eyes follow it, the buck teeth chatter
def H4(t):
    e = env(t); w = wig(t, 1.5)
    return dict(pre=lids(t, (176, 104, 62), [(0.235, 0.56, 0.095, 0.085, 0), (0.465, 0.595, 0.105, 0.085, 0)], 0.3, 0.76), moves=[part(Times(Ell(0.55, 0.1, 0.36, 0.21, feather=0.2), Grad(0.52, 0.29, 0.52, 0.12)), (0.52, 0.29), rot=19 * w * e),
        part(Ell(0.35, 0.8, 0.13, 0.085, feather=0.5), (0.35, 0.74), sy=1 + 0.2 * abs(wig(t, 5)) * window(t, 0.35, 0.8, 0.1)), body(rot=3 * wig(t, 1.5, 0.5) * e)])
# W the white dice: rocks with laughter behind his sign, the rays flash round him
def W(t):
    e = env(t); h = abs(wig(t, 3)) * e
    return dict(moves=[part(Grad(0.5, 0.72, 0.5, 0.56), (0.47, 0.72), dy=-0.03 * h, rot=3.4 * wig(t, 1.5) * e, sy=1 + 0.04 * h), part(Ell(0.47, 0.57, 0.13, 0.1), (0.47, 0.5), sy=1 + 0.18 * h), body(rot=2 * wig(t, 1.5, 0.5) * e)],
        front=lambda L: [star(L, P(x), P(y), S * 0.085 * window(t, t0, t0 + 0.3, 0.1), 30 + 90 * t, (255, 255, 255), INK, 3) for x, y, t0 in ((0.12, 0.2, 0.1), (0.9, 0.2, 0.32), (0.5, 0.05, 0.54))])
# S the bonus egg: something wants out: it shakes, the top lifts off the crack and light gets through
def S_(t):
    e = env(t); k = window(t, 0.3, 0.72, 0.08); sh = math.sin(TAU * 9 * t)
    return dict(back=lambda L: None, moves=[part(Grad(0.5, 0.45, 0.5, 0.37), (0.5, 0.45), dy=-0.05 * k * (0.7 + 0.3 * abs(wig(t, 5))), rot=1.6 * sh * k), body(rot=4.5 * sh * window(t, 0.05, 0.85, 0.12) * (0.4 + 0.6 * k), dy=-0.02 * k)],
        front=lambda L: [L.poly([(P(0.5 + 0.33 * s_), P(0.4)), (P(0.5 + 0.49 * s_), P(0.28 + d)), (P(0.5 + 0.47 * s_), P(0.36 + d))], (255, 214, 40), k, INK, 4) for s_ in (-1, 1) for d in (0.0, 0.09)])
# L1 the furious one: builds up, blows steam out of both ears, shakes with rage
def L1(t):
    e = env(t); b = window(t, 0.35, 0.8, 0.1); sh = math.sin(TAU * 11 * t) * b
    return dict(back=lambda L: [puff(L, P(0.5 + s_ * (0.4 + 0.26 * (t - t0))), P(0.5 - 0.3 * (t - t0)), S * (0.05 + 0.07 * (t - t0)), (255, 255, 255), window(t, t0, t0 + 0.34, 0.1), INK, 4) for s_ in (-1, 1) for t0 in (0.36, 0.52)],
        moves=[part(Ell(0.12, 0.52, 0.15, 0.17), (0.25, 0.55), sx=1 + 0.3 * abs(wig(t, 3)) * b, sy=1 + 0.24 * abs(wig(t, 3)) * b), part(Ell(0.86, 0.52, 0.15, 0.17), (0.72, 0.55), sx=1 + 0.24 * abs(wig(t, 3)) * b, sy=1 + 0.24 * abs(wig(t, 3)) * b),
        part(Ell(0.47, 0.47, 0.26, 0.11), (0.47, 0.5), dy=0.02 * b), part(Ell(0.44, 0.68, 0.2, 0.1), (0.44, 0.62), sy=1 + 0.16 * b, sx=1 + 0.05 * b), body(dx=0.014 * sh, sx=1 + 0.05 * window(t, 0.04, 0.4, 0.14), sy=1 - 0.05 * window(t, 0.04, 0.36, 0.14) + 0.04 * b)])
# L2 the weeping one: sobs, the tears swell and drip, his lip wobbles
def L2(t):
    e = env(t); sob = abs(wig(t, 2)) * e
    drop = lambda L, x, t0: L.circle(P(x), P(0.83 + 0.9 * max(0, t - t0) ** 1.6), S * 0.034, (190, 232, 255), window(t, t0, t0 + 0.3, 0.05), INK, 4)
    return dict(moves=[part(Ell(0.14, 0.72, 0.105, 0.17), (0.14, 0.57), sy=1 + 0.17 * abs(wig(t, 1.5)) * e, sx=1 + 0.08 * sob), part(Ell(0.6, 0.72, 0.105, 0.17), (0.6, 0.57), sy=1 + 0.17 * abs(wig(t, 1.5, 0.25)) * e, sx=1 + 0.08 * sob),
        wave(Ell(0.37, 0.74, 0.15, 0.07), 0.014 * e, 0.12, TAU * 5 * t, True), part(Ell(0.37, 0.42, 0.3, 0.09), (0.37, 0.45), dy=-0.022 * sob), body(sy=1 - 0.05 * sob, sx=1 + 0.03 * sob, rot=2.4 * wig(t, 1) * e)],
        front=lambda L: [drop(L, 0.14, 0.3), drop(L, 0.6, 0.52)])
# L3 the queasy one: sways, his tongue lolls, the fly buzzes about his head
def L3(t):
    e = env(t); a = TAU * 2 * t
    return dict(pre=lids(t, (158, 212, 62), [(0.228, 0.58, 0.138, 0.105, 6), (0.495, 0.587, 0.142, 0.105, 6)], 0.3, 0.52), moves=[part(Ell(0.8, 0.135, 0.19, 0.155, feather=0.22), (0.79, 0.27), dx=0.016 * math.sin(a) * e, dy=-0.026 * abs(math.sin(a * 1.5)) * e, rot=8 * math.sin(a * 3) * e),
        part(Times(Ell(0.51, 0.85, 0.12, 0.14), Grad(0.5, 0.73, 0.51, 0.86)), (0.5, 0.73), rot=20 * wig(t, 1.5) * e, sy=1 + 0.09 * e),
        wave(Ell(0.27, 0.755, 0.14, 0.06), 0.01 * e, 0.14, TAU * 3 * t, True), body(rot=5.5 * wig(t, 1) * e, sx=1 + 0.02 * wig(t, 2) * e, sy=1 - 0.02 * wig(t, 2) * e)])
# L4 the winking one: swaggers, raises the brow, winks the other eye too, his smirk grows
def L4(t):
    e = env(t); k = window(t, 0.3, 0.75, 0.1)
    return dict(pre=lids(t, (194, 96, 226), [(0.21, 0.532, 0.16, 0.118, 6)], 0.36, 0.56), moves=[part(Ell(0.53, 0.49, 0.14, 0.08), (0.53, 0.52), dy=-0.035 * k), part(Ell(0.45, 0.71, 0.23, 0.12), (0.3, 0.74), rot=-9 * k, sx=1 + 0.05 * k),
        part(Ell(0.66, 0.235, 0.16, 0.12), (0.52, 0.31), rot=-7 * abs(wig(t, 2)) * e), body(rot=-6 * float(smooth(0, 0.2, t) * (1 - smooth(0.75, 1, t))) + 1.5 * wig(t, 3) * e, dy=-0.012 * k)])
# L5 the shocked one: his eyes pop, he gulps, the feather quivers, he shivers
def L5(t):
    e = env(t); k = window(t, 0.12, 0.7, 0.08); sh = math.sin(TAU * 10 * t)
    gx = keyed(t, [(0, 0), (0.12, -0.055), (0.34, 0.03), (0.54, -0.04), (0.72, 0), (1, 0)])
    return dict(pre=pupils([(0.322, 0.597), (0.463, 0.612)], gx, 0, 0.034) if 0.12 < t < 0.8 else None, moves=[part(Times(Ell(0.7, 0.12, 0.3, 0.27, feather=0.2), Grad(0.52, 0.33, 0.62, 0.16)), (0.52, 0.33), rot=9 * wig(t, 4) * e), bulge((0.28, 0.6), 0.17, 0.3 * k), bulge((0.51, 0.605), 0.17, 0.3 * k),
        part(Ell(0.4, 0.79, 0.12, 0.12), (0.4, 0.72), sy=1 + 0.16 * k, sx=1 - 0.08 * k), part(Ell(0.4, 0.45, 0.24, 0.06), (0.4, 0.47), dy=-0.03 * k), body(dx=0.008 * sh * k, sy=1 + 0.05 * k, sx=1 - 0.03 * k)])

MOVES = {'H1': H1, 'H2': H2, 'H3': H3, 'H4': H4, 'W': W, 'S': S_, 'L1': L1, 'L2': L2, 'L3': L3, 'L4': L4, 'L5': L5}
if __name__ == '__main__':
    out = os.path.join(K.ROOT, 'games/dice-yard/assets/symbols/live'); os.makedirs('/tmp/sprites', exist_ok=True); tall = []
    for n in sys.argv[1:] or MOVES:
        fr = frames(n, MOVES[n]); sheet = Image.new('RGBA', (COLS * OUT, -(-N // COLS) * OUT))
        for i, f in enumerate(fr): sheet.paste(f, (i % COLS * OUT, i // COLS * OUT))
        sheet.save(f'{out}/{n}2.webp', 'WEBP', quality=90, method=6); s = Image.new('RGB', (12 * 160, 160), (74, 38, 34))
        for k in range(12): f = fr[k * 2].resize((160, 160), Image.LANCZOS); s.paste(f, (k * 160, 0), f)
        tall.append(s); print(n, os.path.getsize(f'{out}/{n}2.webp') // 1024, 'KB')
    o = Image.new('RGB', (12 * 160, 160 * len(tall)))
    for i, s in enumerate(tall): o.paste(s, (0, 160 * i))
    o.save('/tmp/sprites/idles.png')
