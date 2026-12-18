"""Realistic fire, drawn fresh in code (no AI, no copied footage), for any game of the studio.

Two kinds of sprite strip (one row of frames, RGBA WebP, read by the shell like the other fire strips):

  flame   a looping column of fire: a turbulent noise field rises through a flame-shaped envelope, its heat mapped
          through a black-body ramp (deep red -> orange -> yellow -> white core), with a soft glow; licks tear off the
          top. The noise is periodic and scrolls up by whole periods, so the last frame runs into the first.
  burst   a one-shot fireball: a white-hot flash, a ball of turbulent fire that swells out and up, cools through
          orange and red, and breaks into dark smoke as it fades.

Usage:
  python3 tools/fx/realfire.py flame OUT.webp [--frames 48] [--size 256x512] [--seed 2] [--preview sheet.jpg]
  python3 tools/fx/realfire.py burst OUT.webp [--frames 36] [--size 384x384] [--seed 5] [--preview sheet.jpg]
"""
import argparse

import cv2
import numpy as np
from PIL import Image


def periodic_field(h, w, beta, rng):
    """A random field that tiles in both directions, with a 1/f^beta spectrum (bigger beta: smoother)."""
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1
    spec = (rng.standard_normal((h, w)) + 1j * rng.standard_normal((h, w))) / f ** beta
    spec[0, 0] = 0
    field = np.real(np.fft.ifft2(spec)).astype(np.float32)
    field -= field.mean()
    field /= field.std() + 1e-6
    return field


