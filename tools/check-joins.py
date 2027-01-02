"""Do his clips run into each other, and through themselves, without a jump?   python3 tools/check-joins.py <game>
(Dylan, 29 Dec 2026, Dice Yard: "Animation breaks a bit in the celebration make sure it doesnt for any of the others too on transitions of animation.")

Two measures, on the clips as the game shows them (clipZoom and clipShift applied, feet at the bottom middle):
  joins  how far each clip's first and last frame is from the first frame of his rest clip: he goes from one to another there. A clip that stands
         1.6% bigger measures 5.9; a good one under 2.2.
  steps  a frame that is far from the one before it while its neighbours move on calmly either side: a cut in the middle of a movement. A fast
         movement is a run of big steps, a cut is one alone.
A game that cross-fades its clips (character.cut not set) is only warned about joins."""
import glob, json, os, subprocess, sys
import numpy as np, cv2
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); game = sys.argv[1]; base = f'{root}/games/{game}/'
cfg = json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import g from 'file://{base}game.js'; console.log(JSON.stringify(g.character))"], capture_output=True, text=True, check=True).stdout)
W, H = 420, 700
def clip(p, name):
    w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')[:2])
    sh = round(256 * h / w / 2) * 2
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', p, '-vf', f'scale=256:{sh}', '-pix_fmt', 'rgba', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, sh, 256, 4).astype(np.float32)
    z, dx = cfg.get('clipZoom', {}).get(name, 1), cfg.get('clipShift', {}).get(name, 0) * 256
    M = np.float32([[z, 0, W / 2 - 128 * z + dx], [0, z, H - sh * z]]); out = []
    for a in f:
        a = a.copy(); a[..., :3] *= a[..., 3:] / 255; o = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR); out.append(o[..., :3] + 90 * (1 - o[..., 3:] / 255))
    return out
films = {os.path.basename(p)[:-5]: p for p in sorted(glob.glob(base + 'assets/character/*.webm'))}
if 'idle' not in films: print('no filmed character: nothing to check'); sys.exit(0)
rest = clip(films['idle'], 'idle')[0]; bad = 0
for name, p in films.items():
    f = clip(p, name); k = (W * H) / 1000
    ends = [float(np.abs(f[i] - rest).mean()) * 294 / k for i in (0, -1)]
    d = np.array([np.abs(b - a).mean() for a, b in zip(f, f[1:])]) * 294 / k
    cuts = []
    for i in range(1, len(d) - 1):
        near = max(d[i - 1], d[i + 1])
        if d[i] > 7 and d[i] > 3 * near: cuts.append((i + 1, round(float(d[i]), 1)))
    join = max(ends) > 2.6; wrong = bool(cuts) or bool(join and cfg.get("cut")); bad += wrong
    print('FAIL' if wrong else 'warn' if join else 'ok  ', f'{name:16} joins {ends[0]:.1f} {ends[1]:.1f}  biggest step {d.max():.1f}', f'cut at frame {cuts}' if cuts else '')
print('JOINS ' + ('FAIL' if bad else 'PASS')); sys.exit(1 if bad else 0)
