"""Makes an intro card film from the game's own clean parts, so the character's face can never distort: the base
background, one of Frosty's character clips (Seedance, checked frame by frame) over it, and giant golden snowballs
drawn in code flying across. The end cross-fades into the start, so the card loops without a jump.

Dylan, 15 Dec 2026: the Max Brawl intro film (MiniMax) melted Frosty's mouth; then the still card was not animated.

Usage (from games/snowball-brawl):
  python3 source/tools/make_card_film.py win assets/cards/intro-2.mp4
Writes 768 x 480, 24 fps, H.264, the same as the other intro film."""
import math, subprocess, sys

import cv2
import numpy as np

CLIP, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 768, 480, 24
rng = np.random.default_rng(1215)

# the clip's frames with their alpha (900 x 1600 VP9 with transparency)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', f'assets/character/{CLIP}.webm', '-f', 'rawvideo',
                      '-pix_fmt', 'bgra', '-'], capture_output=True, check=True).stdout
CW, CH = 900, 1600
clip = np.frombuffer(raw, np.uint8).reshape(-1, CH, CW, 4)
N = len(clip)

bg = cv2.imread('assets/backgrounds/base.jpg')
s = max(W / bg.shape[1], H / bg.shape[0]) * 1.1
bg = cv2.resize(bg, (int(bg.shape[1] * s), int(bg.shape[0] * s)), interpolation=cv2.INTER_AREA)
oy = (bg.shape[0] - H) // 2
ox = (bg.shape[1] - W) // 2
bg = bg[oy:oy + H, ox:ox + W]
# a cooler, softer back so he stands out
bg = cv2.GaussianBlur(bg, (0, 0), 1.4)
bg = cv2.addWeighted(bg, 0.78, np.full_like(bg, (70, 40, 20)), 0.22, 0)

# he stands right of centre, tall in the card, feet below its bottom edge
FH = int(H * 1.32)
FW = int(FH * CW / CH)
FX, FY = int(W * 0.56 - FW / 2), int(H * 1.08 - FH)

# giant golden snowballs crossing from the left, each a whole number of times per loop
BALLS = 5
bx = rng.uniform(0, 1, BALLS)
by = rng.uniform(0.12, 0.6, BALLS)
br = rng.uniform(22, 40, BALLS)
laps = rng.integers(1, 3, BALLS)


def ball(img, x, y, r):
    """A golden snowball with a soft glow and a streak behind it."""
    glow = np.zeros((H, W), np.uint8)
    cv2.circle(glow, (int(x), int(y)), int(r * 1.9), 255, -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(glow, (0, 0), r * 0.8)
    a = (glow.astype(np.float32) / 255 * 0.55)[:, :, None]
    img[:] = (img * (1 - a) + np.array((80, 210, 255), np.float32) * a).astype(np.uint8)
    trail = np.zeros((H, W), np.uint8)  # a soft streak of powder behind it, fading out
    for k in range(14):
        t = k / 14
        cv2.circle(trail, (int(x - r * (0.6 + 3.2 * t)), int(y + r * 0.3 * t)), max(1, int(r * (0.75 - 0.6 * t))),
                   int(255 * (1 - t)), -1, cv2.LINE_AA)
    trail = cv2.GaussianBlur(trail, (0, 0), r * 0.25)
    a = (trail.astype(np.float32) / 255 * 0.6)[:, :, None]
    img[:] = (img * (1 - a) + np.array((200, 240, 255), np.float32) * a).astype(np.uint8)
    cv2.circle(img, (int(x), int(y)), int(r), (40, 170, 245), -1, cv2.LINE_AA)
    cv2.circle(img, (int(x - r * 0.15), int(y - r * 0.15)), int(r * 0.78), (90, 215, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (int(x - r * 0.35), int(y - r * 0.35)), int(r * 0.3), (220, 250, 255), -1, cv2.LINE_AA)


frames = []
for i in range(N):
    t = i / N
    img = bg.copy()
    for k in range(BALLS):
        x = ((bx[k] + laps[k] * t) % 1.0) * (W + 260) - 130
        y = by[k] * H + math.sin(2 * math.pi * (laps[k] * t + bx[k])) * 12
        ball(img, x, y, br[k])
    f = cv2.resize(clip[i], (FW, FH), interpolation=cv2.INTER_AREA)
    x0, y0 = max(FX, 0), max(FY, 0)
    x1, y1 = min(FX + FW, W), min(FY + FH, H)
    part = f[y0 - FY:y1 - FY, x0 - FX:x1 - FX]
    a = part[:, :, 3:4].astype(np.float32) / 255
    img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - a) + part[:, :, :3] * a).astype(np.uint8)
    frames.append(img)

# the end cross-fades into the start (the clip itself does not loop)
X = 12
for j in range(X):
    a = (j + 1) / (X + 1)
    frames[N - X + j] = cv2.addWeighted(frames[N - X + j], 1 - a, frames[j], a, 0)
frames = frames[:N]

proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                         '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                         '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for img in frames:
    proc.stdin.write(img.tobytes())
proc.stdin.close()
proc.wait()
cv2.imwrite(OUT.replace('intro-', 'callout-').replace('.mp4', '.jpg').replace('cards/callout', 'cards/callout'), frames[0])
print(OUT, len(frames), 'frames')
