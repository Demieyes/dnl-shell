# Shrinks every character clip (WebM with alpha and WebP) and the poster by S, anchored at the bottom centre, so his
# wings stay inside the picture edge; game.js character.scale goes up by 1/S so he looks the same size (Dec 2026).
import sys, subprocess, os
from PIL import Image, ImageSequence
S = float(sys.argv[1]); d = sys.argv[2]
for f in sorted(os.listdir(d)):
    p = os.path.join(d, f)
    if f.endswith('.webm'):
        out = p + '.tmp.webm'
        vf = f"scale=iw*{S}:ih*{S},pad=900:1600:(ow-iw)/2:oh-ih:color=black@0,format=yuva420p"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-c:v', 'libvpx-vp9', '-i', p, '-vf', vf, '-c:v', 'libvpx-vp9',
                        '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '30', '-deadline', 'good', '-cpu-used', '4',
                        '-auto-alt-ref', '0', out], check=True)
        os.replace(out, p)
    elif f.endswith('.webp') or f == 'poster.png':
        im = Image.open(p); frames, durs = [], []
        for fr in ImageSequence.Iterator(im):
            fr = fr.convert('RGBA'); w, h = fr.size
            small = fr.resize((round(w * S), round(h * S)), Image.LANCZOS)
            c = Image.new('RGBA', (w, h), (0, 0, 0, 0)); c.paste(small, ((w - small.width) // 2, h - small.height), small)
            frames.append(c); durs.append(fr.info.get('duration', 83))
        if f.endswith('.webp'):
            frames[0].save(p, save_all=True, append_images=frames[1:], duration=durs, loop=0, quality=80, method=4)
        else:
            frames[0].save(p)
    print('shrunk', f)
