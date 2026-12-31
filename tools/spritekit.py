"""spritekit: symbol animation made in code from the symbol's own picture, at no cost (the "sprite sheet" route).

Engine's Discord on Captain Squawk, 29 Dec 2026 (bush): "The symbols on the reels also feel a bit static... If you're
having trouble rigging your character, you could try using sprite sheets instead." Dylan the same day: "Lets do the non
fancy version for now."

The studio's other way (tools/make-live-symbols.py) films each symbol with an image-to-video model, about 7 Layer credits
a symbol. This one costs nothing and stays as sharp as the picture, because every frame IS the picture: its parts are
moved by soft-edged warps (a claw turns about its joint, a flame sways from its root, a body squashes and hops) and
small drawn effects are added round it (flames, steam, sparks, stars). It is simpler than a filmed clip: nothing new is
drawn inside the symbol.

A game writes its moves in games/<id>/source/tools/sprite_moves.py: one function per symbol that takes the time t
(0 at the start of the clip, 1 at the end) and returns what moves at that moment. Every move must be back at rest by
t = 1, because the still picture takes over again when the clip ends. That file ends with build(game, moves) and is run
from the repo root:

    python3 games/<id>/source/tools/sprite_moves.py [SYMBOL ...]

It writes assets/symbols/live/<ID>.webp (24 frames of 256 px, 6 to a row: the sheet the shell already plays, see
game/liveSymbols.ts) and prints the game.js entries. Positions in a moves file are in picture units: 0,0 is the top
left of the symbol's picture and 1,1 its bottom right.
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# canvas, the symbol's size on it, a frame's size on the sheet, frames, frames a row. (256 px a frame: a sheet is then 6 MB of
# picture memory on a phone, 100 MB for a game of 16 symbols, the level of the studio's filmed sheets; 320 was 157 MB.)
C, S, OUT, N, COLS = 768, 560, 256, 24, 6
# (a sheet of small moves, a symbol's idle, needs less room round it: SPRITE_CANVAS=640 SPRITE_OUT=208 keeps the symbol as sharp in a third less memory)
C, OUT = int(os.environ.get('SPRITE_CANVAS', C)), int(os.environ.get('SPRITE_OUT', OUT))
O = (C - S) // 2
TAU = 2 * math.pi
Y0, X0 = np.mgrid[0:C, 0:C].astype(np.float32)


def P(u):
    """Picture units to canvas pixels."""
    return O + u * S


def smooth(a, b, x):
    """0 at a, 1 at b, eased; works on numbers and arrays, and with a above b."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---- timing ----------------------------------------------------------------------------------------------------------
def env(t, rise=0.12, fall=0.3):
    """0 at the start, 1 through the middle, 0 again at the end: every move is multiplied by one of these."""
    return float(smooth(0, rise, t) * (1 - smooth(1 - fall, 1, t)))


def wig(t, cycles, phase=0.0):
    return math.sin(TAU * (cycles * t + phase))


def hop(t, t0, t1):
    """A jump's height between t0 and t1 (0 at both ends, 1 at the top)."""
    if not t0 < t < t1:
        return 0.0
    u = (t - t0) / (t1 - t0)
    return 4 * u * (1 - u)


def spring(t, t0, cycles=3.0, decay=5.0):
    """A wobble that starts at t0 and dies away."""
    if t <= t0:
        return 0.0
    u = (t - t0) / (1 - t0)
    return math.exp(-decay * u) * math.sin(TAU * cycles * u) * (1 - float(smooth(0.85, 1, u)))


def window(t, t0, t1, edge=0.05):
    return float(smooth(t0, t0 + edge, t) * (1 - smooth(t1 - edge, t1, t)))


def jump(t, t0=0.1, t1=0.5, height=0.08, squash=0.08):
    """A cartoon hop for body(): a crouch before t0, a stretch in the air, a squash on landing at t1."""
    crouch = window(t, 0, t0, t0 * 0.5)
    air = hop(t, t0, t1)
    land = window(t, t1 - 0.02, t1 + 0.14, 0.06)
    return dict(dy=-height * air, sy=1 - squash * crouch + squash * 0.8 * air - squash * land, sx=1 + squash * 0.8 * crouch - squash * 0.5 * air + squash * 0.8 * land)


