"""Her filmed broom surf (source/character/surf-green.mp4, Layer, 28 Dec 2026) -> the scene change's rider: decor/rider.webm (see-through)
and decor/rider-live.webp for Safari. Twice the film's frames (she juddered on waves that move 60 times a second); 4 to 138 meet, so it goes round without a jump.   Run from games/cauldron-queen."""
import os, shutil, subprocess, cv2, numpy as np
from PIL import Image
import sys; sys.path.insert(0, 'source/tools')
from fine_key import fine
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.96', '-t', '3', '-i', 'source/character/surf-green.mp4', '-vf', 'minterpolate=fps=48:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '/tmp/surf48.mp4'], check=True)
A, B, X, Y, W, H, OUTW = 4, 138, 36, 536, 1032, 1060, 800
c = cv2.VideoCapture('/tmp/surf48.mp4'); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f)
def cut(f):
    k = fine(f, (1080, 1920), .25); n, l, s, _ = cv2.connectedComponentsWithStats((k[..., 3] > 60).astype(np.uint8)); main = (l == 1 + int(np.argmax(s[1:, 4]))).astype(np.uint8)
    k[..., 3] = k[..., 3] * cv2.dilate(main, np.ones((9, 9), np.uint8))  # the film's wind streaks go
    k = k[Y:Y + H, X:X + W].astype(np.float32); k[..., :3] *= k[..., 3:] / 255
    k = cv2.resize(k, (OUTW, round(OUTW * H / W / 2) * 2), interpolation=cv2.INTER_AREA); k[..., :3] /= np.maximum(k[..., 3:] / 255, 1e-3); return np.clip(k, 0, 255).astype(np.uint8)
S = [cut(F[i]) for i in range(A, B)]; t = '/tmp/surfk'; shutil.rmtree(t, ignore_errors=True); os.makedirs(t)
for i, k in enumerate(S): cv2.imwrite(f'{t}/{i:04d}.png', k, [cv2.IMWRITE_PNG_COMPRESSION, 1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '48', '-i', t + '/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '36', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', 'assets/decor/rider.webm'], check=True)
I = [Image.open(f'{t}/{i:04d}.png').resize((420, round(420 * H / W)), Image.LANCZOS) for i in range(0, len(S), 3)]
I[0].save('assets/decor/rider-live.webp', save_all=True, append_images=I[1:], duration=62, loop=0, quality=60, method=4)
Image.open(t + '/0000.png').save('assets/decor/rider.webp', quality=86, method=6)
print(len(S), S[0].shape, [os.path.getsize('assets/decor/' + f) // 1000 for f in ('rider.webm', 'rider-live.webp', 'rider.webp')])
