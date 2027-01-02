#!/usr/bin/env python3
"""Studio rule 28: a character's filmed clips (assets/character/film/*.mp4, colour left, cut-out right) without jumps, frozen pictures or cut-off props.
    python3 tools/check-clips.py <game id>
Measures each clip at a quarter of its size: how much one picture differs from the next (a jump: far more than any near it), pictures held twice while he moves,
how solid he is at the sides of his picture (a prop that runs out of it), and whether each clip starts and ends in the pose his rest starts in."""
import glob, os, sys
import cv2, numpy as np
gid = sys.argv[1]; D = f'games/{gid}/assets/character/film/'; bad = []
def read(f):
    v = cv2.VideoCapture(f); fps = v.get(5); small, side = [], []
    while True:
        ok, p = v.read()
        if not ok: return small, side, fps
        w = p.shape[1] // 2; small.append(cv2.resize(p[:, :w], (180, 320), interpolation=cv2.INTER_AREA).astype(np.float32)); m = p[:, w:, 1]; side.append(max(float((m[:, k] > 128).mean()) for k in (1, w - 2)) * m.shape[0])
if not os.path.exists(D + 'rest.mp4'): print(f'{gid}: no filmed character, nothing to check'); sys.exit()
diff = lambda a, b: float(np.abs(a - b).mean()); home = read(D + 'rest.mp4')[0][0]
STRIKE = {'slash', 'spray'}   # one blow may land in a single picture: that is the blow
for f in sorted(glob.glob(D + '*.mp4')):
    name = os.path.basename(f)[:-4]; s, side, fps = read(f); d = np.array([diff(a, b) for a, b in zip(s, s[1:])]); say = []
    near = np.array([np.median(np.sort(d[max(0, i - 4):i + 5])[-4:]) for i in range(len(d))]); jumps = [i for i in range(len(d)) if d[i] > 8 and d[i] > 2.2 * near[i]]
    if len(jumps) > (1 if name in STRIKE else 0): say.append(f'jumps at pictures {jumps}')
    twos = sum(1 for i in range(1, len(d) - 1) if d[i] < .12 and d[i - 1] > .9 and d[i + 1] > .9); 
    if twos > 3: say.append(f'{twos} pictures held twice while he moves')
    if max(side) > 24: say.append(f'something {max(side):.0f} px tall runs out of his picture (picture {int(np.argmax(side))})')
    a, z = diff(s[0], home), diff(s[-1], home)
    if name != 'teaseout' and a > 2.5: say.append(f'starts {a:.1f} away from his standing pose')
    if name != 'tease' and z > (max(2.5, 1.1 * d.max()) if name == 'rest' else 2.5):   # (the rest goes round: its seam is one step of its own)
        say.append(f'ends {z:.1f} away from it')
    print(f'{name:9s} {len(s):3d} pictures, {fps:.0f} a second, largest step {d.max():.1f}', '- ' + '; '.join(say) if say else 'ok'); bad += [name] * bool(say)
if not os.path.exists(D + 'home.webp'): print('no home.webp: he goes from his rest into a clip with a plain cut')
print('CLIPS:', 'FAIL ' + ', '.join(bad) if bad else 'PASS'); sys.exit(bool(bad))