def bounce(t, t0=0.07, t1=0.42, height=0.09, squash=0.11, lean=0.0, wobble=0.0):
    """A fuller cartoon hop than jump(), for body(): a deep crouch, a stretch in the air, a hard squash on landing and a
    springy settle after it. lean tips it while it is in the air and wobble rocks it as it settles (degrees). The crouch
    comes first and the settle rings on, which is what a plain hop lacked: it read as a picture being nudged (Dylan,
    29 Dec 2026: "symbols feel stiff"). Keep height + 0.7 * squash under 0.17, the room a frame has above the symbol."""
    crouch = window(t, 0, t0, t0 * 0.5)
    air = hop(t, t0, t1)
    land = window(t, t1 - 0.02, t1 + 0.12, 0.05)
    ring = spring(t, t1 + 0.05, 2.5, 4.5)
    return dict(dy=-height * air, rot=lean * air + wobble * ring,
                sy=1 - squash * crouch + squash * 0.7 * air - squash * 0.9 * land + squash * 0.45 * ring,
                sx=1 + squash * 0.7 * crouch - squash * 0.45 * air + squash * 0.8 * land - squash * 0.35 * ring)


def arc(part_, age, g=0.0):
    """Where a flying() bit is, age into its flight (in clip lengths): its x and y offset in canvas pixels."""
    ox, oy, vx, vy, size, spin = part_
    return ox + vx * age, oy + vy * age + 0.5 * g * age * age


# ---- where a move applies --------------------------------------------------------------------------------------------
class Ell:
    """A soft-edged oval: 1 inside, fading to 0 across its edge (feather: the fade's width as a share of the radius)."""

    def __init__(self, cx, cy, rx, ry, rot=0.0, feather=0.4):
        self.cx, self.cy, self.rx, self.ry, self.f = P(cx), P(cy), rx * S, ry * S, feather
        self.c, self.s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def w(self, X, Y):
        x, y = X - self.cx, Y - self.cy
        u, v = (x * self.c + y * self.s) / self.rx, (-x * self.s + y * self.c) / self.ry
        return smooth(1 + self.f / 2, 1 - self.f / 2, np.sqrt(u * u + v * v))


class All:
    def w(self, X, Y):
        return 1.0


class Grad:
    """0 at the first point rising to 1 at the second: a sway that is still at the root and widest at the tip."""

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = P(x0), P(y0)
        dx, dy = (x1 - x0) * S, (y1 - y0) * S
        self.dx, self.dy, self.l2 = dx, dy, dx * dx + dy * dy

    def w(self, X, Y):
        return smooth(0, 1, ((X - self.x0) * self.dx + (Y - self.y0) * self.dy) / self.l2)


class Inv:
    """Everywhere a mask is not (the flames round a ball, not the ball)."""

    def __init__(self, mask):
        self.mask = mask

    def w(self, X, Y):
        return 1.0 - self.mask.w(X, Y)


class Times:
    def __init__(self, *masks):
        self.masks = masks

    def w(self, X, Y):
        out = 1.0
        for m in self.masks:
            out = out * m.w(X, Y)
        return out


# ---- moves (each returns the place in the still picture that a place in the frame shows) ------------------------------
def part(mask, pivot, rot=0.0, sx=1.0, sy=1.0, dx=0.0, dy=0.0):
    """Turn (degrees, clockwise), stretch and shift the part of the picture under mask, about pivot."""
    px, py, a = P(pivot[0]), P(pivot[1]), math.radians(rot)
    c, s = math.cos(a), math.sin(a)

    def inv(X, Y):
        x, y = X - px - dx * S, Y - py - dy * S
        Xi, Yi = px + (x * c + y * s) / sx, py + (-x * s + y * c) / sy
        w = mask.w(Xi, Yi)
        return X + w * (Xi - X), Y + w * (Yi - Y)

    return inv


def body(pivot=(0.5, 0.95), rot=0.0, sx=1.0, sy=1.0, dx=0.0, dy=0.0):
    """The whole symbol: a hop (dy), a squash (sx, sy) about its foot, a lean (rot)."""
    return part(All(), pivot, rot, sx, sy, dx, dy)


def wave(mask, amp, length, phase, vertical=False):
    """A ripple through the part under mask: amp and length in picture units; move phase to make it travel."""

    def inv(X, Y):
        w = mask.w(X, Y)
        if vertical:
            return X, Y - amp * S * np.sin(TAU * X / (length * S) + phase) * w
        return X - amp * S * np.sin(TAU * Y / (length * S) + phase) * w, Y

    return inv


