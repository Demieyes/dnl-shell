"""Ribbit Ronin: every symbol's own animation, made in code from its picture (tools/spritekit.py; free).
Run from the repo root:  python3 games/ribbit-ronin/source/tools/sprite_moves.py [SYMBOL ...]
Positions in picture units. Flat art, clean moves: the paper animals fold, hop and blink, the weapons behave like what they are. No fire, no
smoke, no sparks (Dylan, 1 Jan 2027)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
from spritekit import *  # noqa: F401,F403
G = 'ribbit-ronin'; INK = (18, 14, 20); CREAM = (255, 246, 222)
def strokes(L, x, y, r0, r1, a0, a1, n, k, w=9):
    """short clean ink-and-cream strokes that fly out and are gone: the only effect here"""
    if k <= 0 or k >= 1: return
    for a in np.linspace(a0, a1, n):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); p, q = r0 + (r1 - r0) * min(1, k * 1.5), r0 + (r1 - r0) * max(0, k * 1.5 - .5)
        for ww, col in ((w + 9, INK), (w, CREAM)): L.line([(x + c * q, y + s * q), (x + c * p, y + s * p)], ww * (1 - k * .5), col, 1)
EYES = {'L1': [(140, 214), (257, 207)], 'L2': [(195, 153)], 'L3': [(207, 161)], 'L4': [(188, 217)], 'L5': [(190, 271), (298, 266)]}   # in the 512 px picture
def shut(symbol):
    """the same picture with its eyes closed: the eye's light takes the skin's own flat colour and its lower edge becomes the lash line"""
    p = cv2.cvtColor(cv2.imread(f'games/{G}/assets/symbols/{symbol}.png', -1), cv2.COLOR_BGRA2RGBA)
    for x, y in EYES[symbol]:
        box = np.zeros(p.shape[:2], np.uint8); cv2.ellipse(box, (x, y), (58, 27), -8, 0, 360, 255, -1); light = ((p[..., :3].min(2) > 150) & (box > 0)).astype(np.uint8); hull = cv2.convexHull(cv2.findNonZero(light)); m = np.zeros_like(light); cv2.fillPoly(m, [hull], 1); m = cv2.dilate(m, np.ones((5, 5), np.uint8))
        ring = cv2.dilate(m, np.ones((31, 31), np.uint8)) - cv2.dilate(m, np.ones((15, 15), np.uint8)); px = p[..., :3][(ring > 0) & (p[..., :3].max(2) > 110)]; q = (px // 12).astype(int); keys, n = np.unique(q, axis=0, return_counts=True); skin = px[(q == keys[n.argmax()]).all(1)].mean(0)
        p[..., :3][m > 0] = skin; h = hull[:, 0]; x0, x1 = h[:, 0].min(), h[:, 0].max(); cols = np.arange(x0 - 2, x1 + 3, 2); low = [np.where(m[:, min(c, 511)])[0].max() - 4 if m[:, min(c, 511)].any() else None for c in cols]; line = np.int32([(c, v) for c, v in zip(cols, low) if v is not None]); cv2.polylines(p, [line], False, (*INK, 255), 9, cv2.LINE_AA)
    return p
BLINK = (.34, .66)
import spritekit as K
_frames = K.frames_of
def frames_of(game, symbol, move):
    """spritekit's own, with the closed-eye picture in the frames of a blink"""
    open_, N = _frames, K.N
    if symbol not in EYES: return open_(game, symbol, move)
    a = open_(game, symbol, move); path = f'/tmp/sprites/{symbol}-shut.png'; os.makedirs('/tmp/sprites', exist_ok=True); cv2.imwrite(path, cv2.cvtColor(shut(symbol), cv2.COLOR_RGBA2BGRA))
    keep = K.Image.open; K.Image.open = lambda p, *r: keep(path if str(p).endswith(f'symbols/{symbol}.png') else p, *r)
    try: b_ = open_(game, symbol, move)
    finally: K.Image.open = keep
    return [b_[i] if any(t <= i / N < t + .085 for t in BLINK) else a[i] for i in range(N)]
from PIL import Image
# H1 the helmet: a slow proud nod, the horns flare, the cords swing
def H1(t):
    e = env(t); n = math.sin(TAU * 1.5 * t) * e
    return dict(moves=[part(Grad(.5, .9, .5, .05), (.5, .9), sx=1 + .1 * hop(t, .1, .6)),
                       body((.5, .92), **{**bounce(t, .06, .44, .06, .1), 'rot': 7 * n})], front=lambda L: strokes(L, P(.5), P(.4), S * .5, S * .66, -150, -30, 5, (t - .3) / .28))
# (every bend below runs smoothly from a still root to a moving tip, over the whole picture: a local turn tore the ink lines at its edge)
# H2 the katana: jerks up as if half drawn, swings back, a glint runs the blade
def H2(t):
    e = env(t); d = window(t, .1, .56, .1); k = float(smooth(.2, .5, t))
    return dict(moves=[part(Grad(.5, .95, .6, .1), (.3, .95), rot=7 * math.sin(TAU * 2 * t) * e), body((.3, .88), rot=-10 * d + 8 * spring(t, .56, 2.5, 4), dy=.0 * d, sx=1 - .03 * d, sy=1 - .03 * d)],
                front=lambda L: [star(L, P(.47 + .2 * k), P(.5 - .24 * k), S * .13 * window(t, .2, .54, .08), 60 * t, (255, 255, 255), INK, 5) if .2 < t < .54 else None, strokes(L, P(.5), P(.5), S * .46, S * .68, -75, -15, 3, (t - .14) / .25)])
