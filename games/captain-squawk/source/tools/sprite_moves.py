"""Captain Squawk: every symbol's own animation, made in code from its picture (tools/spritekit.py; free).
Run from the repo root:  python3 games/captain-squawk/source/tools/sprite_moves.py [SYMBOL ...]
Positions are in picture units (0,0 top left, 1,1 bottom right). Flat cartoon with a dark outline, so the drawn bits carry the
same outline. Every symbol moves as a whole with its own parts moving on top (studio rule 17). Squawk's own symbol is made by
make_parrot_symbol.py."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
from spritekit import *  # noqa: F401,F403

G = 'captain-squawk'
INK, GOLD, SPARK = (40, 16, 14), (255, 206, 52), (255, 244, 190)

def bits_of(L, bits, x, y, age, rgb, r=12, g=1000, alpha=1.0):
    for b in bits:
        ox, oy = arc(b, age, g); L.circle(x + ox, y + oy, r * b[4], rgb, alpha, INK, 5)
def coins(seed, n=6, v=420, a=(-70, 70)): return flying(random.Random(seed), n, v, a, 20)

# H1 the treasure map: the roll unwinds and springs back, the paper ripples, the X stamps itself in red
def H1(t):
    e = env(t); beat = max(window(t, 0.12, 0.3, 0.05), 0.7 * window(t, 0.4, 0.56, 0.05))
    return dict(moves=[
        bulge((0.73, 0.45), 0.2, 0.42 * beat),
        part(Ell(0.24, 0.48, 0.24, 0.5, feather=0.35), (0.42, 0.5), rot=-7 * wig(t, 2) * e, dx=-0.03 * abs(wig(t, 1)) * e),
        wave(Ell(0.72, 0.5, 0.36, 0.5, feather=0.4), 0.022 * e, 0.6, TAU * 2 * t, vertical=True),
        body(**bounce(t, 0.07, 0.42, 0.075, 0.1, lean=4, wobble=5))],
        back=lambda L: L.glow(P(0.7), P(0.45), S * 0.5, (255, 70, 50), 0.5 * beat))

# H2 the spyglass: the tubes shoot out and slide home, the lens swells as it finds you, a glint runs over the glass
def H2(t):
    e = env(t); out = window(t, 0.12, 0.62, 0.12)
    return dict(moves=[
        part(Ell(0.83, 0.24, 0.2, 0.2, feather=0.7), (0.6, 0.4), dx=0.05 * out, dy=-0.04 * out, sx=1 + 0.06 * out, sy=1 + 0.06 * out),
        bulge((0.3, 0.58), 0.34, 0.24 * abs(wig(t, 1.5)) * e),
        body((0.45, 0.6), rot=-9 * wig(t, 1) * e + 4 * spring(t, 0.6, 3, 4), dx=-0.025 * out, dy=-0.05 * hop(t, 0.1, 0.5), sx=1 + 0.05 * e, sy=1 + 0.05 * e)],
        post=lambda img: shine(img, (t - 0.2) / 0.5, 0.08, 0.7) if 0.2 < t < 0.7 else img,
        front=lambda L: sparkle(L, P(0.24), P(0.46), S * 0.13 * window(t, 0.3, 0.75, 0.15), 20 + 90 * t, 1, (235, 250, 255)))

# H3 the rum barrel: it rocks, bulges and blows its cork; rum spits after it
H3_B = coins(3, 7, 430, (-35, 35))
def H3(t):
    e = env(t); pop = hop(t, 0.2, 0.62); strain = window(t, 0.04, 0.22, 0.08)
    return dict(moves=[
        part(Ell(0.53, 0.06, 0.17, 0.15, feather=0.25), (0.53, 0.15), dy=-0.075 * pop, rot=12 * wig(t, 1.5) * pop),
        bulge((0.5, 0.58), 0.45, 0.2 * strain + 0.1 * abs(wig(t, 2)) * e),
        body((0.5, 0.95), rot=9 * wig(t, 2) * e, sy=1 - 0.1 * strain + 0.06 * pop, sx=1 + 0.07 * strain - 0.03 * pop, dy=-0.05 * pop)],
        back=lambda L: bits_of(L, H3_B, P(0.53), P(0.14), t - 0.2, (226, 120, 30), 11, 1000, 1 - float(smooth(0.6, 0.8, t))) if t > 0.2 else None)

# H4 the cutlass: it winds up, slashes and rings
def H4(t):
    e = env(t); cut = float(smooth(0.2, 0.3, t) * (1 - smooth(0.55, 0.85, t))); wind = window(t, 0.02, 0.24, 0.1)
    return dict(moves=[
        body((0.3, 0.8), rot=-13 * wind + 17 * cut + 5 * math.sin(TAU * 9 * t) * window(t, 0.3, 0.7, 0.12), dx=0.02 * cut, sx=1 + 0.03 * e, sy=1 + 0.03 * e)],
        post=lambda img: shine(img, (t - 0.25) / 0.4, 0.07, 0.8) if 0.25 < t < 0.65 else img,
        front=lambda L: sparkle(L, P(0.82), P(0.14 + 0.16 * cut), S * 0.15 * window(t, 0.3, 0.7, 0.12), 30 + 100 * t, 1, SPARK))

# the five skulls: each chatters its jaw and has its own business on top
def skull(jaw, pivot, extra, lean, rolls=1.5, chats=5, amp=0.055, fx=None):
    def move(t):
        e = env(t); chat = abs(wig(t, chats)) * window(t, 0.08, 0.8, 0.1)
        d = dict(moves=[part(jaw, pivot, dy=amp * chat, sy=1 + 0.08 * chat)] + extra(t, e) + [body(**{**bounce(t, 0.07, 0.42, 0.075, 0.1, lean=lean, wobble=6)})])
        if fx: d['front'] = lambda L: fx(L, t)
        return d
    return move
# L1 red: his bandana's tails whip, both eyes bulge
L1 = skull(Ell(0.38, 0.88, 0.3, 0.12, feather=0.5), (0.38, 0.75), lambda t, e: [
    part(Ell(0.86, 0.52, 0.17, 0.32, feather=0.4), (0.72, 0.42), rot=20 * wig(t, 2.5) * e),
    bulge((0.2, 0.53), 0.12, 0.35 * abs(wig(t, 2)) * e), bulge((0.46, 0.46), 0.14, 0.35 * abs(wig(t, 2, 0.25)) * e)], -5)
# L2 blue: the good eye rolls out at you, the gold tooth flashes
L2 = skull(Ell(0.55, 0.88, 0.36, 0.12, feather=0.5), (0.5, 0.75), lambda t, e: [
    bulge((0.65, 0.46), 0.17, 0.42 * abs(wig(t, 1.5)) * e),
    part(Ell(0.27, 0.48, 0.17, 0.15, feather=0.3), (0.4, 0.36), rot=9 * wig(t, 3) * e, dy=-0.03 * abs(wig(t, 1.5, 0.2)) * e)], 5,
    fx=lambda L, t: sparkle(L, P(0.62), P(0.68), S * 0.13 * window(t, 0.35, 0.8, 0.15), 20 + 90 * t, 1, SPARK))
# L3 green: the seaweed swings from his skull, his jaw flaps
L3 = skull(Ell(0.6, 0.86, 0.26, 0.15, feather=0.35), (0.42, 0.72), lambda t, e: [
    part(Ell(0.08, 0.5, 0.2, 0.46, feather=0.6), (0.2, 0.18), rot=8 * wig(t, 2) * e),
    part(Ell(0.9, 0.42, 0.18, 0.4, feather=0.6), (0.8, 0.15), rot=-8 * wig(t, 2, 0.12) * e),
    bulge((0.36, 0.41), 0.14, 0.38 * abs(wig(t, 2)) * e)], -4, amp=0.06)
# L4 purple: laughing his head off, the crack in his skull gapes
L4 = skull(Ell(0.58, 0.83, 0.32, 0.17, feather=0.35), (0.32, 0.6), lambda t, e: [
    part(Ell(0.62, 0.2, 0.24, 0.24, feather=0.4), (0.62, 0.42), rot=7 * abs(wig(t, 2.5)) * e, dx=0.025 * abs(wig(t, 2.5)) * e),
    part(Ell(0.45, 0.35, 0.45, 0.36, feather=0.3), (0.42, 0.7), rot=-5 * abs(wig(t, 2.5)) * e)], -8, amp=0.065)
# L5 gold: he tips his hat, the earring swings
L5 = skull(Ell(0.42, 0.86, 0.26, 0.12, feather=0.45), (0.42, 0.74), lambda t, e: [
    part(Ell(0.5, 0.2, 0.56, 0.2, rot=10, feather=0.35), (0.85, 0.4), rot=5 * hop(t, 0.12, 0.6), dy=-0.02 * hop(t, 0.12, 0.6)),
    part(Ell(0.76, 0.76, 0.18, 0.2, feather=0.5), (0.72, 0.64), rot=13 * wig(t, 2.5) * e)], 6,
    fx=lambda L, t: sparkle(L, P(0.78), P(0.8), S * 0.1 * window(t, 0.3, 0.7, 0.15), 60 * t, 1, SPARK))

# W the wild: the flag cracks in the wind, the letters jump
def W(t):
    e = env(t); beat = max(window(t, 0.1, 0.3, 0.06), 0.7 * window(t, 0.42, 0.6, 0.06))
    return dict(moves=[
        wave(Ell(0.68, 0.35, 0.36, 0.33, feather=0.45), 0.03 * e, 0.5, -TAU * 2.5 * t, vertical=True),
        part(Ell(0.7, 0.32, 0.34, 0.3, feather=0.4), (0.3, 0.3), rot=5 * wig(t, 1.5) * e, sx=1 + 0.05 * wig(t, 2.5) * e),
        part(Ell(0.5, 0.78, 0.48, 0.17, feather=0.25), (0.5, 0.8), sx=1 + 0.09 * beat, sy=1 + 0.12 * beat, rot=-3 * wig(t, 2) * e),
        body(**{**bounce(t, 0.07, 0.42, 0.07, 0.1, lean=-4, wobble=6)})],
        back=lambda L: L.glow(P(0.5), P(0.5), S * 0.62, (255, 190, 60), 0.6 * e),
        post=lambda img: shine(img, (t - 0.25) / 0.5, 0.07, 0.6) if 0.25 < t < 0.75 else img)

# S the chest of free spins: the lid jumps, the crown bobs up, coins burst out, FS swells
S_B = coins(8, 9, 520, (-65, 65))
def Sym(t):
    e = env(t); toss = hop(t, 0.1, 0.55); beat = max(window(t, 0.1, 0.3, 0.06), 0.7 * window(t, 0.45, 0.62, 0.06))
    return dict(moves=[
        part(Ell(0.5, 0.33, 0.24, 0.13, feather=0.4), (0.5, 0.42), dy=-0.07 * toss, rot=9 * wig(t, 2) * toss),
        part(Ell(0.55, 0.12, 0.5, 0.14, feather=0.35), (0.6, 0.3), dy=-0.03 * toss, rot=3 * wig(t, 2) * e),
        part(Ell(0.47, 0.76, 0.42, 0.24, feather=0.25), (0.47, 0.78), sx=1 + 0.09 * beat, sy=1 + 0.09 * beat),
        body(**bounce(t, 0.07, 0.44, 0.06, 0.09, wobble=5))],
        back=lambda L: L.glow(P(0.5), P(0.45), S * 0.64, GOLD, 0.7 * e),
        front=lambda L: bits_of(L, S_B, P(0.5), P(0.36), t - 0.12, GOLD, 15, 1200, 1 - float(smooth(0.6, 0.8, t))) if t > 0.12 else None)

# C the gold coin: it hops and spins on its edge, twice, and flashes
def C(t):
    k = float(smooth(0.08, 0.72, t)); turn = math.cos(TAU * k); sx = max(0.1, abs(turn))
    b = bounce(t, 0.07, 0.62, 0.1, 0.07, wobble=4); b['sx'] *= sx
    return dict(moves=[body(**b)],
        post=lambda img: shine(img, (t - 0.68) / 0.25, 0.08, 0.8) if 0.68 < t < 0.93 else img,
        front=lambda L: sparkle(L, P(0.24), P(0.2), S * 0.15 * window(t, 0.66, 0.95, 0.12), 100 * t, 1, SPARK))

if __name__ == '__main__':
    build(G, {'H1': H1, 'H2': H2, 'H3': H3, 'H4': H4, 'L1': L1, 'L2': L2, 'L3': L3, 'L4': L4, 'L5': L5, 'W': W, 'S': Sym, 'C': C})
