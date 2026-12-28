"""An intro film (cards/intro-N.mp4 + its still) from frames filmed in the game itself, so it always shows the current art (free).
  NO_MONEY=1 node tools/film-game.mjs /tmp/f "<feature>" <book> <from> <seconds> <x> <y> <w> <h>      (w:h = 1.6)
  python3 tools/make-intro-film.py <id> /tmp/f <N> <first frame> <last frame> <still, 0 to 1>"""
import cv2, glob, subprocess, sys, numpy as np
g, d, n, a, b, still = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]); G = f'games/{g}/assets/cards/'; fade = 12
f = [cv2.resize(cv2.imread(p), (640, 400), interpolation=cv2.INTER_AREA).astype(np.float32) for p in sorted(glob.glob(d + '/*.png'))[a:b]]
k = len(f) - fade; out = f[fade:k] + [f[k + i] * (1 - (i + 1) / fade) + f[i] * ((i + 1) / fade) for i in range(fade)]  # the end melts into the start
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '640x400', '-r', '24', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21', '-preset', 'slow', '-movflags', '+faststart', f'{G}intro-{n}.mp4'], stdin=subprocess.PIPE)
for q in out: p.stdin.write(q.clip(0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); cv2.imwrite(f'{G}callout-{n}.jpg', out[int(len(out) * still)].clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(n, len(out) / 24, 's')
