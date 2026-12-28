"""The bonus song (Soundza AI loop c59ujzeg9snhkj7bbh8pbw82, free for commercial use, picked by Dylan 28 Dec 2026): cuts the
MP3's padding off so it is exactly 24 bars, matches the main song's loudness, checks the join, writes the .webm and .mp3."""
import re, subprocess, sys
import numpy as np
SRC, OUT = 'games/captain-squawk/source/music-bonus-tropical.mp3', 'games/captain-squawk/assets/audio/music-bonus'
SR, LOOP = 44100, 46.451
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
n = round(LOOP * SR); pad = len(x) - n
print('padding', pad, 'samples; peak of each 200:', [round(float(abs(x[i:i + 200]).max()), 4) for i in range(0, 1600, 200)], 'end:', [round(float(abs(x[len(x) - i - 200:len(x) - i]).max()), 4) for i in range(1400, -1, -200)])
lead = int(sys.argv[1]) if len(sys.argv) > 1 else min(1105, pad)
y = x[lead:lead + n].copy()
def loud(a):
    r = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=a.tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r'I:\s+(-[\d.]+) LUFS', r)[-1])
was = loud(y); y *= 10 ** ((-16 - was) / 20)
print('loudness', was, '-> -16; peak', round(float(abs(y).max()), 3))
step = np.abs(np.diff(y, axis=0)).max(1)
print('join step', round(float(abs(y[0] - y[-1]).max()), 4), 'against the song\'s own 99th percentile', round(float(np.percentile(step, 99)), 4))
wav = ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-']
subprocess.run(wav + ['-c:a', 'libopus', '-b:a', '128k', OUT + '.webm'], input=y.tobytes(), check=True)
subprocess.run(wav + ['-c:a', 'libmp3lame', '-b:a', '160k', OUT + '.mp3'], input=y.tobytes(), check=True)
