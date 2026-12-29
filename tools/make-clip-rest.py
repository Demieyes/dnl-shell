"""How far each moment of a character's clips is from the pose they all start and end in (game.character.clipRest):
the shell picks the closest moment to leave a clip early, and fades longer over a bigger gap (stateShell clipFree/react).
   python3 tools/make-clip-rest.py <game-id>        writes games/<id>/clip-rest.js; run again after the clips change"""
import re, sys, glob, os, json, subprocess
import numpy as np
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); gid = sys.argv[1]; folder = f'{root}/games/{gid}/assets/character'
zoom = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', f"const g=(await import('{root}/games/{gid}/game.js')).default;console.log(JSON.stringify(g.character.clipZoom??{{}}))"], cwd=root))
W, H = 192, 336
def frames(name):
    im = Image.open(f'{folder}/{name}.webp'); z = zoom.get(name, 1); out = []
    for i in range(im.n_frames):
        im.seek(i); f = im.convert('RGBA'); w, h = f.size
        if z != 1: f = f.crop((round((w - w / z) / 2), round(h - h / z), round((w + w / z) / 2), h))
        a = np.asarray(f.resize((W, H), Image.BILINEAR)).astype(np.float32); out.append(a[..., :3] * a[..., 3:] / 255)
    return out, (im.info.get('duration') or 83)
names = [os.path.basename(p)[:-5] for p in sorted(glob.glob(f'{folder}/*.webp')) if not os.path.basename(p).startswith('hero-')]; clips = {n: frames(n) for n in names}
start = np.mean([clips[n][0][0] for n in names if re.fullmatch(r'M\d|win|bigwin|bonus|letdown', n)], 0)
rest = {n: [round(float(np.abs(f - start).mean())) for f in fs] for n, (fs, _) in clips.items()}
with open(f'{root}/games/{gid}/clip-rest.js', 'w') as f:
    f.write('// made by tools/make-clip-rest.py: how far each frame (83 ms apart) is from the pose the clips start and end in\nexport default {\n' + ''.join(f'\t{n}: [{", ".join(map(str, v))}],\n' for n, v in rest.items()) + '};\n')
print({n: (v[0], max(v), v[-1]) for n, v in rest.items()})
