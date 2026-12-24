# The flames of the slow-spin tease (game.tease 'blaze'): tools/fx/realfire.py's column of fire, fitted to one reel: its
# sides and foot melt away (they were cut square and spilled over the frame) and the white core is held back to yellow.
#   python3 source/tools/make_tease_fire.py      (from games/wicker-husband)
import subprocess, numpy as np
from PIL import Image
OUT, N, W, H = 'assets/decor/fire.webp', 32, 192, 384
subprocess.run(['python3', '../../tools/fx/realfire.py', 'flame', '/tmp/fire_raw.webp', '--frames', str(N), '--size', f'{W}x{H}', '--seed', '23'], check=True)
a = np.array(Image.open('/tmp/fire_raw.webp').convert('RGBA')).astype(np.float32)
x = (np.arange(W * N) % W + .5) / W; y = (np.arange(H) + .5) / H
s = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
a[..., 3] *= s(np.minimum(x, 1 - x) / .22)[None] * s((1 - y) / .10)[:, None]
hot = np.clip((a[..., :3].min(2) - 60) / 195, 0, 1)[..., None]
a[..., :3] = a[..., :3] * (1 - hot) + np.array([255, 196, 70], np.float32) * hot
Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(OUT, quality=82, method=5); print(OUT)