def sample(field, x, y):
    """Bilinear lookup in a tiling field at float pixel coordinates (wraps)."""
    h, w = field.shape
    return cv2.remap(field, (x % w).astype(np.float32), (y % h).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


# black-body-like ramp: heat 0..1 -> colour
RAMP = np.array([
    [0.00, 0, 0, 0],
    [0.18, 90, 8, 2],
    [0.34, 190, 30, 4],
    [0.50, 245, 90, 10],
    [0.66, 255, 160, 30],
    [0.82, 255, 220, 110],
    [1.00, 255, 252, 230],
], np.float32)


def ramp(heat):
    out = np.empty(heat.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(heat, RAMP[:, 0], RAMP[:, c + 1])
    return out


def flame(frames, W, H, seed):
    rng = np.random.default_rng(seed)
    # two periodic fields: the fire's own turbulence and a slower warp that bends it
    P = 512
    fine = periodic_field(P, P, 1.55, rng)
    warp_x = periodic_field(P, P, 1.6, rng)
    warp_y = periodic_field(P, P, 1.6, rng)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = (xx / W) * 2 - 1                 # -1 .. 1 across
    v = 1 - yy / H                       # 0 at the base, 1 at the top
    # the envelope: wide and hot at the base, narrowing and cooling upward, a little ragged
    width = 0.62 * (1 - v) ** 0.55 + 0.06
    env = np.exp(-(u / width) ** 2) * np.clip(1 - v * 1.05, 0, 1) ** 0.9
    base_glow = np.exp(-((v - 0.02) / 0.10) ** 2) * np.exp(-(u / 0.85) ** 2)
    scale = P / max(W, H) * 1.15
    out = []
    for f in range(frames):
        t = f / frames
        rise = t * P * 2                  # two whole periods per loop: seamless
        wx = sample(warp_x, xx * scale * 0.5, yy * scale * 0.5 + rise * 0.5) * 18
        wy = sample(warp_y, xx * scale * 0.5 + 97, yy * scale * 0.5 + rise * 0.5) * 18
        n1 = sample(fine, xx * scale + wx, yy * scale + rise + wy)
        n2 = sample(fine, xx * scale * 2.1 + 53 + wx, yy * scale * 2.1 + rise * 2 + wy)
        turb = 0.65 * n1 + 0.35 * n2
        heat = env * (0.95 + 0.6 * turb) - v * 0.32
        heat = np.clip(heat * 1.05, 0, 1) ** 1.35
        heat = np.maximum(heat, base_glow * 0.55)
        rgb = ramp(heat)
        alpha = np.clip((heat - 0.04) / 0.32, 0, 1) ** 0.9
        # a soft glow around the flame, drawn at quarter size
        g = cv2.resize(heat, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        g = cv2.GaussianBlur(g, (0, 0), 3)
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
        glow_a = np.clip(g * 0.9, 0, 0.55)
        glow_rgb = np.array([255, 110, 20], np.float32)
        a = alpha + glow_a * (1 - alpha)
        rgb = (rgb * alpha[..., None] + glow_rgb * (glow_a * (1 - alpha))[..., None]) / np.maximum(a, 1e-4)[..., None]
        out.append(np.dstack([np.clip(rgb, 0, 255), np.clip(a * 255, 0, 255)]).astype(np.uint8))
    return out


def burst(frames, W, H, seed):
    rng = np.random.default_rng(seed)
    P = 512
    fine = periodic_field(P, P, 1.6, rng)
    lumps = periodic_field(P, P, 2.0, rng)
    smoke_n = periodic_field(P, P, 1.8, rng)
    billow = periodic_field(P, P, 1.9, rng)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, H * 0.62
    out = []
    for f in range(frames):
        t = f / (frames - 1)
        grow = 1 - (1 - min(1, t / 0.55)) ** 3            # swells fast, then slows
        R = (0.12 + 0.34 * grow) * W
        lift = t * H * 0.18                                  # the ball rises as it burns
        dx, dy = xx - cx, yy - (cy - lift)
        r = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)
        # a lumpy edge: radius varies with angle (cauliflower fireball), turbulence inside
        edge = R * (1 + 0.28 * sample(lumps, (ang / (2 * np.pi)) * P, np.full_like(r, t * 60)))
        turb = 0.5 * sample(fine, xx * 0.9 + t * 40, yy * 0.9 + t * 120) + 0.5 * sample(billow, xx * 0.6, yy * 0.6 + t * 90)
        core = np.clip(1 - r / np.maximum(edge, 1), 0, 1)
        cool = t ** 1.2                                      # the fire cools as it goes
        heat = core ** 0.7 * (0.95 + 0.5 * turb) * (1 - 0.9 * cool) ** 1.2
        flash = np.exp(-(r / (W * 0.22)) ** 2) * max(0, 1 - t / 0.18) * 1.2
        heat = np.clip(heat + flash, 0, 1)
        rgb = ramp(heat)
        alpha_fire = np.clip((heat - 0.05) / 0.3, 0, 1)
        # smoke: a dark rim that thickens as the fire cools, then thins away
        sm = np.clip(1 - r / np.maximum(edge * 1.15, 1), 0, 1) ** 0.8 * (0.6 + 0.4 * sample(smoke_n, xx * 1.1, yy * 1.1 + t * 80))
        smoke_a = np.clip(sm * (0.25 + cool) * 1.5, 0, 0.9) * (1 - max(0, t - 0.75) / 0.25)
        smoke_rgb = np.array([46, 34, 30], np.float32)
        a = alpha_fire + smoke_a * (1 - alpha_fire)
        rgb = (rgb * alpha_fire[..., None] + smoke_rgb * (smoke_a * (1 - alpha_fire))[..., None]) / np.maximum(a, 1e-4)[..., None]
        a *= 1 - max(0, t - 0.82) / 0.18                      # fades out at the end
        out.append(np.dstack([np.clip(rgb, 0, 255), np.clip(a * 255, 0, 255)]).astype(np.uint8))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('kind', choices=['flame', 'burst'])
    ap.add_argument('out')
    ap.add_argument('--frames', type=int)
    ap.add_argument('--size')
    ap.add_argument('--seed', type=int, default=2)
    ap.add_argument('--preview')
    a = ap.parse_args()
    if a.kind == 'flame':
        n = a.frames or 48
        W, H = map(int, (a.size or '256x512').split('x'))
        fr = flame(n, W, H, a.seed)
    else:
        n = a.frames or 36
        W, H = map(int, (a.size or '384x384').split('x'))
        fr = burst(n, W, H, a.seed)
    strip = np.concatenate(fr, axis=1)
    Image.fromarray(strip, 'RGBA').save(a.out, 'WEBP', quality=88, method=4)
    if a.preview:
        pick = fr[:: max(1, len(fr) // 8)][:8]
        sheet = np.concatenate(pick, axis=1).astype(np.float32)
        bg = np.full(sheet.shape[:2] + (3,), (24, 18, 30), np.float32)
        al = sheet[..., 3:4] / 255
        Image.fromarray((sheet[..., :3] * al + bg * (1 - al)).astype(np.uint8)).save(a.preview, quality=85)
    print(f"{a.kind}: {n} frames of {W}x{H} -> {a.out}  (strip {W * n}x{H})")


if __name__ == '__main__':
    main()
