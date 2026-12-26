"""Frames of film-game.mjs -> cards/intro-1.mp4 and intro-2.mp4 (640 x 400, 24 a second), each fading into its own start, and their stills."""
import cv2, glob, subprocess, sys, numpy as np
T, G = sys.argv[1], 'games/gear-jammer/assets/cards/'
for n, d, hold, fade in ((1, 'a', 6, 12), (2, 'b', 0, 16)):
    f = [cv2.resize(cv2.imread(p), (640, 400), interpolation=cv2.INTER_AREA).astype(np.float32) for p in sorted(glob.glob(f'{T}/{d}/*.png'))]
    f = f + [f[-1]] * hold; k = len(f) - fade; out = f[fade:k] + [f[k + i] * (1 - (i + 1) / fade) + f[i] * ((i + 1) / fade) for i in range(fade)]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '640x400', '-r', '24', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21', '-preset', 'slow', '-movflags', '+faststart', f'{G}intro-{n}.mp4'], stdin=subprocess.PIPE)
    for q in out: p.stdin.write(q.clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); still = out[int(len(out) * (.62 if n == 1 else .3))]; cv2.imwrite(f'{G}callout-{n}.jpg', still, [cv2.IMWRITE_JPEG_QUALITY, 90]); print(n, len(out) / 24, 's')
