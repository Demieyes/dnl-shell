"""Full Service: every symbol's own animation, made in code from its picture (tools/spritekit.py; free).
Run from the repo root:  python3 games/full-service/source/tools/sprite_moves.py [SYMBOL ...]
Positions in picture units. Each moves as the thing it is: the car revs, the engine shakes and its wheel hums, the dice swing."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
from spritekit import *  # noqa: F401,F403
G = 'full-service'

def bubbles(L, bits, x, y, age, g=-260, r=13, alpha=1.0):
    """soap bubbles that float up: a clear rim, a white shine"""
    for b in bits:
        ox, oy = arc(b, age, g); q = r * b[4]
        L.glow(x + ox, y + oy, q * 1.25, (190, 240, 250), .55 * alpha); L.line([(x + ox + q * math.cos(a), y + oy + q * math.sin(a)) for a in np.linspace(0, TAU, 22)], 3, (235, 253, 255), .9 * alpha); L.circle(x + ox - q * .32, y + oy - q * .36, q * .2, (255, 255, 255), alpha)
def out(t, a=.6, b=.85): return 1 - float(smooth(a, b, t))

# H1 the hot rod: revs on its springs, nose up, headlights flash, exhaust puffs
H1_B = flying(random.Random(1), 5, 230, (60, 120), 14)
def H1(t):
    e = env(t); rev = window(t, .08, .42, .08); go = window(t, .4, .62, .07)
    return dict(moves=[part(Ell(.5, .42, .5, .36, feather=.3), (.5, .8), rot=1.1 * math.sin(TAU * 13 * t) * rev, dy=-.012 * abs(wig(t, 9)) * rev),
                       body((.7, .86), rot=-9 * go + 5 * spring(t, .6, 2.5, 4), dx=-.05 * go, dy=-.05 * go, sx=1 + .05 * go, sy=1 - .03 * rev + .05 * spring(t, .6, 2.5, 4))],
                front=lambda L: [L.glow(P(.13), P(.33), S * .2 * k, (255, 240, 170), .8 * k) or L.glow(P(.56), P(.35), S * .2 * k, (255, 240, 170), .8 * k) for k in [max(window(t, .12, .24, .04), window(t, .3, .62, .06))] if k > .02],
                back=lambda L: [smoke(L, P(.95) + arc(b, t - .1)[0], P(.72) + arc(b, t - .1, -200)[1], S * .06 * b[4] * (1 + 2 * (t - .1)), (235, 235, 240), .8 * out(t, .4, .8)) for b in H1_B] if t > .1 else None)
# H2 the engine: shakes, its air filter hops, the wheel turns, sparks
H2_B = flying(random.Random(2), 7, 420, (-70, 70), 20)
def H2(t):
    e = env(t); r = window(t, .08, .72, .1)
    return dict(moves=[part(Ell(.54, .8, .2, .2, feather=.4), (.54, .8), rot=4 * math.sin(TAU * 7 * t) * r, sx=1 + .05 * abs(wig(t, 5)) * r, sy=1 + .05 * abs(wig(t, 5)) * r),
                       part(Ell(.5, .14, .32, .16, feather=.35), (.5, .3), rot=5 * wig(t, 5) * r, dy=-.05 * abs(wig(t, 4)) * r),
                       part(Ell(.16, .36, .17, .15), (.3, .5), rot=5 * wig(t, 6) * r), part(Ell(.84, .36, .17, .15), (.7, .5), rot=-5 * wig(t, 6) * r),
                       body(**{**bounce(t, .07, .4, .06, .08), 'rot': 1.6 * math.sin(TAU * 12 * t) * r})],
                front=lambda L: [ember(L, P(.5) + arc(b, t - .16, 900)[0], P(.36) + arc(b, t - .16, 900)[1], 9 * b[4], out(t, .45, .7)) for b in H2_B] if t > .16 else None)
# H3 the helmet: nods, a shine runs across the visor
def H3(t):
    k = float(smooth(.18, .62, t)); on = window(t, .18, .64, .06)
    return dict(moves=[body((.5, .9), **{**bounce(t, .07, .42, .08, .1), 'rot': 9 * wig(t, 1.5) * env(t) + 5 * spring(t, .5, 2.5, 4)})],
                front=lambda L: sparkle(L, P(.12 + .62 * k), P(.52 - .16 * k), S * .15 * on, 60 * t, on) if on > .02 else None)
# H4 the keys: swing from the ring, the diamond flashes
def H4(t):
    e = env(t, .1, .35); s = math.sin(TAU * 2.5 * t) * e
    return dict(moves=[part(Ell(.76, .78, .36, .42, feather=.3), (.6, .42), rot=-10 * math.sin(TAU * 2.5 * t - .5) * e), part(Ell(.2, .82, .36, .6, feather=.25), (.42, .3), rot=7 * s), body((.56, .1), rot=5 * s, dy=-.03 * e)],
                front=lambda L: [sparkle(L, P(x), P(y), S * r * window(t, a, a + .24, .1), 90 * t, window(t, a, a + .24, .1)) for x, y, r, a in ((.86, .52, .2, .14), (.58, .62, .14, .34), (.74, .84, .16, .5))])
# L1 the sunglasses: peek up and down, one lens glints
def L1(t):
    e = env(t); on = window(t, .3, .62, .1)
    return dict(moves=[body((.5, .6), rot=9 * wig(t, 2) * e, dy=-.09 * hop(t, .08, .42) - .035 * hop(t, .46, .66), sx=1 + .06 * spring(t, .42, 2.5, 4), sy=1 - .1 * spring(t, .42, 2.5, 4))],
                front=lambda L: sparkle(L, P(.32), P(.42), S * .15 * on, 80 * t, on))
# L2 the dice: swing on their string and jostle
def L2(t):
    e = env(t, .08, .35); s = math.sin(TAU * 3 * t) * e
    return dict(moves=[part(Ell(.2, .66, .36, .4, feather=.5), (.2, .6), rot=5 * s), part(Ell(.8, .74, .36, .4, feather=.5), (.8, .7), rot=-5 * s), body((.47, .04), rot=15 * math.sin(TAU * 2 * t) * e, sy=1 + .05 * abs(math.sin(TAU * 2 * t)) * e)])
# L3 the oil can: squeezes and drips
def L3(t):
    e = env(t); q = window(t, .12, .3, .06) + .7 * window(t, .42, .56, .05)
    drop = lambda L, a: L.poly([(P(.945) + 9 * math.sin(v) * (1 if v < math.pi else 1), P(.34) + 1500 * (t - a) ** 2 * .7 - 13 * math.cos(v) - (9 if abs(v - math.pi) > 2.6 else 0)) for v in np.linspace(0, TAU, 18)], (20, 16, 18), out(t, a + .3, a + .42), DARK, 3) if t > a else None
    return dict(moves=[part(Ell(.3, .14, .16, .12), (.3, .24), dy=.045 * q), part(Ell(.75, .2, .28, .18), (.5, .3), rot=-8 * q), body((.33, .95), sx=1 + .08 * q, sy=1 - .11 * q, rot=5 * q + 4 * spring(t, .56, 3, 4), dy=-.05 * hop(t, .56, .78))], front=lambda L: (drop(L, .16), drop(L, .44)))
# L4 the air freshener: swings on its string, leaves ruffle
def L4(t):
    e = env(t, .08, .4); return dict(moves=[wave(Ell(.5, .45, .5, .25, feather=.4), .014 * e, .3, TAU * 3 * t, vertical=True), part(Ell(.5, .78, .2, .24), (.5, .4), rot=-7 * math.sin(TAU * 2 * t - .8) * e), body((.5, .04), rot=16 * math.sin(TAU * 2 * t) * e)])
# L5 the sponge: squeezed flat, springs back, bubbles pop off
L5_B = flying(random.Random(5), 8, 230, (-70, 70), 90)
def L5(t):
    q = window(t, .06, .26, .07); s = spring(t, .26, 3, 4)
    return dict(moves=[bulge((.5, .6), .5, -.12 * q), body((.5, .92), sx=1 + .15 * q - .09 * s, sy=1 - .24 * q + .13 * s, rot=3 * s)], front=lambda L: bubbles(L, L5_B, P(.5), P(.3), t - .24, -300, 15, out(t, .62, .92)) if t > .24 else None)
# W the washer: kicks as it fires, bubbles burst from the nozzle; its word stands firm and swells
W_B = flying(random.Random(6), 10, 330, (0, 110), 14)
def W(t):
    k = window(t, .14, .56, .05); jolt = math.sin(TAU * 11 * t) * k
    return dict(moves=[part(Ell(.52, .32, .5, .42, feather=.25), (.35, .66), rot=-7 * k + 2 * jolt + 7 * spring(t, .56, 2.5, 4), dx=-.02 * k), part(Ell(.5, .82, .56, .2, feather=.2), (.5, .82), sx=1 + .07 * window(t, .2, .6, .1), sy=1 + .13 * window(t, .2, .6, .1)), body(**bounce(t, .06, .3, .045, .07))],
                front=lambda L: ([sparkle(L, P(.86), P(.07), S * .16 * k, 120 * t, k)], bubbles(L, W_B, P(.86), P(.1), t - .16, 260, 14, out(t, .5, .8))) if t > .16 else None)
# S the ticket: flips like a card in the wind, its star flashes, the words punch
def S_(t):
    e = env(t); on = window(t, .2, .66, .1)
    return dict(moves=[wave(Ell(.5, .35, .56, .4, feather=.3), .03 * e, .7, TAU * 2 * t, vertical=True), part(Ell(.5, .8, .42, .24, feather=.2), (.5, .82), sx=1 + .12 * window(t, .24, .5, .08), sy=1 + .12 * window(t, .24, .5, .08)), body(**bounce(t, .07, .44, .08, .1, lean=-7, wobble=6))],
                back=lambda L: L.glow(P(.5), P(.45), S * .62, (90, 240, 250), .55 * on), front=lambda L: [sparkle(L, P(.48), P(.3), S * .24 * on, 70 * t, on), sparkle(L, P(.88), P(.14), S * .13 * window(t, .36, .7, .1), 0, 1)])
if __name__ == '__main__':
    build(G, dict(H1=H1, H2=H2, H3=H3, H4=H4, L1=L1, L2=L2, L3=L3, L4=L4, L5=L5, W=W, S=S_))
