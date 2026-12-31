# Magenta-screen clip -> see-through WebM (VP9 alpha, 900x1600, 24 fps) and a WebP for Safari (360x640, 12 fps).
# Like snowball-brawl/source/keym.py, plus a soft fade over the outer 3% at the left and right: where a cape tip
# brushes the picture edge for a moment it fades out instead of ending in a straight cut (Dylan, Dec 2026).
import sys, subprocess, numpy as np, cv2, os
from PIL import Image
src, name, out = sys.argv[1], sys.argv[2], sys.argv[3]
ramp = np.clip(np.minimum(np.arange(1080), 1079 - np.arange(1080)) / 32.0, 0, 1)
EDGE = (ramp * ramp * (3 - 2 * ramp)).astype(np.float32)
tmp = f'/tmp/keym_{name}'; os.makedirs(tmp, exist_ok=True)
for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
# grab: his start is played 2.4 times as fast and the rest 1.5 times, so he snatches as the coins fly
PICK = None
SMALL = float(sys.argv[4]) if len(sys.argv) > 4 else 1
if name == 'grab':
    PICK, t = set(), 0.0
    while t < 124: PICK.add(int(t)); t += 2.4 if t < 30 else 1.5
# 27 Dec 2026: the small win and the look-up, brought back and played faster so they fit the moment
if name in ('smallwin', 'anticipate'): PICK = {int(k * (1.7 if name == 'smallwin' else 1.45)) for k in range(200)}
def film(path):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, f = cap.read()
        if not ok: return fr
        fr.append(f)
shots = [(f, 1, 1, 0) for f in film(src)]           # picture, width, height and rise
if name == 'bonus':
    # its film ends with both hands on his hips, and no film of his goes from there to his rest pose, so two of him showed as one clip
    # faded into the other (30 Dec 2026): he ducks, and hops up out of it holding his coin again
    rest = film(os.path.join(os.path.dirname(src), 'idle-magenta.mp4')); shots = shots[:134]
    shots += [(shots[-1][0], *q) for q in ((1.03, .96, 0), (1.07, .89, 0), (1.12, .81, 0), (1.14, .77, 0))]
    hop = [(.95, 1.08, 40), (.95, 1.09, 74), (.97, 1.05, 84), (.99, 1.02, 70), (.98, 1.04, 34), (1.07, .9, 0), (1.09, .87, 0), (1.03, .96, 0), (.985, 1.02, 0), (1, 1, 0)]
    shots += [(rest[0], *q) for q in hop] + [(rest[k], 1, 1, 0) for k in (1, 2, 3, 2, 1, 0, 1, 2, 1, 0)]
def scaled(rgba, w, h):
    """one step from the film to the clip's size, colours times alpha, and a light sharpening: softening came from scaling and coding three times"""
    p = rgba.astype(np.float32); p[..., :3] *= p[..., 3:] / 255; p = cv2.resize(p, (w, h), interpolation=cv2.INTER_AREA)
    p[..., :3] = np.clip(p[..., :3] + .4 * (p[..., :3] - cv2.GaussianBlur(p[..., :3], (0, 0), 1.1)), 0, p[..., 3:]); p[..., :3] /= np.maximum(p[..., 3:] / 255, 1e-3); return np.clip(p, 0, 255).astype(np.uint8)
n = -1; i = 0; frames = []
for f, sx, sy, up in shots:
    n += 1
    if PICK is not None and n not in PICK: continue
    b, g, r = [c.astype(np.float32) for c in cv2.split(f)]
    d = np.sqrt((255 - r) ** 2 + g ** 2 + (255 - b) ** 2)
    m = np.clip(1 - (d - 50) / 70, 0, 1)
    a = ((1 - m) * 255).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (3, 3), 0)
    a = (a.astype(np.float32) * EDGE[None, :]).astype(np.uint8)
    spill = np.clip(np.minimum(r, b) - g, 0, None) * (m > 0.02)
    r2 = np.clip(r - spill * 0.5 * m, 0, 255); b2 = np.clip(b - spill * 0.5 * m, 0, 255)
    rgba = cv2.merge([b2.astype(np.uint8), g.astype(np.uint8), r2.astype(np.uint8), a])
    if name in ('idle4', 'idle6', 'dance'):  # see-through whites (sword swirls, puffs, a sparkle) let the magenta show: take it out for real
        pink = np.clip(np.minimum(r, b) - g, 0, 255); see = (pink > 14) & (m < 0.98); k = np.clip(1 - pink / 255, 0.02, 1)
        clean = [np.clip((c - (1 - k) * v) / k, 0, 255) for c, v in ((b, 255), (g, 0), (r, 255))]
        for j in range(3): rgba[..., j] = np.where(see, clean[j], rgba[..., j]).astype(np.uint8)
        rgba[..., 3] = np.where(see, np.minimum(rgba[..., 3], k * 255 * EDGE[None, :]), rgba[..., 3]).astype(np.uint8)
    # the first clips were made smaller inside their picture (shrink_clips.py): new ones must match
    w, h = round(900 * SMALL * sx), round(1600 * SMALL * sy); small = scaled(rgba, w, h); feet = round(1600 * SMALL * .115)
    big = np.zeros((1600, 1100, 4), np.uint8); y = 1600 - h - up - round(feet * (1 - sy)); x = (1100 - w) // 2
    y0 = max(0, y); y1 = min(1600, y + h); big[y0:y1, x:x + w] = small[y0 - y:y1 - y]; rgba = big[:, 100:1000]
    cv2.imwrite(f'{tmp}/{i:04d}.png', rgba); frames.append(f'{tmp}/{i:04d}.png'); i += 1
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{tmp}/%04d.png', '-c:v', 'libvpx-vp9',
                '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', os.environ.get('CRF', '30'), '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1',
                '-auto-alt-ref', '0', f'{out}/{name}.webm'], check=True)
ims = [Image.open(p).resize((378, 672), Image.LANCZOS) for p in frames[::2]]
ims[0].save(f'{out}/{name}.webp', save_all=True, append_images=ims[1:], duration=83, loop=0, quality=36, method=4)
print(name, i, 'frames')
for f in frames: os.remove(f)
