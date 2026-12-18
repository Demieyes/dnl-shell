#!/usr/bin/env python3
"""Checks that every looping film in a game has no visible cut where it wraps round.

Compares the jump from the last frame back to the first with the ordinary frame-to-frame motion.
Usage: python3 tools/check-loops.py <game>    (films in cards/, titles/ backgrounds and character/idle)
"""
import glob, os, subprocess, sys
import numpy as np

def frames(path, w=160):
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height',
                            '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    W, H = int(probe[0]), int(probe[1]); h = max(2, round(H * w / W / 2) * 2)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)

def check(path):
    f = frames(path)
    steps = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    wrap = np.abs(f[-1] - f[0]).mean()
    typical = float(np.median(steps)); worst = float(np.percentile(steps, 95))
    ok = wrap <= max(worst * 1.5, typical * 2.5, 1.0)
    return ok, wrap, typical, worst

game = sys.argv[1]
root = f'games/{game}/assets'
films = sorted(glob.glob(f'{root}/cards/*.mp4') + glob.glob(f'{root}/cards/*.webm') +
               glob.glob(f'{root}/character/idle.webm') + glob.glob(f'{root}/background*/*.mp4'))
bad = 0
for p in films:
    ok, wrap, typical, worst = check(p)
    bad += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {os.path.relpath(p, root):28s} wrap jump {wrap:5.1f}  normal step {typical:4.1f} (busy {worst:4.1f})")
print('LOOPS', 'PASS' if not bad else f'FAIL ({bad} with a cut)')
sys.exit(1 if bad else 0)
