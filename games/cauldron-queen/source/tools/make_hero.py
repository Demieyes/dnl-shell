"""Her clips for the big-win screen, where she stands nearly the height of the screen: character/hero-<clip>.webm at 1152 x 2016 and a WebP for
Safari, cut out finely (fine_key.py). Same frames as key_clips.py, so she runs from one into the next.   python3 source/tools/make_hero.py bigwin bonus"""
import os, shutil, subprocess, sys, cv2, numpy as np
from PIL import Image
sys.path.insert(0, 'source/tools'); from fine_key import fine
src = open('source/tools/key_clips.py').read(); ns = {}; exec(src[src.index('SEG = {'):src.index('soft = lambda')], ns)
for name in sys.argv[1:]:
    c = cv2.VideoCapture(f'source/character/{name}-green.mp4'); F = []
    while True:
        ok, f = c.read()
        if not ok: break
        F.append(f)
    idx = []
    for a, b, v in ns['SEG'][name][0]:
        t = a
        while t < b - 1e-6: idx.append(min(len(F) - 1, round(t * 24))); t += v / 24
    idx = [k for n, k in enumerate(idx) if n not in ns['DROP'].get(name, ())]
    t = f'/tmp/hero'; shutil.rmtree(t, ignore_errors=True); os.makedirs(t); small = []
    for i, k in enumerate(idx):
        q = fine(F[k], (1152, 2016)); cv2.imwrite(f'{t}/{i:04d}.png', q, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        if i % 2 == 0: small.append(Image.fromarray(cv2.cvtColor(q, cv2.COLOR_BGRA2RGBA)).resize((576, 1008), Image.LANCZOS))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', t + '/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '30', '-deadline', 'good', '-cpu-used', '3', '-row-mt', '1', '-auto-alt-ref', '0', f'assets/character/hero-{name}.webm'], check=True)
    small[0].save(f'assets/character/hero-{name}.webp', save_all=True, append_images=small[1:], duration=83, loop=0, quality=70, method=3)
    print(name, len(idx), [os.path.getsize(f'assets/character/hero-{name}.{e}') // 1000 for e in ('webm', 'webp')], flush=True); shutil.rmtree(t)
