"""Bad Ink: the artist's rest frames made to live (studio rule 17: he must not stand frozen while the reels turn).
make_clips.mjs films his rest pose with its coffee shakes; this then moves his parts in every frame, in place, before the
clip is encoded: he breathes, his head tips and twitches, the tattoo machine buzzes and comes up, the coffee slops, and
his weight goes from boot to boot. Soft-edged warps of the drawn pose (the same kind as tools/spritekit.py); every move is
nought at the first frame, so the loop still starts in the pose his other clips start from.
    python3 games/bad-ink/source/tools/life.py <frames dir>      (positions are in the 900x1600 canvas; frames may be larger)"""
import glob, sys
import cv2
import numpy as np

W, H = 900, 1600

def oval(cx, cy, rx, ry, rot=0.0, feather=.5):
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    def w(X, Y):
        x, y = X - cx, Y - cy
        t = np.clip((np.sqrt(((x * c + y * s) / rx) ** 2 + ((-x * s + y * c) / ry) ** 2) - (1 - feather / 2)) / feather, 0, 1)
        return 1 - t * t * (3 - 2 * t)
    return w

def above(y0, y1):
    def w(X, Y):
        t = np.clip((Y - y0) / (y1 - y0), 0, 1)
        return 1 - t * t * (3 - 2 * t)
    return w

def turn(mask, pivot, rot=0.0, sx=1.0, sy=1.0, dx=0.0, dy=0.0):
    px, py = pivot; a = np.radians(rot); c, s = np.cos(a), np.sin(a)
    def inv(X, Y):
        x, y = X - px - dx, Y - py - dy
        Xi, Yi = px + (x * c + y * s) / sx, py + (-x * s + y * c) / sy
        w = mask(Xi, Yi) if mask else 1.0
        return X + w * (Xi - X), Y + w * (Yi - Y)
    return inv

def window(t, a, b, edge):
    up = np.clip((t - a) / edge, 0, 1); down = np.clip((b - t) / edge, 0, 1)
    return float(up * up * (3 - 2 * up) * down * down * (3 - 2 * down))

files = sorted(glob.glob(sys.argv[1] + '/*.png')); N = len(files)
first = cv2.imread(files[0], cv2.IMREAD_UNCHANGED); k = first.shape[1] / W
YY, XX = np.mgrid[0:first.shape[0], 0:first.shape[1]].astype(np.float32)
XX /= k; YY /= k  # the moves are written for the 900x1600 canvas
for i, f in enumerate(files):
    t = i / N; ph = 2 * np.pi * t
    breath = (1 - np.cos(2 * ph)) / 2          # two breaths a loop
    sway = np.sin(ph)
    once = (1 - np.cos(ph)) / 2
    buzz = window(t, 0.12, 0.46, 0.06) + window(t, 0.62, 0.9, 0.06)   # the machine runs in two bursts
    twitch = window(t, 0.56, 0.66, 0.03)
    moves = [
        turn(oval(330, 790, 160, 160), (330, 900), sx=1 + .045 * breath, sy=1 + .02 * breath),                        # chest
        turn(oval(160, 915, 135, 115), (118, 800), rot=-8 * once + 1.6 * np.sin(6 * ph) * once),                      # the coffee comes up and slops
        turn(oval(590, 610, 115, 200, 20), (540, 775), rot=-7 * buzz + 2.4 * np.sin(18 * ph) * buzz),                 # the machine comes up, buzzing
        turn(oval(390, 480, 175, 170), (360, 645), rot=4.5 * sway + 6 * twitch * np.sin(40 * ph), dy=-5 * breath),    # head
        turn(above(820, 1010), (340, 920), dy=-16 * breath),                                                          # shoulders rise
        turn(None, (340, 1312), rot=1.8 * sway),                                                                      # weight from boot to boot
    ]
    X, Y = XX, YY
    for m in reversed(moves): X, Y = m(X, Y)
    p = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(np.float32); p[..., :3] *= p[..., 3:] / 255
    p = cv2.remap(p, np.asarray(X * k, np.float32), np.asarray(Y * k, np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    al = np.clip(p[..., 3:], 0, 255)
    cv2.imwrite(f, np.dstack([np.clip(p[..., :3] / np.maximum(al / 255, 1e-3), 0, 255), al]).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
print('life:', N, 'frames')
