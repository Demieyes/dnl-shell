"""Each pepper's own win move, drawn by code (free): 36 frames of 256 px in one sheet, as tools/make-live-symbols.py lays them out
(the symbol at 560 of 768). Every move starts and ends on the still picture. Run from the repo root."""
import math, os, sys
import cairocffi as cairo, cv2, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); import make_peppers as mp
Q, F, N = 768, 256, 36; OUT = 'games/hot-mess/assets/symbols/live/'; D = mp.DARK; hx = mp.hexc
bump = lambda t, a, b: math.sin(math.pi * min(1, max(0, (t - a) / (b - a)))); ez = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, t))); ramp = lambda t, a, b: ez((t - a) / (b - a))
def pre(im, s=560): q = np.zeros((Q, Q, 4), np.float32); a = np.array(im.resize((s, s), Image.LANCZOS)).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; o = (Q - s) // 2; q[o:o + s, o:o + s] = a; return q
over = lambda a, b: a * (1 - b[..., 3:] / 255) + b  # b on top of a
def pose(q, rot=0, sx=1, sy=1, dx=0, dy=0, at=(384, 660)):
    c, s = math.cos(rot), math.sin(rot); x, y = at; M = np.float32([[c * sx, -s * sy, x + dx - c * sx * x + s * sy * y], [s * sx, c * sy, y + dy - s * sx * x - c * sy * y]]); return cv2.warpAffine(q, M, (Q, Q), flags=cv2.INTER_LINEAR), lambda px, py: (M[0, 0] * px + M[0, 1] * py + M[0, 2], M[1, 0] * px + M[1, 1] * py + M[1, 2])
def paint(fn):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Q, Q); c = cairo.Context(s); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); fn(c); s.flush(); a = np.frombuffer(s.get_data(), np.uint8).reshape(Q, Q, 4).astype(np.float32); return a[..., [2, 1, 0, 3]]
def ol(c, path, x, y, s, col, turn=0, lw=13, a=1):
    """a flat shape with the thick dark outline"""
    c.push_group(); c.save(); c.translate(x, y); c.rotate(turn); c.scale(s, s); path(c); c.restore(); p = c.copy_path(); c.set_source_rgb(*D); c.set_line_width(lw); c.stroke(); c.append_path(p); c.set_source_rgb(*hx(col)); c.fill(); c.pop_group_to_source(); c.paint_with_alpha(a)
def P(pts): return lambda c: (c.move_to(*pts[0]), [c.line_to(*p) for p in pts[1:]], c.close_path())
def fl(c): c.move_to(0, 10); c.curve_to(-8, 10, -9.5, 3, -6.5, -1.5); c.curve_to(-5.5, 1, -4.5, 1.8, -3.2, 1.8); c.curve_to(-4.5, -4, -1, -9, 3.2, -11.5); c.curve_to(2.4, -7, 4, -5, 6, -2.4); c.curve_to(8.8, 1.4, 8.4, 10, 0, 10); c.close_path()
def fire(c, x, y, s, turn=0):
    if s > 1: ol(c, fl, x, y, s, 'f5321a', turn, 13); [(c.save(), c.translate(x, y), c.rotate(turn), c.translate(0, s * 10 * (1 - k)), c.scale(s * k, s * k), fl(c), c.restore(), c.set_source_rgb(*hx(h)), c.fill()) for k, h in ((.74, 'ff9a12'), (.44, 'ffe23a'))]
def flake(c, x, y, s, turn=0, a=1, back=True):
    if s < 2: return
    c.push_group()
    for w, col in ((.27 * s + 15, D), (.27 * s, (1, 1, 1))) if back else ((.27 * s, (1, 1, 1)),):
        c.set_line_width(w); c.set_source_rgb(*col)
        for i in range(6):
            t = turn + i * math.pi / 3 + .26; u = lambda r, o=0: (x + s * r * math.cos(t + o), y + s * r * math.sin(t + o)); c.move_to(x, y); c.line_to(*u(1.02)); c.stroke()
            for o in (-.42, .42): c.move_to(*u(.56)); c.line_to(*u(.93, o)); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a)
