"""Makes an intro film from a still painting, moved in code: a slow push in and back out (so it loops without a seam)
and snow falling across it. Dylan, 15 Dec 2026: the Max Brawl intro film (MiniMax) melted Frosty's mouth and threw
coins; a painted card moved in code cannot distort.

Usage (from games/snowball-brawl):
  python3 source/tools/make_still_film.py <still.png|jpg> assets/cards/intro-2.mp4
Writes 768 x 480, 24 fps, 6 s, H.264, the same as the other intro film."""
import math, subprocess, sys

import cv2
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS, SECONDS = 768, 480, 24, 6
N = FPS * SECONDS
rng = np.random.default_rng(1215)

still = cv2.imread(SRC)
still = cv2.resize(still, (int(W * 1.12), int(H * 1.12)), interpolation=cv2.INTER_AREA)

# snowflakes: each falls a whole number of screen heights over the loop and sways a whole number of times,
# so the last frame leads straight back into the first
FLAKES = 70
fx = rng.uniform(0, W, FLAKES)
fy = rng.uniform(0, H, FLAKES)
laps = rng.integers(1, 3, FLAKES)
sway = rng.uniform(4, 14, FLAKES)
sways = rng.integers(1, 3, FLAKES)
phase = rng.uniform(0, 2 * math.pi, FLAKES)
size = rng.uniform(1.2, 3.4, FLAKES)

proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                         '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                         '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(N):
    t = i / N
    # push in to 1.06 and back, centred
    z = 1.0 + 0.06 * (0.5 - 0.5 * math.cos(2 * math.pi * t))
    sw, sh = W * 1.12 / z, H * 1.12 / z
    cx, cy = still.shape[1] / 2, still.shape[0] * 0.5
    m = np.float32([[W / sw, 0, -(cx - sw / 2) * W / sw], [0, H / sh, -(cy - sh / 2) * H / sh]])
    frame = cv2.warpAffine(still, m, (W, H), flags=cv2.INTER_LINEAR)
    snow = np.zeros((H, W), np.uint8)
    for k in range(FLAKES):
        y = (fy[k] + laps[k] * (H + 20) * t) % (H + 20) - 10
        x = (fx[k] + sway[k] * math.sin(2 * math.pi * sways[k] * t + phase[k])) % W
        cv2.circle(snow, (int(x * 4), int(y * 4)), int(size[k] * 4), 255, -1, cv2.LINE_AA, shift=2)
    soft = cv2.GaussianBlur(snow, (0, 0), 0.8)
    a = (soft.astype(np.float32) / 255.0 * 0.9)[:, :, None]
    frame = (frame * (1 - a) + 255 * a).astype(np.uint8)
    proc.stdin.write(frame.tobytes())
proc.stdin.close()
proc.wait()
print(OUT, N, 'frames')
