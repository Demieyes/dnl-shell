"""Live lightning for painted art (studio rule: every logo always moves). Cuts the painted lightning out of an image
(blue-white bolts on a transparent background) as a layer of its own (game.bolts in game.js): the shell dims the
painted bolts with it and sweeps a band of light round them, so the lightning lights up at one end and travels.

    python3 tools/make-bolts.py <game-id>            # every image listed in the game's game.js bolts
    python3 tools/make-bolts.py in.png out.webp      # one image
"""
import json, re, subprocess, sys
import cv2
import numpy as np

FRAMES = 6
LEVELS = [1.0, 0.45, 1.35, 0.7, 1.6, 0.55]   # an uneven strobe: bright, dim, flare, ...


def bolt_mask(rgba):
    rgb = rgba[..., :3].astype(np.float32) / 255
    a = rgba[..., 3].astype(np.float32) / 255
    hsv = cv2.cvtColor((rgb * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    blue = ((h > 165) & (h < 240) & (s > 0.35) & (v > 0.45)).astype(np.uint8)
    near = cv2.dilate(blue, np.ones((9, 9), np.uint8))
    core = ((v > 0.9) & (s < 0.3) & (near > 0)).astype(np.uint8)
    m = ((blue | core) & (a > 0.2)).astype(np.float32)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return cv2.GaussianBlur(m, (0, 0), 0.8)


def smooth_noise(h, w, scale, rng):
    small = rng.standard_normal((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)


def frames(rgba, scale=0.6, seed=7):
    rng = np.random.default_rng(seed)
    if scale != 1:
        rgba = cv2.resize(rgba, (int(rgba.shape[1] * scale), int(rgba.shape[0] * scale)), interpolation=cv2.INTER_AREA)
    h, w = rgba.shape[:2]
    m = bolt_mask(rgba)
    col = rgba[..., :3].astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    out = []
    for k in range(FRAMES):
        amp = 2.2 * scale / 0.6
        dx = smooth_noise(h, w, 18, rng) * amp
        dy = smooth_noise(h, w, 18, rng) * amp
        mk = cv2.remap(m, xx + dx, yy + dy, cv2.INTER_LINEAR)
        ck = cv2.remap(col, xx + dx, yy + dy, cv2.INTER_LINEAR)
        patch = np.clip(0.55 + 0.6 * smooth_noise(h, w, 40, rng), 0.15, 1.4)   # some stretches lit, some dark
        lvl = LEVELS[k % len(LEVELS)]
        alpha = np.clip(mk * patch * min(lvl, 1.0) * 1.1, 0, 1)
        hot = np.clip(ck * (0.85 + 0.35 * lvl) + 40 * max(0, lvl - 1), 0, 255)   # a flare runs whiter
        glow = cv2.GaussianBlur(alpha, (0, 0), 5) * (0.55 * lvl)
        a = np.clip(alpha + glow, 0, 1)
        gcol = np.array([120, 210, 255], np.float32)
        rgb = (hot * alpha[..., None] + gcol * glow[..., None]) / np.maximum(a[..., None], 1e-4)
        out.append(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8))
    return np.concatenate(out, axis=1), (w, h)


def cutout(rgba, scale=0.6):
    """The painted lightning alone, at the art's own framing: the shell dims it in place and sweeps a lit band
    around it (Bolts.svelte), so the lightning lights up at one end and the light travels round."""
    if scale != 1:
        rgba = cv2.resize(rgba, (int(rgba.shape[1] * scale), int(rgba.shape[0] * scale)), interpolation=cv2.INTER_AREA)
    m = bolt_mask(rgba)
    return np.dstack([rgba[..., :3], np.clip(m * 255, 0, 255)]).astype(np.uint8), (rgba.shape[1], rgba.shape[0])


def make(src, dst, scale=0.6):
    rgba = cv2.cvtColor(cv2.imread(src, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
    img, size = cutout(rgba, scale)
    cv2.imwrite(dst, cv2.cvtColor(img, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_WEBP_QUALITY, 85])
    return size


if __name__ == '__main__':
    if len(sys.argv) == 3:
        print(make(sys.argv[1], sys.argv[2]))
    else:
        gid = sys.argv[1]
        root = f'games/{gid}/assets/'
        for src in sys.argv[2:] or []:
            pass
        js = open(f'games/{gid}/game.js').read()
        block = re.search(r"bolts:\s*\{[^}]*files:\s*\{([^}]*)\}", js, re.S)
        for key, path in re.findall(r"'([^']+)':\s*'([^']+)'", block.group(1)):
            base = path.replace('-bolts.webp', '.png')
            print(key, make(root + base, root + path))
