"""His win clip has no film kept, so it is brought back from its first keying (commit 432c3a2, before it was scaled and coded twice more), in
one step to the size of the other clips (source/tools/key_soft.py).   python3 games/captain-squawk/source/tools/sharpen_win.py <first win.webm> <out dir>"""
import subprocess, os, sys, cv2, numpy as np
from PIL import Image
d = '/tmp/win_frames'; os.makedirs(d, exist_ok=True); [os.remove(f'{d}/{f}') for f in os.listdir(d)]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-c:v', 'libvpx-vp9', '-i', sys.argv[1], d + '/a%04d.png'])
for i, f in enumerate(sorted(os.listdir(d))):
    p = cv2.imread(f'{d}/{f}', -1).astype(np.float32); p[..., :3] *= p[..., 3:] / 255; p = cv2.resize(p, (792, 1408), interpolation=cv2.INTER_AREA)
    p[..., :3] = np.clip(p[..., :3] + .5 * (p[..., :3] - cv2.GaussianBlur(p[..., :3], (0, 0), 1.1)), 0, p[..., 3:]); p[..., :3] /= np.maximum(p[..., 3:] / 255, 1e-3)
    o = np.zeros((1600, 900, 4), np.uint8); o[192:, 54:846] = np.clip(p, 0, 255); cv2.imwrite(f'{d}/{i:04d}.png', o); os.remove(f'{d}/{f}')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', d + '/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '38', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', sys.argv[2] + '/win.webm'])
[os.remove(f'{d}/{f}') for f in os.listdir(d)]
