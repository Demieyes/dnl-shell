"""Her filmed broom surf (source/character/surf-green.mp4, Layer, 28 Dec 2026) -> the scene change's rider: decor/rider.webm (see-through)
and decor/rider-live.webp for Safari. Frames 25 to 92 meet, so it goes round without a jump.   Run from games/cauldron-queen."""
import os, shutil, subprocess, cv2, numpy as np
from PIL import Image
exec(open('source/tools/key_clips.py').read().split('# [from, to, speed]')[0])
A, B, X, Y, W, H, OUTW = 25, 92, 36, 536, 1032, 1060, 640
c = cv2.VideoCapture('source/character/surf-green.mp4'); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f)
def cut(f):
    k = key(f); n, l, s, _ = cv2.connectedComponentsWithStats((k[..., 3] > 60).astype(np.uint8)); main = (l == 1 + int(np.argmax(s[1:, 4]))).astype(np.uint8)
    k[..., 3] = k[..., 3] * cv2.dilate(main, np.ones((9, 9), np.uint8))  # the film's wind streaks go
    k = k[Y:Y + H, X:X + W].astype(np.float32); k[..., :3] *= k[..., 3:] / 255
    k = cv2.resize(k, (OUTW, round(OUTW * H / W / 2) * 2), interpolation=cv2.INTER_AREA); k[..., :3] /= np.maximum(k[..., 3:] / 255, 1e-3); return np.clip(k, 0, 255).astype(np.uint8)
S = [cut(F[i]) for i in range(A, B)]; t = '/tmp/surfk'; shutil.rmtree(t, ignore_errors=True); os.makedirs(t)
for i, k in enumerate(S): cv2.imwrite(f'{t}/{i:04d}.png', k, [cv2.IMWRITE_PNG_COMPRESSION, 1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', t + '/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '45', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', 'assets/decor/rider.webm'], check=True)
I = [Image.open(f'{t}/{i:04d}.png').resize((340, round(340 * H / W)), Image.LANCZOS) for i in range(0, len(S), 2)]
I[0].save('assets/decor/rider-live.webp', save_all=True, append_images=I[1:], duration=83, loop=0, quality=60, method=4)
Image.open(t + '/0000.png').save('assets/decor/rider.webp', quality=86, method=6)
print(len(S), S[0].shape, [os.path.getsize('assets/decor/' + f) // 1000 for f in ('rider.webm', 'rider-live.webp', 'rider.webp')])
