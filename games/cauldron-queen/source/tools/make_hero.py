"""Her two full-size clips for the bonus cards and the max-win screen: character/hero-<name>.webm at the film's own 1080 x 1920 and a WebP for Safari, cut out
finely (fine_key.py). Filmed 28 Dec 2026 from source/character/card-first.png, where she fills the picture: the older clips had her at half its height, and
stood this tall on a screen she looked soft.   python3 source/tools/make_hero.py cardwin cardstart"""
import os, shutil, subprocess, sys, cv2
from PIL import Image
sys.path.insert(0, 'source/tools'); from fine_key import fine
USE = {'cardwin': (2, 100), 'cardstart': (8, 104)}  # first and last frame used: they meet, so it loops
for name in sys.argv[1:]:
    c = cv2.VideoCapture(f'source/character/{name}-green.mp4'); t = '/tmp/hero'; shutil.rmtree(t, ignore_errors=True); os.makedirs(t); small = []; i = 0
    a, b = USE[name]
    for k in range(b + 1):
        f = c.read()[1]
        if k < a: continue
        q = fine(f, (1080, 1920), .12); cv2.imwrite(f'{t}/{i:04d}.png', q, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        if i % 2 == 0: small.append(Image.fromarray(cv2.cvtColor(q, cv2.COLOR_BGRA2RGBA)).resize((576, 1024), Image.LANCZOS))
        i += 1
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', t + '/%04d.png', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '39', '-deadline', 'good', '-cpu-used', '2', '-row-mt', '1', '-auto-alt-ref', '0', f'assets/character/hero-{name}.webm'], check=True)
    small[0].save(f'assets/character/hero-{name}.webp', save_all=True, append_images=small[1:], duration=83, loop=0, quality=52, method=5)
    print(name, i, round(i / 24 * 1000), [os.path.getsize(f'assets/character/hero-{name}.{e}') // 1000 for e in ('webm', 'webp')], flush=True); shutil.rmtree(t)
