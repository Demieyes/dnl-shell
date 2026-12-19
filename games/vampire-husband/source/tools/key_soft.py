# Magenta-screen clip -> see-through WebM (VP9 alpha, 900x1600, 24 fps) and a WebP for Safari (360x640, 12 fps).
# Like snowball-brawl/source/keym.py, plus a soft fade over the outer 3% at the left and right: where a cape tip
# brushes the picture edge for a moment it fades out instead of ending in a straight cut (Dylan, Dec 2026).
import sys, subprocess, numpy as np, cv2, os
from PIL import Image
src, name, out = sys.argv[1], sys.argv[2], sys.argv[3]
ramp = np.clip(np.minimum(np.arange(900), 899 - np.arange(900)) / 27.0, 0, 1)
EDGE = (ramp * ramp * (3 - 2 * ramp)).astype(np.float32)
tmp = f'/tmp/keym_{name}'; os.makedirs(tmp, exist_ok=True)
for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
cap = cv2.VideoCapture(src); i = 0; frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    f = cv2.resize(f, (900, 1600), interpolation=cv2.INTER_AREA)
    b, g, r = [c.astype(np.float32) for c in cv2.split(f)]
    d = np.sqrt((255 - r) ** 2 + g ** 2 + (255 - b) ** 2)
    m = np.clip(1 - (d - 50) / 70, 0, 1)
    a = ((1 - m) * 255).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (3, 3), 0)
    a = (a.astype(np.float32) * EDGE[None, :]).astype(np.uint8)
    spill = np.clip(np.minimum(r, b) - g, 0, None) * (m > 0.02)
    r2 = np.clip(r - spill * 0.5 * m, 0, 255); b2 = np.clip(b - spill * 0.5 * m, 0, 255)
    rgba = cv2.merge([b2.astype(np.uint8), g.astype(np.uint8), r2.astype(np.uint8), a])
    cv2.imwrite(f'{tmp}/{i:04d}.png', rgba); frames.append(f'{tmp}/{i:04d}.png'); i += 1
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{tmp}/%04d.png', '-c:v', 'libvpx-vp9',
                '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '30', '-deadline', 'good', '-cpu-used', '4',
                '-auto-alt-ref', '0', f'{out}/{name}.webm'], check=True)
ims = [Image.open(p).resize((360, 640), Image.LANCZOS) for p in frames[::2]]
ims[0].save(f'{out}/{name}.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=80, method=4)
print(name, i, 'frames')
