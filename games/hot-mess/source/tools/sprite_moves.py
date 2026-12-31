"""Hot Mess: every symbol's own animation, made in code from its picture (tools/spritekit.py; free).
Run from the repo root:  python3 games/hot-mess/source/tools/sprite_moves.py [SYMBOL ...]
Positions are in picture units (0,0 top left of the symbol's picture, 1,1 bottom right)."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
from spritekit import *  # noqa: F401,F403

SAUCE, CREAM, ICE = (214, 40, 30), (255, 240, 200), (196, 232, 255)
# the game's fire is the crown of flames on the free spins pot, stamped again wherever something burns: always in the
# game's own drawing style. (Its foot fades out, since it always stands behind something.)
FIRE_CUT = still('hot-mess', 'S') * (smooth(P(0.31), P(0.255), Y0) * Ell(0.5, 0.2, 0.42, 0.26, feather=0.04).w(X0, Y0))[..., None]
FIRE_FOOT = (0.5, 0.3)


def fire(L, x, y, size, lean=0.0, alpha=1.0, flip=False, tall=1.0):
    """Flames standing on canvas (x, y); size 1 is the size they have on the pot."""
    if size > 0.03:
        stamp(L, FIRE_CUT, FIRE_FOOT, x, y, size, lean, alpha, flip, tall)


def drops(L, bits, x, y, age, rgb, r=13, g=900, alpha=1.0):
    for b in bits:
        ox, oy = arc(b, age, g)
        L.circle(x + ox, y + oy, r * b[4], rgb, alpha, DARK, 5)


def embers(L, bits, x, y, age, alpha=1.0):
    for b in bits:
        ox, oy = arc(b, age, -120)
        fire(L, x + ox, y + oy, 0.13 * b[4], b[5] % 40 - 20, alpha, b[5] > 180, 1.3)


# H1 the sauce bottle: shaken hard, its crown tips, sauce spits out of the top, the flame on its label flickers
H1_BITS = flying(random.Random(11), 9, 620, (-55, 55), 10)
def H1(t):
    shake = window(t, 0.04, 0.56, 0.1)
    pop = window(t, 0.46, 0.93, 0.13)
    return dict(
        moves=[
            wave(Ell(0.5, 0.72, 0.14, 0.16), 0.022 * env(t), 0.2, TAU * 3 * t),
            part(Ell(0.5, 0.14, 0.24, 0.14), (0.5, 0.26), rot=14 * spring(t, 0.5, 2.5, 3), dy=-0.03 * hop(t, 0.5, 0.75)),
            body((0.5, 0.75), rot=9 * math.sin(TAU * 5 * t) * shake, **jump(t, 0.5, 0.78, 0.05, 0.07)),
        ],
        back=lambda L: [fire(L, P(x), P(0.64), 0.78 * pop * (0.92 + 0.08 * wig(t, 6, ph)), lean + 4 * wig(t, 4, ph), 1.0, flip, 1.8) for x, lean, flip, ph in ((0.2, -24, False, 0.0), (0.8, 24, True, 0.35))],
        front=lambda L: drops(L, H1_BITS, P(0.5), P(0.24), t - 0.5, SAUCE, alpha=1 - float(smooth(0.8, 0.95, t))) if t > 0.5 else None,
    )


# H2 the drumstick: wound back and swung like a club, sauce flying off it, steam after
H2_BITS = flying(random.Random(12), 8, 700, (10, 80), 30)
def H2(t):
    back_ = window(t, 0.0, 0.3, 0.12)
    swing = -15 * back_ + 16 * window(t, 0.28, 0.5, 0.07) + 9 * spring(t, 0.5, 2, 4)
    lag = window(t, 0.3, 0.6, 0.1)
    return dict(
        moves=[
            part(Ell(0.74, 0.36, 0.24, 0.25), (0.74, 0.12), sy=1 + 0.1 * lag, sx=1 - 0.03 * lag),
            body((0.17, 0.83), rot=swing),
        ],
        front=lambda L: [
            drops(L, H2_BITS, P(0.78), P(0.30), t - 0.36, SAUCE, r=12, alpha=1 - float(smooth(0.72, 0.9, t))) if t > 0.36 else None,
            star(L, P(0.69), P(0.42), S * 0.07 * window(t, 0.4, 0.62, 0.1), 20, (255, 255, 255), DARK),
        ],
    )


# H3 the lobster: hops, both claws snap shut three times, feelers whip
def H3(t):
    snap = max(0.0, wig(t, 3.5, -0.2)) ** 2 * window(t, 0.18, 0.92, 0.1)
    open_ = window(t, 0.05, 0.9, 0.12) * 0.6
    turn = -24 * open_ + 44 * snap
    hit = lambda L: [star(L, P(x), P(0.16), S * 0.13 * snap, 15 * s, (255, 255, 255), DARK) for x, s in ((0.36, 1), (0.64, -1))] if snap > 0.25 else None
    return dict(
        moves=[
            wave(Times(Ell(0.5, 0.12, 0.2, 0.16), Grad(0.5, 0.27, 0.5, 0.04)), 0.028 * env(t), 0.34, TAU * 3 * t),
            part(Ell(0.19, 0.31, 0.155, 0.24), (0.31, 0.5), rot=turn),
            part(Ell(0.81, 0.31, 0.155, 0.24), (0.69, 0.5), rot=-turn),
            part(Ell(0.5, 0.87, 0.2, 0.1), (0.5, 0.78), sy=1 + 0.16 * snap),
            body(rot=3 * wig(t, 3.5) * env(t), **jump(t, 0.06, 0.4, 0.07, 0.08)),
        ],
        front=hit,
    )


# H4 the corn: the butter slides and wobbles, the leaves flap, kernels pop off as popcorn
H4_BITS = flying(random.Random(14), 10, 640, (-70, 70), 60)
def H4(t):
    flap = abs(wig(t, 2.5)) * env(t)
    popping = window(t, 0.22, 0.8, 0.1)
    return dict(
        moves=[
            part(Ell(0.53, 0.17, 0.21, 0.13), (0.53, 0.26), rot=7 * wig(t, 2) * env(t), dx=0.03 * wig(t, 2) * env(t), sy=1 - 0.07 * abs(wig(t, 4)) * env(t)),
            part(Ell(0.2, 0.7, 0.21, 0.24), (0.44, 0.9), rot=-11 * flap),
            part(Ell(0.8, 0.68, 0.21, 0.24), (0.54, 0.9), rot=11 * flap),
            bulge((0.46, 0.45), 0.3, 0.09 * abs(wig(t, 5)) * popping),
            body(**bounce(t, 0.08, 0.42, 0.09, 0.12, lean=5, wobble=5)),
        ],
        front=lambda L: [puff(L, P(0.48) + arc(b, t - 0.24 - 0.04 * (i % 4), 1000)[0], P(0.42) + arc(b, t - 0.24 - 0.04 * (i % 4), 1000)[1], 21 * b[4], (255, 250, 228), 1 - float(smooth(0.78, 0.94, t)), DARK, 5)
                         for i, b in enumerate(H4_BITS) if t > 0.24 + 0.04 * (i % 4)],
    )


# L1 the chilli: the flame on its tail roars up, embers fly, it rocks with a grin
L1_BITS = flying(random.Random(21), 9, 330, (-40, 30), 40)
def L1(t):
    roar = window(t, 0.1, 0.85, 0.15)
    fl = Ell(0.2, 0.5, 0.16, 0.28)
    return dict(
        moves=[
            wave(Times(fl, Grad(0.24, 0.76, 0.2, 0.26)), 0.04 * roar, 0.24, TAU * 3.5 * t),
            part(fl, (0.25, 0.76), sy=1 + 0.3 * roar * (0.8 + 0.2 * wig(t, 6)), sx=1 + 0.1 * roar),
            bulge((0.73, 0.5), 0.24, 0.09 * abs(wig(t, 3)) * env(t)),
            body((0.55, 0.9), rot=5 * wig(t, 2.5) * env(t), **jump(t, 0.06, 0.34, 0.04, 0.06)),
        ],
        back=lambda L: fire(L, P(0.17), P(0.66), 0.8 * roar * (0.92 + 0.08 * wig(t, 7)), -12 + 5 * wig(t, 5), 1.0, int(t * N) % 4 > 1, 2.2),
        front=lambda L: embers(L, L1_BITS, P(0.2), P(0.36), t - 0.2, 1 - float(smooth(0.7, 0.9, t))) if t > 0.2 else None,
    )


# L2 the frozen pepper: shivers, its icicles stretch, cold breath and snow crystals
L2_STARS = [(random.Random(22 + i).uniform(0.08, 0.92), random.Random(52 + i).uniform(0.1, 0.9), random.Random(82 + i).uniform(0, 0.5)) for i in range(7)]
def L2(t):
    e = env(t)
    cold = lambda L: [
        [puff(L, P(0.5 + side * (0.1 + 0.32 * (t - t0))), P(0.68 + 0.16 * (t - t0)), S * (0.035 + 0.09 * (t - t0)), (232, 246, 255), 0.85 * window(t, t0, t0 + 0.4, 0.12)) for side, t0 in ((-1, 0.14), (1, 0.3), (-1, 0.46))],
        [star(L, P(x), P(y), S * 0.05 * window(t, t0, t0 + 0.4, 0.15), 30, (255, 255, 255), (120, 180, 230), 3, points=6, inner=0.42) for x, y, t0 in L2_STARS if (x - 0.5) ** 2 + (y - 0.55) ** 2 > 0.1],
    ]
    return dict(
        moves=[
            part(Ell(0.3, 0.86, 0.06, 0.1), (0.3, 0.76), sy=1 + 0.3 * e * abs(wig(t, 2))),
            part(Ell(0.665, 0.81, 0.05, 0.09), (0.665, 0.72), sy=1 + 0.3 * e * abs(wig(t, 2, 0.25))),
            body(**{**bounce(t, 0.08, 0.4, 0.085, 0.12, wobble=4), 'dx': 0.03 * math.sin(TAU * 9 * t) * e}),
        ],
        post=lambda img: tint(img, None, ICE, 0.16 * e),
        front=cold,
    )


# L3 the bell pepper: its lightning bolt strikes twice, sparks crawl over it, it jolts
def L3(t):
    zap = max(window(t, 0.14, 0.34, 0.04), window(t, 0.46, 0.7, 0.04))
    rng = random.Random(int(t * N) + 300)
    def sparks(L):
        if zap < 0.3:
            return
        L.glow(P(0.56), P(0.2), S * 0.3, (255, 240, 120), 0.5 * zap)
        for _ in range(5):
            a = rng.uniform(0, TAU)
            r0, r1 = rng.uniform(0.3, 0.4), rng.uniform(0.46, 0.56)
            bolt(L, P(0.5 + r0 * math.cos(a)), P(0.56 + r0 * math.sin(a)), P(0.5 + r1 * math.cos(a + 0.3)), P(0.56 + r1 * math.sin(a + 0.3)), rng, 6, alpha=zap)
    return dict(
        moves=[
            part(Ell(0.57, 0.16, 0.18, 0.18), (0.55, 0.3), sx=1 + 0.32 * zap, sy=1 + 0.32 * zap, rot=7 * wig(t, 8) * zap),
            bulge((0.55, 0.66), 0.26, 0.07 * zap),
            body(dx=0.028 * math.sin(TAU * 12 * t) * zap, dy=-0.075 * zap, rot=5 * math.sin(TAU * 6 * t) * zap, sx=1 - 0.07 * zap + 0.06 * spring(t, 0.7, 2.5, 4), sy=1 + 0.11 * zap - 0.08 * spring(t, 0.7, 2.5, 4)),
        ],
        post=lambda img: tint(img, None, (255, 255, 235), 0.34 * zap * (0.6 + 0.4 * abs(wig(t, 10)))),
        back=lambda L: L.glow(P(0.5), P(0.55), S * 0.62, (255, 236, 90), 0.42 * zap) if zap > 0.05 else None,
        front=sparks,
    )


# L4 the purple pepper: wags its tongue, its tail ripples like a ghost's, spit flies
L4_BITS = flying(random.Random(24), 5, 420, (-110, -40), 12)
def L4(t):
    e = env(t)
    return dict(
        moves=[
            part(Ell(0.4, 0.64, 0.105, 0.09), (0.475, 0.59), rot=24 * wig(t, 3) * e, sx=1 + 0.14 * e),
            wave(Times(Ell(0.47, 0.8, 0.32, 0.24), Grad(0.47, 0.6, 0.47, 0.96)), 0.035 * e, 0.36, TAU * 2.5 * t),
            body(rot=-6 * wig(t, 1.5) * e, **jump(t, 0.08, 0.4, 0.06, 0.07)),
        ],
        front=lambda L: drops(L, L4_BITS, P(0.34), P(0.68), t - 0.3, (214, 236, 255), r=8, g=1100, alpha=1 - float(smooth(0.62, 0.78, t))) if 0.3 < t < 0.8 else None,
    )


# L5 the habanero: swells up red and trembling, then lets off steam from both sides
def L5(t):
    swell = window(t, 0.06, 0.6, 0.2)
    let = t - 0.56
    def steam(L):
        if let <= 0:
            return
        fade = 0.9 * (1 - float(smooth(0.2, 0.42, let)))
        for side in (-1, 1):
            for k in range(3):  # three puffs a side, one after another, shot straight out and drifting up as they grow
                d = let - 0.06 * k
                if d > 0:
                    puff(L, P(0.5 + side * (0.4 + 0.42 * d ** 0.6)), P(0.5 - 0.22 * d), S * (0.035 + 0.13 * d), (255, 255, 255), fade * (1 - 0.2 * k), DARK if d < 0.12 else None, 4)
    return dict(
        moves=[
            bulge((0.5, 0.6), 0.5, 0.2 * swell),
            body((0.5, 0.6), dx=0.022 * math.sin(TAU * 11 * t) * swell, sy=1 + 0.11 * swell + 0.1 * spring(t, 0.58, 2.5, 4), sx=1 + 0.11 * swell - 0.1 * spring(t, 0.58, 2.5, 4), rot=4 * spring(t, 0.58, 2.5, 4)),
        ],
        post=lambda img: tint(img, None, (230, 30, 10), 0.3 * swell),
        back=lambda L: [fire(L, P(x), P(y), size * swell * (0.92 + 0.08 * wig(t, 7, ph)), lean + 4 * wig(t, 5, ph), 1.0, flip, 1.6) for x, y, size, lean, flip, ph in ((0.24, 0.42, 0.62, -30, False, 0.0), (0.76, 0.42, 0.62, 30, True, 0.3), (0.5, 0.31, 0.72, 0, False, 0.6))],
        front=steam,
    )


# S the free spins pot: the fire on top leaps, the pot rattles, the letters swell and catch the light, sparks rise
S_BITS = flying(random.Random(31), 10, 360, (-35, 35), 90)
def Sym(t):
    e = env(t)
    fl = Ell(0.5, 0.2, 0.37, 0.22)
    beat = abs(wig(t, 2)) * e
    return dict(
        moves=[
            wave(Times(fl, Grad(0.5, 0.4, 0.5, 0.04)), 0.032 * e, 0.26, TAU * 3 * t),
            part(fl, (0.5, 0.4), sy=1 + 0.24 * e * (0.8 + 0.2 * wig(t, 5))),
            part(Ell(0.5, 0.745, 0.44, 0.28, feather=0.25), (0.5, 0.76), sx=1 + 0.07 * beat, sy=1 + 0.07 * beat),
            body(**{**bounce(t, 0.07, 0.42, 0.075, 0.11), 'rot': 4 * math.sin(TAU * 6 * t) * e}),
        ],
        post=lambda img: shine(img, (t - 0.3) / 0.45, 0.05, 0.55) if 0.3 < t < 0.75 else img,
        back=lambda L: fire(L, P(0.5), P(0.38), 1.2 * e * (0.94 + 0.06 * wig(t, 6)), 2 * wig(t, 4), 1.0, int(t * N) % 4 > 1, 1.4),
        front=lambda L: embers(L, S_BITS, P(0.5), P(0.22), t - 0.15, 1 - float(smooth(0.7, 0.9, t))) if t > 0.15 else None,
    )


if __name__ == '__main__':
    build('hot-mess', {'H1': H1, 'H2': H2, 'H3': H3, 'H4': H4, 'L1': L1, 'L2': L2, 'L3': L3, 'L4': L4, 'L5': L5, 'S': Sym})
