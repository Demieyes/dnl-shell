"""The order his filmed frames play in: python recut_smears.py <folder of source/character> <out folder> [clip ...]
29 Dec 2026, second go (Dylan: "Animation breaks a bit in the celebration make sure it doesnt for any of the others too"): the first go took every smeared frame
out, and with them the in-betweens, so he jumped from mid-air to standing and the hen from his head to his arm. A smear lasts 1/24 s and IS the movement: they are
all back. Only frames with a real fault (extra arms, an egg stuck to his face, eggs hanging in the air) stay out, and each place joins poses that match.
tools/check-joins.py measures it: no step inside a clip, and no change from clip to clip, may jump."""
import subprocess, sys
import numpy as np
src, out = sys.argv[1:3]
W, H = 768, 1344
R = lambda a, b: list(range(a, b + 1)) if a <= b else list(range(a, b - 1, -1))
ALL = R(0, 123)
ORDER = {
    # the film held the hen up with the egg stuck to his face (8 to 60): he goes into the hug by the way he comes out of it, played backwards
    'hero-cardwin': ('cardwin', R(0, 4) + R(102, 64) + R(65, 97) + R(77, 123)),
    # one clean turn out of the long spin, which drew two eggs and four arms
    'bigwin': ('bigwin', R(0, 42) + [46, 56, 57] + R(58, 123)),
    # his juggling had eggs hanging in the air and no hand on the hen: the hen lays three bursts of eggs instead
    'bonus': ('bonus', R(0, 47) + R(28, 47) + R(28, 51) + R(97, 123)),
    'hero-cardstart': ('cardstart', R(0, 21) + [23] + R(23, 123)), 'win': ('win', ALL), 'idle2': ('idle2', ALL), 'dance': ('dance', ALL), 'hero-maxwin': ('maxwin', ALL), 'letdown': ('letdown', ALL),
    # (his film is already recut: recut_sneeze.py) the head comes back down through the pose it went up by
    'idle3': ('idle3', R(0, 69) + [35] + R(70, 88)),
}
for name, (film, order) in ORDER.items():
    if sys.argv[3:] and name not in sys.argv[3:]: continue
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{src}/{film}-green.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '10', '-pix_fmt', 'yuv444p', f'{out}/{name}.mp4'], stdin=subprocess.PIPE)
    for k in order: p.stdin.write(f[k].tobytes())
    p.stdin.close(); p.wait(); print(name, len(order), 'frames', round(len(order) / 24 * 1000), 'ms')
