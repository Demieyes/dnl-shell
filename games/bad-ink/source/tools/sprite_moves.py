"""Bad Ink: every symbol's own animation, made in code from its picture (tools/spritekit.py; free).
Run from the repo root:  python3 games/bad-ink/source/tools/sprite_moves.py [SYMBOL ...]
Positions are in picture units (0,0 top left of the symbol's picture, 1,1 bottom right). The art is flat cartoon with a
black outline, so the drawn bits (ink drops, puffs, stars) carry the same outline. Every symbol moves as a whole (a crouch,
a hop, a hard landing: spritekit bounce) with its own parts moving on top; studio rule 17."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
from spritekit import *  # noqa: F401,F403

G = 'bad-ink'
INK = (20, 12, 20)
PINK = (255, 47, 146)


def drops(L, bits, x, y, age, rgb, r=13, g=1000, alpha=1.0):
    for b in bits:
        ox, oy = arc(b, age, g)
        L.circle(x + ox, y + oy, r * b[4], rgb, alpha, INK, 5)


# H1 the tiger that says LION: its eyes bulge one after the other, the tongue flaps, the head rolls, drool flies
H1_BITS = flying(random.Random(11), 5, 300, (-70, -20), 10)
def H1(t):
    e = env(t)
    return dict(
        moves=[
            bulge((0.43, 0.3), 0.14, 0.32 * abs(wig(t, 2)) * e),
            bulge((0.68, 0.33), 0.12, 0.32 * abs(wig(t, 2, 0.25)) * e),
            part(Ell(0.42, 0.68, 0.1, 0.14), (0.45, 0.56), rot=16 * wig(t, 4) * e, sy=1 + 0.12 * abs(wig(t, 4)) * e),
            part(Ell(0.48, 0.36, 0.46, 0.38, feather=0.3), (0.5, 0.72), rot=7 * wig(t, 1.5) * e),
            body(**bounce(t, 0.07, 0.42, 0.085, 0.11, lean=-4, wobble=5)),
        ],
        front=lambda L: drops(L, H1_BITS, P(0.4), P(0.74), t - 0.2, (150, 205, 255), 9, 900, 1 - float(smooth(0.6, 0.8, t))) if t > 0.2 else None,
    )


# H2 the skull: its jaw chatters, the eyes roll out and back, the bones rattle, the gold tooth glints
def H2(t):
    e = env(t)
    chat = abs(wig(t, 6)) * window(t, 0.1, 0.75, 0.1)
    return dict(
        moves=[
            part(Ell(0.5, 0.6, 0.2, 0.1, feather=0.5), (0.5, 0.5), dy=0.045 * chat, sy=1 + 0.12 * chat),
            bulge((0.37, 0.33), 0.13, 0.3 * abs(wig(t, 2.5)) * e),
            bulge((0.6, 0.36), 0.13, 0.3 * abs(wig(t, 2.5, 0.3)) * e),
            part(Ell(0.5, 0.33, 0.3, 0.32, feather=0.3), (0.5, 0.66), rot=6 * wig(t, 3) * e),
            body(**{**bounce(t, 0.07, 0.42, 0.08, 0.11, wobble=5), 'rot': 3.5 * math.sin(TAU * 7 * t) * e + 5 * spring(t, 0.47, 2.5, 4.5)}),
        ],
        front=lambda L: sparkle(L, P(0.5), P(0.56), S * 0.1 * window(t, 0.3, 0.7, 0.14), 20 + 80 * t),
    )


# H3 the chicken that thinks it is an eagle: beats its wings, pecks, feathers fly
H3_BITS = flying(random.Random(33), 6, 330, (-80, 80), 60)
def H3(t):
    e = env(t)
    flap = wig(t, 3) * e
    return dict(
        moves=[
            part(Ell(0.2, 0.3, 0.24, 0.27, feather=0.35), (0.4, 0.44), rot=17 * flap, sy=1 - 0.08 * abs(flap)),
            part(Ell(0.8, 0.3, 0.24, 0.27, feather=0.35), (0.62, 0.44), rot=-17 * flap, sy=1 - 0.08 * abs(flap)),
            part(Ell(0.53, 0.18, 0.11, 0.14), (0.52, 0.32), rot=14 * wig(t, 3, 0.25) * e, dy=0.03 * abs(wig(t, 3, 0.25)) * e),
            body(**bounce(t, 0.07, 0.44, 0.09, 0.1, wobble=4)),
        ],
        front=lambda L: [L.circle(P(0.5) + arc(b, t - 0.15, 500)[0], P(0.3) + arc(b, t - 0.15, 500)[1], 8 * b[4], (255, 250, 235), 1 - float(smooth(0.55, 0.8, t)), INK, 4) for b in H3_BITS] if t > 0.15 else None,
    )


# H4 the heart with the crossed-out name: beats twice, hard, its ribbons ripple, a tear of red flies off
H4_BITS = flying(random.Random(44), 5, 320, (-60, 60), 30)
def H4(t):
    e = env(t)
    beat = max(window(t, 0.1, 0.26, 0.05), 0.75 * window(t, 0.3, 0.46, 0.05), 0.5 * window(t, 0.56, 0.7, 0.05))
    return dict(
        moves=[
            wave(Ell(0.5, 0.8, 0.5, 0.14, feather=0.5), 0.016 * e, 0.5, TAU * 2 * t, vertical=True),
            wave(Ell(0.5, 0.44, 0.48, 0.1, feather=0.5), 0.012 * e, 0.5, TAU * 2 * t + 1.2, vertical=True),
            bulge((0.5, 0.36), 0.5, 0.26 * beat),
            body((0.5, 0.6), sx=1 + 0.13 * beat - 0.05 * spring(t, 0.72, 2.5, 4), sy=1 + 0.13 * beat + 0.05 * spring(t, 0.72, 2.5, 4), rot=4 * wig(t, 1.5) * e, dy=-0.05 * beat),
        ],
        back=lambda L: L.glow(P(0.5), P(0.42), S * 0.62, (255, 60, 80), 0.55 * beat),
        front=lambda L: drops(L, H4_BITS, P(0.5), P(0.3), t - 0.12, (225, 30, 45), 10, 900, 1 - float(smooth(0.5, 0.72, t))) if t > 0.12 else None,
    )


# the five ink bottles (A, K, Q, J, 10): the bottle crouches and jumps, its cap pops up off the neck, ink of its own colour
# spits out and the label swells
def bottle(rgb, seed):
    bits = flying(random.Random(seed), 7, 420, (-55, 55), 14)
    def move(t):
        e = env(t)
        pop = hop(t, 0.12, 0.5)
        return dict(
            moves=[
                part(Ell(0.5, 0.2, 0.27, 0.13, feather=0.3), (0.5, 0.3), dy=-0.075 * pop, rot=9 * wig(t, 2) * pop),
                bulge((0.5, 0.67), 0.3, 0.16 * abs(wig(t, 2)) * e),
                body(**bounce(t, 0.08, 0.44, 0.085, 0.13, lean=5 * (1 if seed % 2 else -1), wobble=6)),
            ],
            front=lambda L: [
                drops(L, bits, P(0.5), P(0.26), t - 0.14, rgb, 12, 1100, 1 - float(smooth(0.6, 0.82, t))) if t > 0.14 else None,
                puff(L, P(0.5), P(0.18 - 0.1 * pop), S * 0.07 * window(t, 0.14, 0.4, 0.08), rgb, 0.95, INK, 5),
            ],
        )
    return move


L1 = bottle((214, 34, 34), 1)
L2 = bottle((246, 196, 28), 2)
L3 = bottle((34, 88, 210), 3)
L4 = bottle((124, 56, 196), 4)
L5 = bottle((242, 126, 24), 5)


# S the free spins horseshoe: the dice jump and tumble, the horseshoe swings, the stars burst
S_STARS = [(0.4, 0.1, 0.1), (0.42, 0.28, 0.3), (0.8, 0.27, 0.2), (0.17, 0.55, 0.42), (0.86, 0.5, 0.52)]
def Sym(t):
    e = env(t)
    toss = hop(t, 0.1, 0.5)
    return dict(
        moves=[
            part(Ell(0.66, 0.48, 0.19, 0.14, feather=0.3), (0.66, 0.5), rot=38 * toss * wig(t, 1, 0.1) + 8 * spring(t, 0.52, 3, 5), dy=-0.11 * toss),
            part(Ell(0.5, 0.32, 0.27, 0.34, feather=0.3), (0.5, 0.7), rot=9 * wig(t, 2) * e),
            wave(Ell(0.5, 0.82, 0.5, 0.16, feather=0.5), 0.014 * e, 0.5, TAU * 2 * t, vertical=True),
            body(**bounce(t, 0.07, 0.44, 0.075, 0.1, wobble=5)),
        ],
        post=lambda img: shine(img, (t - 0.3) / 0.45, 0.06, 0.6) if 0.3 < t < 0.75 else img,
        back=lambda L: L.glow(P(0.5), P(0.45), S * 0.64, (255, 214, 80), 0.6 * e),
        front=lambda L: [star(L, P(x), P(y), S * 0.07 * window(t, t0, t0 + 0.4, 0.12), 20 + 90 * t, (255, 226, 70), INK, 4, points=5, inner=0.45) for x, y, t0 in S_STARS],
    )


# W the wild: the tattoo machine buzzes and jabs into the ink, the splash swells and spits, the word bulges
W_BITS = flying(random.Random(52), 9, 430, (20, 160), 30)
def W(t):
    e = env(t)
    jab = abs(wig(t, 3)) * window(t, 0.08, 0.8, 0.1)
    buzz = math.sin(TAU * 11 * t) * e
    return dict(
        moves=[
            part(Ell(0.36, 0.28, 0.33, 0.17, rot=42, feather=0.35), (0.36, 0.28), dx=0.045 * jab + 0.01 * buzz, dy=0.045 * jab - 0.01 * buzz, rot=2.5 * buzz),
            bulge((0.66, 0.5), 0.34, 0.26 * jab),
            part(Ell(0.5, 0.8, 0.46, 0.14, feather=0.3), (0.5, 0.8), sx=1 + 0.1 * jab, sy=1 + 0.1 * jab, rot=-3 * wig(t, 3) * e),
            body((0.5, 0.6), sx=1 + 0.05 * e + 0.06 * jab, sy=1 + 0.05 * e + 0.06 * jab, rot=4 * wig(t, 1.5) * e, dy=-0.04 * jab),
        ],
        back=lambda L: L.glow(P(0.6), P(0.5), S * 0.62, PINK, 0.6 * e),
        front=lambda L: [
            drops(L, W_BITS, P(0.64), P(0.5), t - 0.1, PINK, 12, 900, 1 - float(smooth(0.6, 0.85, t))) if t > 0.1 else None,
            sparkle(L, P(0.62), P(0.5), S * 0.12 * jab, 30 + 120 * t, 0.9, (255, 240, 150)),
        ],
    )


if __name__ == '__main__':
    build(G, {'H1': H1, 'H2': H2, 'H3': H3, 'H4': H4, 'L1': L1, 'L2': L2, 'L3': L3, 'L4': L4, 'L5': L5, 'S': Sym, 'W': W})
