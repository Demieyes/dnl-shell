# Squawk's realistic ship's wheel and cannon blast (Layer, Dec 2026) made into game files:
#  wheel: magenta keyed out, cut to the wheel, 512x512 PNG  -> assets/fx/wheel.png
#  blast: black keyed out by brightness (fire stays solid, smoke turns see-through), a soft round fade takes away the
#         cannon barrel at the left edge and the faint ground at the bottom -> assets/fx/cannon-blast.webm (VP9 alpha) + .webp
import numpy as np, cv2, os, subprocess
from PIL import Image
src = 'source/fx'; out = 'assets/fx'
im = np.array(Image.open(f'{src}/wheel-magenta.png').convert('RGB')).astype(np.float32)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
d = np.sqrt((255 - r) ** 2 + g ** 2 + (255 - b) ** 2)
m = np.clip(1 - (d - 60) / 70, 0, 1)
a = ((1 - m) * 255).astype(np.uint8)
spill = np.clip(np.minimum(r, b) - g, 0, None) * (m > 0.02)
rgb = np.stack([np.clip(r - spill * 0.6 * m, 0, 255), g, np.clip(b - spill * 0.6 * m, 0, 255)], -1).astype(np.uint8)
w = Image.fromarray(np.dstack([rgb, a]), 'RGBA')
w = w.crop(w.getbbox()); s = max(w.size); c = Image.new('RGBA', (s, s)); c.paste(w, ((s - w.width) // 2, (s - w.height) // 2))
c.resize((512, 512), Image.LANCZOS).save(f'{out}/wheel.png')
tmp = '/tmp/blastkey'; os.makedirs(tmp, exist_ok=True)
for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
cap = cv2.VideoCapture(f'{src}/cannon-blast-black.mp4'); i = 0; frames = []
H = W = 480
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dist = np.sqrt(((xx / W - 0.56) / 0.50) ** 2 + ((yy / H - 0.42) / 0.44) ** 2)
fade = np.clip((1 - dist) / 0.35, 0, 1) ** 1.5  # a soft round edge: no straight cut, barrel and ground gone
while True:
    ok, f = cap.read()
    if not ok: break
    f = cv2.resize(f, (W, H)).astype(np.float32)
    lum = f.max(axis=2)
    al0 = np.clip((lum - 18) / 120, 0, 1)
    col = np.clip(f / np.maximum(al0[..., None], 1e-3), 0, 255)  # un-premultiply by the brightness key only (not the
    al = al0 * fade                                                # fade), so the soft edge keeps the fire's colour
    rgba = np.dstack([col[..., 0], col[..., 1], col[..., 2], al * 255]).astype(np.uint8)
    cv2.imwrite(f'{tmp}/{i:04d}.png', rgba); frames.append(f'{tmp}/{i:04d}.png'); i += 1
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{tmp}/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p',
                '-b:v', '0', '-crf', '32', '-deadline', 'good', '-cpu-used', '4', '-auto-alt-ref', '0', f'{out}/cannon-blast.webm'], check=True)
ims = [Image.open(p).convert('RGBA').resize((300, 300), Image.LANCZOS) for p in frames[::2]]
ims[0].save(f'{out}/cannon-blast.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=75, method=4)
print('wheel and blast:', i, 'frames')
