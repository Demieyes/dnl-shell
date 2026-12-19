"""Vampire Husband intro films (cards/intro-1.mp4, intro-2.mp4): the Bat Attack and Max Husband card art (Dec 2026: the mechanic cards in source/art-mechanics), slowly
breathing in and out (zoom and drift on a cosine, so the last frame runs into the first), with golden glints that
twinkle on a loop. 768x480, 24 fps, 4 s. Usage: python3 make_intro_films.py <art-dir> <cards-dir>"""
import sys, os, subprocess, tempfile, math
import numpy as np, cv2
from PIL import Image
art, out = sys.argv[1], sys.argv[2]
W, H, N = 768, 480, 96
def film(src, dst, cy, seed):
    im = np.array(Image.open(src).convert('RGB')).astype(np.float32)
    h, w = im.shape[:2]
    rng = np.random.default_rng(seed)
    glints = [(rng.uniform(0.08, 0.92), rng.uniform(0.1, 0.9), rng.uniform(0, 1), rng.uniform(6, 14)) for _ in range(14)]
    tmp = tempfile.mkdtemp()
    for f in range(N):
        t = f / N; c = 0.5 - 0.5 * math.cos(2 * math.pi * t)
        z = 1.0 + 0.07 * c
        cw, ch = w / z, (w / z) * H / W
        x0 = (w - cw) / 2 + 18 * math.sin(2 * math.pi * t); y0 = cy * h - ch / 2 - 10 * c
        y0 = max(0, min(h - ch, y0))
        M = np.array([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]], np.float32)
        fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
        glow = np.zeros((H, W), np.float32)
        for gx, gy, ph, r in glints:
            a = max(0.0, math.sin(2 * math.pi * (t * 2 + ph))) ** 6
            if a < 0.02: continue
            px, py = int(gx * W), int(gy * H)
            cv2.circle(glow, (px, py), int(r * 0.5), a, -1)
            cv2.line(glow, (px - int(r * 2), py), (px + int(r * 2), py), a * 0.8, 2)
            cv2.line(glow, (px, py - int(r * 2)), (px, py + int(r * 2)), a * 0.8, 2)
        glow = cv2.GaussianBlur(glow, (0, 0), 2.2)
        fr = fr + glow[..., None] * np.array([255, 235, 170], np.float32)
        Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).save(f'{tmp}/{f:03d}.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{tmp}/%03d.png', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], check=True)
film(os.path.join(art, 'feature-4.png'), os.path.join(out, 'intro-1.mp4'), 0.5, 4)
film(os.path.join(art, 'feature-6.png'), os.path.join(out, 'intro-2.mp4'), 0.5, 6)
print('ok')