def boo(c, x, y, s, mouth=1, turn=0, a=1, line=True):
    def path(c): c.move_to(-7, 9); c.line_to(-7, -2); c.curve_to(-7, -12.5, 7, -12.5, 7, -2); c.line_to(7, 9); c.curve_to(5.4, 6, 3.6, 6, 2.4, 9); c.curve_to(1, 6, -1, 6, -2.4, 9); c.curve_to(-3.6, 6, -5.4, 6, -7, 9); c.close_path()
    c.push_group(); ol(c, path, x, y, s, 'ffffff', turn, 13 if line else .01); c.save(); c.translate(x, y); c.rotate(turn); c.scale(s, s); c.set_source_rgb(*(D if line else hx('a81df0')))
    for ex, ey, rx, ry in ((-2.7, -2.6, 1.35, 2.1), (2.7, -2.6, 1.35, 2.1), (0, 2.8, 1.7, 1.9 * mouth)): c.save(); c.translate(ex, ey); c.scale(rx, ry); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill()
    c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a)
def setup(n):
    im, where, k = mp.picture(mp.PEPPERS[n], False); g = 560 / 512; o = (Q - 560) / 2; return pre(im), (lambda x, y: tuple(o + v * g for v in where(x, y))), k * g
def save(n, fr):
    o = Image.new('RGBA', (6 * F, 6 * F)); e = np.clip(np.minimum(np.arange(F), F - 1 - np.arange(F)) / 14, 0, 1); m = np.minimum.outer(e, e)
    for i, q in enumerate(fr): a = np.maximum(q[..., 3:], 1); r = np.dstack([q[..., :3] * 255 / a, q[..., 3:]]).clip(0, 255).astype(np.uint8); r = np.array(Image.fromarray(r).resize((F, F), Image.LANCZOS)); r[..., 3] = r[..., 3] * m; o.paste(Image.fromarray(r), (i % 6 * F, i // 6 * F))
    o.save(f'{OUT}{n}.webp', quality=88, method=5); print(n, os.path.getsize(f'{OUT}{n}.webp') // 1024, 'KB')
T = [i / (N - 1) for i in range(N)]

def chilli():  # winds up, springs and goes off like a torch: flames out of the top and all round
    q, at, k = setup('L1'); m = at(60, 57); fr = []
    for t in T:
        sq = .26 * bump(t, 0, .2) - .2 * bump(t, .18, .42) + .2 * bump(t, .74, .9); up = -70 * bump(t, .18, .78); f, w = pose(q, .1 * math.sin(t * 60) * bump(t, .2, .75) - .16 * bump(t, 0, .2), 1 + sq * .7, 1 - sq, 0, up); g = bump(t, .18, .82) ** .6; x, y = w(*m); fl_ = lambda i: 1 + .16 * math.sin(t * 70 + i * 2)
        b = paint(lambda c: [fire(c, w(*at(ax, ay))[0], w(*at(ax, ay))[1], s * g * k * fl_(i), r) for i, (ax, ay, s, r) in enumerate([(18, 60, 1.9, -.75), (90, 44, 1.9, .7), (84, 76, 1.8, 1.1), (34, 36, 2.2, -.45), (58, 16, 3.5, .05)])]); f = over(b, f); s = k * 1.3 * (1 + .5 * g * fl_(9))
        fr.append(over(f, paint(lambda c: (c.save(), mp.flame(c, 0, 0, 0.0001), c.restore(), c.save(), c.set_source_rgb(*hx('ffd91a')), mp.flame(c, x, y, s, .25), c.restore()))))
    save('L1', fr)
def cherry():  # shivers with cold, then a snow burst: big flake spinning, small ones flying
    q, at, k = setup('L2'); m = at(53, 61); fr = []
    for t in T:
        sh = bump(t, .02, .36); sq = .2 * bump(t, .28, .42) - .2 * bump(t, .4, .6) + .14 * bump(t, .8, .95); f, w = pose(q, .05 * sh * math.sin(t * 150), 1 + sq * .8, 1 - sq, 11 * sh * math.sin(t * 190), -36 * bump(t, .4, .8)); x, y = w(*m); g = bump(t, .36, .92) ** .7; ice = f.copy(); ice[..., :3] = np.minimum(ice[..., 3:], ice[..., :3] + 70 * ez(sh * .5 + g * .6) * f[..., 3:] / 255 * (f[..., 2:3] > 90)); f = ice; u = (t - .4) / .42
        def go(c):
            if 0 < u < 1: [flake(c, x + math.cos(i * .785 + .3) * (90 + 270 * ez(u) ** .8), y - 20 + math.sin(i * .785 + .3) * (90 + 260 * ez(u) ** .8) + 60 * u * u, (30 + 9 * (i % 3)) * min(1, (1 - u) * 2.4), u * 4 + i) for i in range(8)]
            flake(c, x, y, 17 * k * (1 + .75 * g), t * math.pi * 2 * ez((t - .3) / .6) if t < .95 else 0, 1, g > .05)
        fr.append(over(f, paint(go)))
    save('L2', fr)
def bell():  # swells, gets struck: bolts crack out of both sides and it flashes
    q, at, k = setup('L3'); m = at(51, 62); fr = []; B = mp.BOLT
    for i_, t in enumerate(T):
        z = bump(t, .3, .86); on = z > .25; sq = .22 * bump(t, 0, .26) - .16 * bump(t, .24, .46) + .14 * bump(t, .8, .95); sw = .12 * z; j = 9 * (on and (-1) ** i_); f, w = pose(q, .035 * (on and (-1) ** i_), 1 + sq * .7 + sw, 1 - sq + sw * .6, j, -50 * bump(t, .24, .82)); x, y = w(*m)
        if on and i_ % 4 < 2: f = f.copy(); f[..., :3] = f[..., :3] * .45 + np.array([255, 246, 150]) * .55 * f[..., 3:] / 255
        def go(c):
            if on: [ol(c, P(B), x + dx * (.8 + .35 * z), y + dy * (.8 + .35 * z), s * k * z * (1.12 if (i_ + n) % 3 else .82), 'ffe11f', r, 13) for n, (dx, dy, s, r) in enumerate([(-255, -70, 1.7, .9), (262, -90, 1.8, -.85), (-235, 150, 1.4, 2.1), (240, 140, 1.5, -2.1), (10, -330, 1.7, .1)])]
        f = over(paint(go), f); fr.append(over(f, paint(lambda c: ol(c, P(B), x, y, 1.6 * k * (1 + .55 * z), 'ffd91a', 0, 13 * min(1, z * 4) + .01))))
    save('L3', fr)
def reaper():  # the ghost slips out of the pepper, grows, shouts boo and is sucked back in
    q, at, k = setup('L4'); m = at(53, 52); fr = []
    for t in T:
        g = ramp(t, .16, .42) * (1 - ramp(t, .72, .92)); sq = .2 * bump(t, .02, .2) + .18 * bump(t, .84, 1); f, w = pose(q, .09 * math.sin(t * 26) * g, 1 + sq * .7, 1 - sq, 0, 0); x, y = w(*m); sway = math.sin(t * 15) * 46 * g; shout = bump(t, .42, .72); wob = 1 + .1 * math.sin(t * 60) * shout
        f = over(f, paint(lambda c: boo(c, x + sway, y - 170 * g, k * (1.55 + 2.3 * g + .7 * shout) * wob, 1 + .9 * shout, .12 * math.sin(t * 15) * g, 1, g > .02))); fr.append(f)
    save('L4', fr)
def lantern():  # jumps, spins round on itself and throws a ring of stars
    q, at, k = setup('L5'); m = at(50, 62); fr = []; S = mp.STAR
    for t in T:
        sq = .28 * bump(t, 0, .2) - .14 * bump(t, .18, .36) + .26 * bump(t, .72, .9); sp = ramp(t, .18, .74); face = math.cos(sp * math.pi * 4); wide = max(.16, abs(face)); f, w = pose(q, 0, (1 + sq * .7) * wide, 1 - sq, 0, -120 * bump(t, .18, .74)); x, y = w(*m); u = (t - .3) / .5; g = bump(t, .74, 1)
        def ring(c):
            if 0 < u < 1: [ol(c, P(S), x + math.cos(i * 2 * math.pi / 9 + u * 1.6) * (110 + 215 * ez(u) ** .7), y - 10 + math.sin(i * 2 * math.pi / 9 + u * 1.6) * (110 + 200 * ez(u) ** .7), (4.4 - i % 3 * .7) * min(1, (1 - u) * 2.6, u * 6), ('ffe11f', 'ffffff', 'ffb01e')[i % 3], u * 5 + i, 12) for i in range(9)]
        f = over(paint(ring), f)
        if face > .1 or sp in (0, 1): f = over(f, paint(lambda c: (c.save(), c.translate(x, y), c.scale(max(.05, face) * (1 + .35 * g), 1 + .35 * g), c.scale(1.45 * k, 1.45 * k), P(S)(c), c.set_source_rgb(*hx('ffd91a')), c.fill_preserve(), c.set_line_width(1.4), c.stroke(), c.restore())))
        fr.append(f)
    save('L5', fr)
if __name__ == '__main__': chilli(); cherry(); bell(); reaper(); lantern()
