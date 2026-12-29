"""Frames in which the video model smeared or doubled him are taken out (harsh review, 29 Dec 2026): python recut_smears.py <folder of source/character> <out folder>
cardwin: he held the hen up with the egg stuck to his face; now he hugs both and sways. bigwin: the spin drew two eggs and four arms. The rest: single frames."""
import subprocess, sys
import numpy as np
src, out = sys.argv[1:3]
W, H = 768, 1344
R = lambda a, b: list(range(a, b + 1))
CUTS = {
    # (only the frames at each end of the sway: his head is mush as it passes through the middle)
    'cardwin': R(0, 7) + (R(64, 68) + [68, 69, 70] + R(75, 77) + R(77, 80) + R(84, 88) + R(88, 90) + R(94, 97) + R(97, 99)) * 3 + [101, 102] + R(104, 123),
    'bigwin': R(0, 39) + R(58, 123),
    # his juggling had eggs hanging in the air and no hand on the hen: the hen lays three bursts of eggs instead
    'bonus': R(0, 8) + R(10, 47) + R(28, 47) + R(28, 51) + R(98, 123),
    'cardstart': R(0, 20) + R(27, 123),
    'win': R(0, 36) + R(39, 72) + R(75, 123),
    'idle2': R(0, 94) + R(96, 123),
    'dance': R(0, 59) + R(61, 123),
    'maxwin': R(0, 123),
    'letdown': R(0, 22) + R(25, 123),
}
# a second, stricter look (soft patches with no ink line near them): these places in the lists above go too
MORE = {'bigwin': [11, 12, 89, 90, 91], 'dance': [5, 60, 85, 86], 'cardstart': [81, 82], 'idle2': [18, 56, 57, 77, 94, 95], 'maxwin': [93, 94], 'win': [20, 37]}
for name, order in CUTS.items():
    order = [k for i, k in enumerate(order) if i not in MORE.get(name, [])]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{src}/{name}-green.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    assert len(f) == 124, (name, 'is already recut')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '10', '-pix_fmt', 'yuv444p', f'{out}/{name}.mp4'], stdin=subprocess.PIPE)
    for k in order: p.stdin.write(f[k].tobytes())
    p.stdin.close(); p.wait(); print(name, len(order), 'frames', round(len(order) / 24 * 1000), 'ms')