def bulge(centre, radius, k):
    """Swell (k above 0) or pinch the picture round a point."""
    cx, cy, r = P(centre[0]), P(centre[1]), radius * S

    def inv(X, Y):
        x, y = X - cx, Y - cy
        f = 1 + k * np.clip(1 - (x * x + y * y) / (r * r), 0, 1) ** 2
        return cx + x / f, cy + y / f

    return inv


def warp(img, moves):
    X, Y = X0, Y0
    for move in reversed(moves):
        X, Y = move(X, Y)
    return cv2.remap(img, np.asarray(X, np.float32), np.asarray(Y, np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


# ---- drawn effects ---------------------------------------------------------------------------------------------------
DARK = (46, 12, 14)  # the dark outline of a flat cartoon symbol; a game passes its own


class Layer:
    """A clear sheet the size of the canvas to draw effects on (positions in canvas pixels: use P())."""

    def __init__(self):
        self.a = np.zeros((C, C, 4), np.float32)

    def fill(self, mask, rgb, alpha=1.0):
        m = (mask * alpha)[..., None]
        self.a = self.a * (1 - m) + np.array([rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, 1], np.float32) * m

    def poly(self, pts, rgb, alpha=1.0, outline=None, ow=6):
        pts = np.round(np.array(pts)).astype(np.int32)
        m = np.zeros((C, C), np.uint8)
        if outline is not None:
            cv2.fillPoly(m, [pts], 255)
            cv2.polylines(m, [pts], True, 255, int(ow * 2), cv2.LINE_AA)
            self.fill(m / 255, outline, alpha)
            m[:] = 0
        cv2.fillPoly(m, [pts], 255, cv2.LINE_AA)
        self.fill(m / 255, rgb, alpha)

    def circle(self, x, y, r, rgb, alpha=1.0, outline=None, ow=6):
        m = np.zeros((C, C), np.uint8)
        if outline is not None:
            cv2.circle(m, (int(round(x)), int(round(y))), int(round(r + ow)), 255, -1, cv2.LINE_AA)
            self.fill(m / 255, outline, alpha)
            m[:] = 0
        cv2.circle(m, (int(round(x)), int(round(y))), max(1, int(round(r))), 255, -1, cv2.LINE_AA)
        self.fill(m / 255, rgb, alpha)

    def line(self, pts, width, rgb, alpha=1.0, outline=None, ow=5):
        pts = np.round(np.array(pts)).astype(np.int32)
        m = np.zeros((C, C), np.uint8)
        if outline is not None:
            cv2.polylines(m, [pts], False, 255, int(width + ow * 2), cv2.LINE_AA)
            self.fill(m / 255, outline, alpha)
            m[:] = 0
        cv2.polylines(m, [pts], False, 255, int(width), cv2.LINE_AA)
        self.fill(m / 255, rgb, alpha)

    def glow(self, x, y, r, rgb, alpha=1.0):
        """A soft round light."""
        d2 = ((X0 - x) ** 2 + (Y0 - y) ** 2) / (r * r)
        self.fill((np.exp(-2.2 * d2) * smooth(1.0, 0.55, np.sqrt(d2))).astype(np.float32), rgb, alpha)  # gone by r: never a square of light at the frame's edge


FIRE = ((226, 62, 20), (255, 150, 28), (255, 228, 96))


def flame(L, x, y, h, w, lean=0.0, cols=FIRE, outline=DARK, ow=6, alpha=1.0):
    """A cartoon flame standing on (x, y): h tall, w wide, its tip leaning lean x h to the side."""
    for scale, col, line in ((1.0, cols[0], outline), (0.66, cols[1], None), (0.36, cols[2], None)):
        r, hh = w / 2 * scale, h * scale
        cy = y - r - (1 - scale) * w * 0.12
        pts = [(x + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(205, -25, 16)]
        tip = (x + lean * hh, cy - hh + r)
        pts += [(x + r * 0.62 + lean * hh * 0.45, cy - hh * 0.42), tip, (x - r * 0.5 + lean * hh * 0.6, cy - hh * 0.5)]
        L.poly(pts, col, alpha, line, ow)


def star(L, x, y, r, rot=0.0, rgb=(255, 255, 255), outline=None, ow=4, alpha=1.0, points=4, inner=0.3):
    pts = []
    for i in range(points * 2):
        a = math.radians(rot) + math.pi * i / points
        rr = r if i % 2 == 0 else r * inner
        pts.append((x + rr * math.sin(a), y - rr * math.cos(a)))
    L.poly(pts, rgb, alpha, outline, ow)


def puff(L, x, y, r, rgb=(255, 255, 255), alpha=1.0, outline=None, ow=5):
    """A small cartoon cloud: steam, smoke, cold breath."""
    for ox, oy, k in ((-0.55, 0.15, 0.7), (0.55, 0.2, 0.66), (0.0, -0.2, 1.0)):
        if outline is not None:
            L.circle(x + ox * r, y + oy * r, r * k + ow, outline, alpha)
    for ox, oy, k in ((-0.55, 0.15, 0.7), (0.55, 0.2, 0.66), (0.0, -0.2, 1.0)):
        L.circle(x + ox * r, y + oy * r, r * k, rgb, alpha)


def bolt(L, x0, y0, x1, y1, rng, width=7, rgb=(255, 255, 255), outline=(255, 214, 40), jag=0.18, alpha=1.0):
    """A small jagged spark of lightning between two points."""
    n = 5
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    pts = [(x0, y0)]
    for i in range(1, n):
        k = i / n
        off = (rng.random() - 0.5) * 2 * jag * length
        pts.append((x0 + dx * k - dy / length * off, y0 + dy * k + dx / length * off))
    pts.append((x1, y1))
    L.line(pts, width, rgb, alpha, outline, 4)


def sparkle(L, x, y, r, rot=0.0, alpha=1.0, rgb=(255, 244, 200)):
    """A soft twinkle for painted art: a glow with a white four-point star in it."""
    if r > 1 and alpha > 0.02:
        L.glow(x, y, r * 1.5, rgb, 0.55 * alpha)
        star(L, x, y, r, rot, (255, 255, 255), None, 0, alpha, 4, 0.22)


def smoke(L, x, y, r, rgb=(236, 236, 240), alpha=1.0):
    """A soft puff for painted art: steam, smoke, cold mist, dust."""
    if r > 1 and alpha > 0.02:
        for ox, oy, k in ((-0.5, 0.15, 0.75), (0.5, 0.2, 0.7), (0.0, -0.2, 1.0)):
            L.glow(x + ox * r, y + oy * r, r * k, rgb, alpha * 0.6)


def ember(L, x, y, r, alpha=1.0):
    if alpha > 0.02:
        L.glow(x, y, r * 2.2, (255, 130, 30), 0.7 * alpha)
        L.glow(x, y, r, (255, 236, 170), alpha)


def flying(rng, n, speed, angles=(0, 360), spread=0.0):
    """n bits thrown out at once: each a (start x offset, start y offset, x speed, y speed, size 0.6 to 1, spin) tuple."""
    out = []
    for _ in range(n):
        a = math.radians(rng.uniform(*angles))
        v = speed * rng.uniform(0.55, 1.0)
        out.append((rng.uniform(-spread, spread), rng.uniform(-spread, spread), v * math.sin(a), -v * math.cos(a), rng.uniform(0.6, 1.0), rng.uniform(0, 360)))
    return out


def cutout(img, mask):
    """A piece of a symbol's own picture (its flame, its star), to stamp again as an effect: always in the game's own style."""
    return img * np.asarray(mask.w(X0, Y0), np.float32)[..., None]


def stamp(L, cut, anchor, x, y, scale=1.0, rot=0.0, alpha=1.0, flip=False, tall=1.0):
    """Draw a cutout on a layer with its anchor point (picture units) at canvas (x, y): scaled, turned, flipped, stretched tall."""
    ax, ay, a = P(anchor[0]), P(anchor[1]), math.radians(rot)
    c, s_ = math.cos(a), math.sin(a)
    fx = -scale if flip else scale
    m = np.array([[c * fx, -s_ * scale * tall, 0], [s_ * fx, c * scale * tall, 0]], np.float32)
    m[:, 2] = (x - (m[0, 0] * ax + m[0, 1] * ay), y - (m[1, 0] * ax + m[1, 1] * ay))
    top = cv2.warpAffine(cut, m, (C, C), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0) * alpha
    L.a = over(L.a, top)


def over(bottom, top):
    return top + bottom * (1 - top[..., 3:4])


def shine(img, pos, width=0.09, strength=0.75, rgb=(255, 255, 255), mask=None):
    """A band of light sweeping across the symbol's own shape (or only the part under mask): pos runs 0 (before the top
    left) to 1 (past the bottom right)."""
    d = (X0 + Y0) / 2 - (O - 0.15 * S + pos * S * 1.3)
    band = np.exp(-(d / (width * S)) ** 2) * strength
    if mask is not None:
        band = band * mask.w(X0, Y0)
    out = img.copy()
    for i in range(3):
        out[..., i] = np.minimum(img[..., 3], img[..., i] + band * img[..., 3] * rgb[i] / 255)
    return out


def tint(img, mask, rgb, amount):
    """Colour the part of the symbol under mask (a heat-red flush, a white flash)."""
    k = (mask * amount)[..., None] if isinstance(mask, np.ndarray) else amount
    out = img.copy()
    out[..., :3] = img[..., :3] * (1 - k) + np.array(rgb, np.float32) / 255 * img[..., 3:4] * k
    return out


# ---- building a game's sheets ----------------------------------------------------------------------------------------
EDGE = smooth(0, 26, np.minimum(np.minimum(X0, C - 1 - X0), np.minimum(Y0, C - 1 - Y0)))[..., None]  # nothing touches the frame's edge


def still(game, symbol):
    im = Image.open(os.path.join(ROOT, 'games', game, 'assets', 'symbols', symbol + '.png')).convert('RGBA').resize((S, S), Image.LANCZOS)
    canvas = Image.new('RGBA', (C, C), (0, 0, 0, 0))
    canvas.paste(im, (O, O))
    a = np.asarray(canvas, np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    return a


def frames_of(game, symbol, move):
    img = still(game, symbol)
    out = []
    for i in range(N):
        t = i / N
        step = move(t) or {}
        sym = warp(img, step['moves']) if step.get('moves') else img
        if step.get('post'):
            sym = step['post'](sym)
        back, front = Layer(), Layer()
        if step.get('back'):
            step['back'](back)
        if step.get('front'):
            step['front'](front)
        frame = np.clip(over(over(back.a, sym), front.a), 0, 1) * EDGE
        small = cv2.resize(frame, (OUT, OUT), interpolation=cv2.INTER_AREA)
        alpha = np.maximum(small[..., 3:4], 1e-6)
        rgba = np.concatenate([np.clip(small[..., :3] / alpha, 0, 1), small[..., 3:4]], axis=2)
        out.append(Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), 'RGBA'))
    return out


def build(game, moves, ms=None):
    """Writes each symbol's sheet and a strip of eight frames to look at (/tmp/sprites/<game>-<ID>.png)."""
    want = sys.argv[1:] or list(moves)
    live = os.path.join(ROOT, 'games', game, 'assets', 'symbols', 'live')
    os.makedirs(live, exist_ok=True)
    os.makedirs('/tmp/sprites', exist_ok=True)
    for symbol in want:
        frames = frames_of(game, symbol, moves[symbol])
        rows = (N + COLS - 1) // COLS
        sheet = Image.new('RGBA', (COLS * OUT, rows * OUT), (0, 0, 0, 0))
        for i, f in enumerate(frames):
            sheet.paste(f, ((i % COLS) * OUT, (i // COLS) * OUT))
        path = os.path.join(live, symbol + '.webp')
        sheet.save(path, 'WEBP', quality=92, method=6)
        strip = Image.new('RGBA', (8 * 200, 200), (58, 58, 70, 255))
        for k in range(8):
            f = frames[k * 3].resize((200, 200), Image.LANCZOS)
            strip.paste(f, (k * 200, 0), f)
        strip.convert('RGB').save(f'/tmp/sprites/{game}-{symbol}.png')
        frames[0].save(f'/tmp/sprites/{game}-{symbol}.gif', save_all=True, append_images=frames[1:], duration=58, loop=0, disposal=2)
        print(f'{symbol}: {os.path.getsize(path) // 1024} KB')
    clip = ', '.join(f"{s}: {{ frames: {N}, ms: {(ms or {}).get(s, 1400)}, frame: {OUT}, scale: {C} / {S} }}" for s in moves)
    print(f'\ngame.js -> liveSymbols clips: {clip}')
