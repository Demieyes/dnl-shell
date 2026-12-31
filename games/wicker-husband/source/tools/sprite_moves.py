"""Wicker Husband: every symbol's own animation, made in code from its picture (tools/spritekit.py; free).
Run from the repo root:  python3 games/wicker-husband/source/tools/sprite_moves.py [SYMBOL ...]
Positions are in picture units (0,0 top left of the symbol's picture, 1,1 bottom right). The art is painted, so the
drawn effects are soft: glows, twinkles, smoke; and the fire is the wild's own flames."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
from spritekit import *  # noqa: F401,F403

G = 'wicker-husband'


def rising(L, bits, x, y, age, kind, alpha=1.0, g=-150):
    for b in bits:
        ox, oy = arc(b, age, g)
        if kind == 'ember':
            ember(L, x + ox, y + oy, 7 * b[4], alpha)
        else:
            sparkle(L, x + ox, y + oy, 16 * b[4], b[5], alpha)


# H1 the husband: nods, pumps his thumbs-up, his sunglasses catch the sun
def H1(t):
    e = env(t)
    pump = abs(wig(t, 1.5)) * e
    glasses = Ell(0.5, 0.31, 0.22, 0.09)
    return dict(
        moves=[
            part(Ell(0.5, 0.7, 0.17, 0.19), (0.62, 0.92), rot=-12 * pump, dy=-0.07 * pump),
            part(Ell(0.42, 0.26, 0.36, 0.28), (0.42, 0.54), rot=9 * wig(t, 1.5) * e, dy=0.03 * abs(wig(t, 3)) * e),
            body(**bounce(t, 0.07, 0.42, 0.085, 0.11, lean=-4, wobble=5)),
        ],
        post=lambda img: shine(img, (t - 0.25) / 0.4, 0.05, 0.9, mask=glasses) if 0.25 < t < 0.65 else img,
        front=lambda L: sparkle(L, P(0.67), P(0.27), S * 0.11 * window(t, 0.38, 0.72, 0.12), 20 + 60 * t),
    )


# H2 the grill: the flames leap and sway, the steaks sizzle, embers and smoke rise, it rattles on its legs
H2_BITS = flying(random.Random(41), 9, 300, (-30, 30), 70)
def H2(t):
    e = env(t)
    fl = Ell(0.57, 0.29, 0.22, 0.19)
    return dict(
        moves=[
            wave(Times(fl, Grad(0.57, 0.46, 0.57, 0.12)), 0.028 * e, 0.22, TAU * 3 * t),
            part(fl, (0.57, 0.46), sy=1 + 0.3 * e * (0.8 + 0.2 * wig(t, 5)), sx=1 + 0.06 * e),
            bulge((0.57, 0.45), 0.2, 0.07 * abs(wig(t, 4)) * e),
            body(**{**bounce(t, 0.06, 0.38, 0.08, 0.11, wobble=4), 'rot': 3 * math.sin(TAU * 5 * t) * e + 4 * spring(t, 0.43, 2.5, 4.5)}),
        ],
        back=lambda L: L.glow(P(0.55), P(0.38), S * 0.56, (255, 150, 40), 0.6 * e),
        front=lambda L: [
            rising(L, H2_BITS, P(0.57), P(0.26), t - 0.12, 'ember', 1 - float(smooth(0.7, 0.9, t))) if t > 0.12 else None,
            [smoke(L, P(x - 0.1 * (t - t0)), P(0.14 - 0.3 * (t - t0)), S * (0.05 + 0.16 * (t - t0)), (226, 222, 220), 0.75 * window(t, t0, t0 + 0.45, 0.15)) for x, t0 in ((0.62, 0.2), (0.5, 0.38))],
        ],
    )


# H3 the cooler: the bottles clink against each other, the ice jumps, frost twinkles, cold mist rolls off
H3_STARS = [(0.3, 0.44, 0.1), (0.52, 0.4, 0.28), (0.74, 0.46, 0.46), (0.16, 0.62, 0.36), (0.86, 0.6, 0.18), (0.6, 0.78, 0.54)]
def H3(t):
    e = env(t)
    clink = lambda ph: 13 * wig(t, 3, ph) * e
    return dict(
        moves=[
            part(Ell(0.235, 0.34, 0.07, 0.14, rot=-22), (0.3, 0.47), rot=clink(0.0)),
            part(Ell(0.37, 0.31, 0.06, 0.14, rot=-14), (0.4, 0.45), rot=clink(0.25)),
            part(Ell(0.555, 0.3, 0.06, 0.15, rot=-4), (0.56, 0.45), rot=clink(0.5)),
            part(Ell(0.72, 0.37, 0.07, 0.15, rot=28), (0.66, 0.5), rot=clink(0.75)),
            bulge((0.5, 0.47), 0.3, 0.06 * abs(wig(t, 3)) * e),
            body(**bounce(t, 0.06, 0.4, 0.085, 0.12, wobble=4)),
        ],
        post=lambda img: shine(img, (t - 0.35) / 0.45, 0.06, 0.45, mask=Ell(0.5, 0.72, 0.46, 0.24)) if 0.35 < t < 0.8 else img,
        front=lambda L: [
            [sparkle(L, P(x), P(y), S * 0.075 * window(t, t0, t0 + 0.36, 0.12), 25 + 80 * t) for x, y, t0 in H3_STARS],
            [smoke(L, P(0.12 - 0.08 * (t - t0)), P(0.3 - 0.26 * (t - t0)), S * (0.05 + 0.14 * (t - t0)), (226, 244, 255), 0.7 * window(t, t0, t0 + 0.5, 0.15)) for t0 in (0.12, 0.34)],
        ],
    )


# H4 the lawn chair: drops as if someone sat down, springs back, the cup on the arm sloshes
H4_BITS = flying(random.Random(44), 5, 380, (-35, 25), 12)
def H4(t):
    sit = window(t, 0.06, 0.3, 0.08)
    sp = spring(t, 0.28, 3, 3.5)
    return dict(
        moves=[
            part(Ell(0.11, 0.34, 0.1, 0.13), (0.12, 0.44), rot=16 * sp - 10 * sit),
            wave(Ell(0.55, 0.3, 0.24, 0.26), 0.012 * env(t), 0.32, TAU * 2 * t),
            body(sy=1 - 0.18 * sit + 0.13 * sp, sx=1 + 0.11 * sit - 0.08 * sp, rot=-4 * sit + 3 * sp, dy=-0.05 * max(0.0, sp)),
        ],
        front=lambda L: [L.glow(P(0.11) + arc(b, t - 0.2, 1100)[0], P(0.26) + arc(b, t - 0.2, 1100)[1], 9 * b[4], (255, 214, 120), 0.95 * (1 - float(smooth(0.5, 0.66, t)))) for b in H4_BITS] if 0.2 < t < 0.7 else None,
    )


# L1 the hot dog: wriggles in its bun, the mustard ripples, it hops, steam comes off
def L1(t):
    e = env(t)
    return dict(
        moves=[
            wave(Ell(0.5, 0.47, 0.42, 0.17, rot=-33, feather=0.6), 0.02 * e, 0.42, TAU * 2.5 * t, vertical=True),
            body((0.5, 0.85), **{**bounce(t, 0.06, 0.4, 0.1, 0.12), 'rot': -7 * wig(t, 2) * e}),
        ],
        post=lambda img: shine(img, (t - 0.3) / 0.4, 0.05, 0.4) if 0.3 < t < 0.7 else img,
        front=lambda L: [smoke(L, P(x), P(0.24 - 0.3 * (t - t0)), S * (0.04 + 0.13 * (t - t0)), (250, 246, 240), 0.7 * window(t, t0, t0 + 0.42, 0.14)) for x, t0 in ((0.5, 0.3), (0.7, 0.42), (0.36, 0.5))],
    )


# L2 the burger: jumps, its layers spread apart in the air and stack back down with a squash
def L2(t):
    air = hop(t, 0.1, 0.52)
    land = window(t, 0.5, 0.66, 0.06)
    return dict(
        moves=[
            part(Ell(0.5, 0.2, 0.48, 0.2, feather=0.5), (0.5, 0.36), dy=-0.085 * air, rot=5 * air),
            part(Ell(0.5, 0.42, 0.5, 0.1, feather=0.6), (0.5, 0.42), dy=-0.045 * air),
            part(Ell(0.5, 0.6, 0.5, 0.1, feather=0.6), (0.5, 0.6), dy=-0.018 * air),
            body(dy=-0.1 * air, sy=1 - 0.07 * window(t, 0, 0.1, 0.05) - 0.1 * land + 0.05 * spring(t, 0.62, 2.5, 4), sx=1 + 0.05 * window(t, 0, 0.1, 0.05) + 0.08 * land),
        ],
        front=lambda L: [sparkle(L, P(x), P(y), S * 0.07 * window(t, t0, t0 + 0.3, 0.1), 40 * t) for x, y, t0 in ((0.2, 0.3, 0.5), (0.82, 0.36, 0.56), (0.5, 0.1, 0.62))],
    )


# L3 the flip-flop: lifts its toe and slaps down twice, kicking up dust
def L3(t):
    lift = max(hop(t, 0.06, 0.4), hop(t, 0.46, 0.74))
    slap = max(window(t, 0.38, 0.5, 0.04), window(t, 0.72, 0.84, 0.04))
    return dict(
        moves=[
            bulge((0.45, 0.4), 0.3, 0.06 * slap),
            body((0.24, 0.8), rot=-16 * lift + 3 * slap, sx=1 + 0.05 * slap, sy=1 - 0.05 * slap),
        ],
        front=lambda L: [smoke(L, P(0.8 + 0.14 * d * side), P(0.16 + 0.1 * side - 0.1 * d), S * (0.035 + 0.2 * d), (236, 220, 196), 0.75 * (1 - float(smooth(0.06, 0.2, d))))
                         for t0 in (0.4, 0.74) for side in (-1, 1) for d in [t - t0] if 0 < d < 0.2],
    )


# L4 the horseshoe: swings like a bell on its nail, light runs round the steel, its tips twinkle
def L4(t):
    swing = 15 * math.sin(TAU * 2 * t) * env(t, 0.08, 0.5)
    return dict(
        moves=[body((0.5, 0.08), rot=swing, **{k: v for k, v in jump(t, 0.04, 0.26, 0.03, 0.04).items() if k != 'dy'})],
        post=lambda img: shine(img, (t - 0.2) / 0.5, 0.06, 0.8) if 0.2 < t < 0.72 else img,
        front=lambda L: [sparkle(L, P(x), P(0.16), S * 0.1 * window(t, t0, t0 + 0.34, 0.1), 30 + 90 * t) for x, t0 in ((0.26, 0.3), (0.74, 0.46))],
    )


# L5 the bottle cap: flicked up, spins over twice like a coin, lands with a flash on its star
def L5(t):
    air = hop(t, 0.06, 0.74)
    u = float(smooth(0.06, 0.74, t))
    flip = math.cos(TAU * 2 * u)
    flip = math.copysign(max(abs(flip), 0.1), flip)
    land = window(t, 0.72, 0.9, 0.05)
    return dict(
        moves=[
            bulge((0.5, 0.5), 0.3, 0.1 * land),
            body((0.5, 0.5), sx=flip * (1 + 0.06 * land), sy=1 - 0.06 * land + 0.04 * air, dy=-0.13 * air),
        ],
        post=lambda img: tint(shine(img, (t - 0.7) / 0.25, 0.07, 0.7) if 0.7 < t < 0.95 else img, None, (255, 255, 255), 0.25 * land),
        back=lambda L: L.glow(P(0.5), P(0.5), S * 0.55, (190, 120, 255), 0.55 * land),
        front=lambda L: [sparkle(L, P(x), P(y), S * 0.09 * land, 45 * t, land) for x, y in ((0.22, 0.2), (0.8, 0.3), (0.72, 0.82))],
    )


# S the bonus cap: hops and tips its peak, the crown gleams, the ribbon ripples, gold glints burst round it
S_BITS = flying(random.Random(51), 9, 300, (0, 360), 150)
def Sym(t):
    e = env(t)
    return dict(
        moves=[
            wave(Ell(0.5, 0.74, 0.52, 0.15, feather=0.5), 0.013 * e, 0.5, TAU * 2 * t, vertical=True),
            part(Ell(0.5, 0.74, 0.44, 0.13, feather=0.3), (0.5, 0.74), sx=1 + 0.06 * abs(wig(t, 2)) * e, sy=1 + 0.06 * abs(wig(t, 2)) * e),
            part(Ell(0.5, 0.34, 0.5, 0.3, feather=0.3), (0.5, 0.6), rot=-11 * hop(t, 0.1, 0.5), dy=-0.06 * hop(t, 0.1, 0.5)),
            body(**bounce(t, 0.07, 0.44, 0.07, 0.1, wobble=5)),
        ],
        post=lambda img: shine(img, (t - 0.3) / 0.45, 0.06, 0.7) if 0.3 < t < 0.75 else img,
        back=lambda L: L.glow(P(0.5), P(0.45), S * 0.64, (255, 214, 80), 0.7 * e),
        front=lambda L: [
            sparkle(L, P(0.535), P(0.2), S * 0.13 * window(t, 0.3, 0.7, 0.14), 20 + 70 * t),
            rising(L, S_BITS, P(0.5), P(0.42), t - 0.16, 'star', window(t, 0.16, 0.8, 0.12), 0) if t > 0.16 else None,
        ],
    )


# W the wild: its flames lick and sway, the word swells and catches the light, embers fly up
W_BITS = flying(random.Random(52), 10, 320, (-50, 50), 150)
def W(t):
    e = env(t)
    core = Ell(0.5, 0.52, 0.33, 0.3, feather=0.5)
    beat = abs(wig(t, 2)) * e
    return dict(
        moves=[
            wave(Inv(core), 0.04 * e, 0.24, TAU * 3 * t),
            wave(Inv(core), 0.026 * e, 0.3, TAU * 2.5 * t + 1.3, vertical=True),
            part(Ell(0.5, 0.5, 0.44, 0.19, feather=0.25), (0.5, 0.5), sx=1 + 0.12 * beat, sy=1 + 0.12 * beat, rot=-4 * wig(t, 2) * e),
            part(All(), (0.5, 0.5), sx=1 + 0.05 * e + 0.07 * beat, sy=1 + 0.05 * e + 0.07 * beat, rot=4 * wig(t, 2) * e),
        ],
        post=lambda img: shine(img, (t - 0.28) / 0.45, 0.06, 0.75, mask=Ell(0.5, 0.5, 0.46, 0.2)) if 0.28 < t < 0.75 else img,
        back=lambda L: L.glow(P(0.5), P(0.5), S * 0.66, (255, 140, 30), 0.7 * e),
        front=lambda L: rising(L, W_BITS, P(0.5), P(0.3), t - 0.1, 'ember', 1 - float(smooth(0.72, 0.92, t))) if t > 0.1 else None,
    )


# M1 to M5, his five move tiles (a comic panel each): the panel punches out and shakes, and the action inside it moves
# (the fire he breathes, the drink he throws, his belly flop, the mower's smoke, the burp); light runs across it
def panel(inside, amp=0.02, extra=None):
    def move(t):
        e = env(t)
        punch = window(t, 0.04, 0.34, 0.08)
        moves = [wave(inside, 1.7 * amp * e, 0.22, TAU * 3 * t), wave(inside, amp * e, 0.3, TAU * 2.5 * t + 1.0, vertical=True)]
        if extra:
            moves.append(extra(t))
        moves.append(body((0.5, 0.5), sx=1 + 0.15 * punch + 0.07 * spring(t, 0.34, 3, 4), sy=1 + 0.15 * punch + 0.07 * spring(t, 0.34, 3, 4),
                          rot=5.5 * math.sin(TAU * 5 * t) * window(t, 0.04, 0.55, 0.1), dx=0.012 * math.sin(TAU * 9 * t) * e))
        return dict(moves=moves, post=lambda img: shine(img, (t - 0.36) / 0.42, 0.06, 0.5) if 0.36 < t < 0.8 else img)
    return move


M1 = panel(Ell(0.68, 0.52, 0.24, 0.26, feather=0.6), 0.022)
M2 = panel(Ell(0.66, 0.4, 0.26, 0.3, feather=0.6), 0.02)
M3 = panel(Ell(0.5, 0.5, 0.36, 0.36, feather=0.7), 0.008, lambda t: bulge((0.5, 0.55), 0.4, 0.12 * abs(wig(t, 3)) * env(t)))
M4 = panel(Ell(0.28, 0.25, 0.2, 0.2, feather=0.6), 0.022, lambda t: part(Ell(0.5, 0.66, 0.38, 0.24, feather=0.6), (0.5, 0.66), dx=0.012 * math.sin(TAU * 10 * t) * env(t)))
M5 = panel(Ell(0.7, 0.5, 0.24, 0.3, feather=0.6), 0.024, lambda t: bulge((0.4, 0.45), 0.3, 0.08 * abs(wig(t, 3)) * env(t)))


if __name__ == '__main__':
    build(G, {'H1': H1, 'H2': H2, 'H3': H3, 'H4': H4, 'L1': L1, 'L2': L2, 'L3': L3, 'L4': L4, 'L5': L5, 'S': Sym, 'W': W, 'M1': M1, 'M2': M2, 'M3': M3, 'M4': M4, 'M5': M5})
