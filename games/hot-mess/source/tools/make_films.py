"""The two intro films, filmed from the game (free), and their stills. With the dev server up (DNL_GAME=hot-mess pnpm dev), from the repo root:
  NO_MONEY=1 node tools/film-game.mjs $T/a "Bomb Bite" 13188 0.77 3.0 340 192 584 365      six bombs go off together
  NO_MONEY=1 node tools/film-game.mjs $T/b "Ghost Pepper" 8207 24.1 2.85 360 12 560 350     the total goes from x67 to x99
  python3 games/hot-mess/source/tools/make_films.py $T/a 1 0 72 .66 ; ... $T/b 2 0 68 .5"""
import cv2, glob, subprocess, sys, numpy as np
d, n, a, b, still = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]); G = 'games/hot-mess/assets/cards/'; fade = 12
f = [cv2.resize(cv2.imread(p), (640, 400), interpolation=cv2.INTER_AREA).astype(np.float32) for p in sorted(glob.glob(d + '/*.png'))[a:b]]
k = len(f) - fade; out = f[fade:k] + [f[k + i] * (1 - (i + 1) / fade) + f[i] * ((i + 1) / fade) for i in range(fade)]  # the end melts into the start
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '640x400', '-r', '24', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21', '-preset', 'slow', '-movflags', '+faststart', f'{G}intro-{n}.mp4'], stdin=subprocess.PIPE)
for q in out: p.stdin.write(q.clip(0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); cv2.imwrite(f'{G}callout-{n}.jpg', out[int(len(out) * still)], [cv2.IMWRITE_JPEG_QUALITY, 90]); print(n, len(out) / 24, 's')
