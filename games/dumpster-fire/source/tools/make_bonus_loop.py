# Rebuilds the bonus music loop so it opens on the guitar section (Dylan, v12: "the guitar part should start
# right away"). The first cut (make_audio.py) took 16 bars from beat 8 and left most of the guitar out: it lives
# in the track's last section, from beat 68 (34.1 s) to the end.
# The new loop: the guitar section from beat 68 to an end bar, then the track from beat 8 up to beat 68 again,
# so its own end runs straight back into its start. The one cut (end bar -> beat 8) is chosen where the bars
# leading into each sound most alike, and crossfaded over 30 ms. Then the same 4 intensity levels as make_audio.
#   python3 -I make_bonus_loop.py
import os, subprocess
import numpy as np
import librosa, soundfile as sf

here = os.path.dirname(os.path.abspath(__file__))
game = os.path.dirname(os.path.dirname(here))
SRC = os.path.join(game, 'source', 'sound', 'music-bonus-a.mp3')
OUT = os.path.join(game, 'assets', 'audio')
TMP = '/tmp/df_bonus_loop'
os.makedirs(TMP, exist_ok=True)
SR = 44100

y, _ = librosa.load(SRC, sr=SR, mono=False)
mono = librosa.to_mono(y)
_, beats = librosa.beat.beat_track(y=mono, sr=SR, units='samples')
step = int(np.median(np.diff(beats)))
beat = lambda i: int(beats[i]) if i < len(beats) else int(beats[-1] + (i - len(beats) + 1) * step)
GUITAR, BACK = 68, 8
chroma = librosa.feature.chroma_stft(y=mono, sr=SR, hop_length=512)
bar = lambda i: chroma[:, beat(i - 4) // 512:beat(i) // 512].mean(axis=1)
ends = [e for e in (84, 88, 92) if beat(e) <= mono.shape[0]]
end = min(ends, key=lambda e: np.abs(bar(e) - bar(BACK)).mean())
print('guitar from beat', GUITAR, f'({beat(GUITAR) / SR:.2f}s)', 'to beat', end, f'({beat(end) / SR:.2f}s), then beat', BACK, 'to', GUITAR)

a = y[:, beat(GUITAR):beat(end)]
b = y[:, beat(BACK):beat(GUITAR)]
xf = int(0.03 * SR)
ramp = np.linspace(0, 1, xf)
# the cut: the end bar's next 30 ms fades out under the start of beat 8
tail = y[:, beat(end):beat(end) + xf]
if tail.shape[1] < xf:
    tail = np.pad(tail, ((0, 0), (0, xf - tail.shape[1])))
b = b.copy()
b[:, :xf] = b[:, :xf] * ramp + tail * (1 - ramp)
seg = np.concatenate([a, b], axis=1)
# the wrap (beat 68 back to beat 68) is continuous by construction; a 30 ms blend of what follows beat 68 keeps it so

# (no blend needed there)
wav = os.path.join(TMP, 'music-bonus-loop.wav')
sf.write(wav, seg.T, SR)
print('loop', round(seg.shape[1] / SR, 2), 's')

levels = [
    'lowpass=f=450,volume=-9dB',
    'lowpass=f=1600,volume=-5dB',
    'volume=-2dB',
    'acompressor=threshold=0.25:ratio=3:attack=5:release=80,volume=1.5dB,alimiter=limit=0.95',
]
def encode(src, name):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-c:a', 'libopus', '-b:a', '128k', os.path.join(OUT, name + '.webm')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-b:a', '192k', os.path.join(OUT, name + '.mp3')], check=True)
for i, chain in enumerate(levels):
    out = os.path.join(TMP, f'music-bonus-{i}.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', chain, out], check=True)
    encode(out, f'music-bonus-{i}')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(TMP, 'music-bonus-2.wav'), '-b:a', '192k', os.path.join(OUT, 'music-bonus.mp3')], check=True)