# H3 the fan: two broad sweeps, bending at its head
def H3(t):
    e = env(t); s = math.sin(TAU * 2 * t) * e
    return dict(moves=[part(Grad(.4, .8, .5, .05), (.3, .8), rot=9 * s), body((.28, .92), rot=13 * s, dy=-.04 * hop(t, .06, .4))], front=lambda L: [strokes(L, P(.98), P(.3), S * .06, S * .24, -35, 35, 3, (t - a) / .2, 8) for a in (.16, .62)])
# H4 the gourd: rocks on its round foot and sloshes
def H4(t):
    e = env(t); s = math.sin(TAU * 2 * t) * e; q = window(t, .5, .72, .08)
    return dict(moves=[part(Grad(.4, .95, .6, .05), (.38, .95), rot=8 * math.sin(TAU * 2 * t - .8) * e), body((.35, .97), rot=-12 * s, dy=-.07 * hop(t, .46, .74), sy=1 + .05 * q)])
# W the frog medal: turns once like a coin, lands, smug
def W(t):
    tw = math.cos(TAU * smooth(.1, .56, t)); c = max(.2, abs(tw)) if .1 < t < .56 else 1
    return dict(moves=[body((.5, .55), sx=c, dy=-.08 * hop(t, .08, .58)), body((.5, .96), sx=1 + .09 * spring(t, .58, 2.5, 5), sy=1 - .1 * spring(t, .58, 2.5, 5), rot=6 * spring(t, .6, 2, 4))], front=lambda L: strokes(L, P(.5), P(.5), S * .5, S * .66, -170, 170, 9, (t - .58) / .26))
# S the gate: jumps and stamps down, twice as broad for a moment
def S_(t):
    e = env(t); k = window(t, .44, .72, .09)
    return dict(moves=[part(Grad(.5, .3, .5, .95), (.5, .3), sx=1 + .05 * k), body((.5, .98), **{**bounce(t, .06, .42, .065, .15), 'rot': 4 * wig(t, 2) * e})], front=lambda L: strokes(L, P(.5), P(.52), S * .5, S * .64, -160, -20, 7, (t - .42) / .28))
# the paper animals: each leans and hops as its creature moves, and blinks
def L1(t):   # fox: crouches and pounces
    e = env(t); return dict(moves=[part(Grad(.5, .95, .45, .05), (.5, .9), rot=-9 * wig(t, 2) * e, sy=1 + .02 * hop(t, .1, .45)), body((.5, .97), **{**bounce(t, .07, .42, .06, .16), 'rot': -9 * hop(t, .08, .42) + 6 * spring(t, .44, 2.5, 4)})])
def L2(t):   # crane: lifts its wings in two beats and bows
    e = env(t); f = abs(math.sin(TAU * 1.5 * t)) * e; return dict(moves=[part(Grad(.4, .7, 1, .3), (.42, .8), rot=-15 * f), part(Grad(.5, .7, .15, .2), (.45, .75), rot=10 * f), body((.5, .96), dy=-.1 * hop(t, .08, .46) - .06 * hop(t, .5, .74), rot=4 * wig(t, 2) * e)])
def L3(t):   # carp: leaps, arches and slaps down
    e = env(t); w = math.sin(TAU * 2.5 * t) * e; return dict(moves=[part(Grad(.6, .5, .05, .85), (.6, .5), rot=11 * w), body((.55, .6), rot=-18 * hop(t, .08, .5) + 5 * w, dy=-.1 * hop(t, .08, .5)), body((.5, .97), sy=1 - .11 * spring(t, .5, 2.5, 5), sx=1 + .09 * spring(t, .5, 2.5, 5))])
def L4(t):   # rabbit: two hops, its ears stream after it
    e = env(t); return dict(moves=[part(Grad(.3, .7, .9, .1), (.35, .7), rot=10 * math.sin(TAU * 2.5 * t - .9) * e), body((.5, .97), **{**bounce(t, .06, .34, .12, .15), 'rot': 7 * wig(t, 2) * e}), body((.5, .97), dy=-.08 * hop(t, .42, .66), sy=1 + .05 * hop(t, .42, .66))])
def L5(t):   # turtle: ducks flat and springs up
    k = window(t, .08, .4, .1); return dict(moves=[part(Grad(.5, .97, .5, .1), (.5, .97), sx=1 + .07 * k), body((.5, .97), sx=1 + .1 * k, sy=1 - .2 * k), body((.5, .97), **{**bounce(t, .4, .74, .13, .1), 'rot': 7 * wig(t, 2) * env(t)})])
MOVES = {'H1': H1, 'H2': H2, 'H3': H3, 'H4': H4, 'L1': L1, 'L2': L2, 'L3': L3, 'L4': L4, 'L5': L5, 'S': S_, 'W': W}
K.frames_of = frames_of
if __name__ == '__main__': K.build(G, {k: v for k, v in MOVES.items() if not sys.argv[1:] or k in sys.argv[1:]}, ms={k: 1700 for k in MOVES})
