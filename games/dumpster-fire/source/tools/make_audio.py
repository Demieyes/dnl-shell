# Builds Dumpster Fire's game audio from the picked Layer generations in source/sound/.
#   python3 -I make_audio.py
# Music: cut a seamless 16-bar loop on the beat grid, then 4 intensity levels of it (0 = muffled
# and quiet, 3 = full and punchy), all the same length so the game can cross-fade between them in sync.
# Effects: trim silence, short fade-out, even out loudness per kind. Writes .webm (Opus, gapless) and
# .mp3 for each into assets/audio/.
import os, subprocess
import numpy as np
import librosa, soundfile as sf

here = os.path.dirname(os.path.abspath(__file__))
game = os.path.dirname(os.path.dirname(here))
SRC = os.path.join(game, 'source', 'sound')
OUT = os.path.join(game, 'assets', 'audio')
TMP = '/tmp/df_audio'
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
SR = 44100

def encode(wav, name):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libopus', '-b:a', '128k', os.path.join(OUT, name + '.webm')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-b:a', '192k', os.path.join(OUT, name + '.mp3')], check=True)

def rms_db(y):
    return 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9)

def loop(src, name, bars=16, skip_beats=8):
    y, _ = librosa.load(os.path.join(SRC, src), sr=SR, mono=False)
    mono = librosa.to_mono(y)
    _, beats = librosa.beat.beat_track(y=mono, sr=SR, units='samples')
    n = bars * 4
    best, best_score = None, 1e9
    chroma = librosa.feature.chroma_stft(y=mono, sr=SR, hop_length=512)
    for b0 in range(skip_beats, len(beats) - n):  # the window whose end sounds most like its start
        a, z = beats[b0] // 512, beats[b0 + n] // 512
        if z + 4 > chroma.shape[1]:
            break
        score = np.abs(chroma[:, a:a + 4] - chroma[:, z:z + 4]).mean()
        if score < best_score:
            best, best_score = b0, score
    a, z = beats[best], beats[best + n]
    seg = y[:, a:z].copy()
    xf = int(0.03 * SR)  # 30 ms crossfade of the tail into the head
    tail = y[:, z:z + xf]
    ramp = np.linspace(0, 1, xf)
    seg[:, :xf] = seg[:, :xf] * ramp + tail * (1 - ramp)
    wav = os.path.join(TMP, name + '-loop.wav')
    sf.write(wav, seg.T, SR)
    print(name, 'loop', round(seg.shape[1] / SR, 2), 's from beat', best, 'score', round(best_score, 3))
    levels = [
        'lowpass=f=450,volume=-9dB',
        'lowpass=f=1600,volume=-5dB',
        'volume=-2dB',
        'acompressor=threshold=0.25:ratio=3:attack=5:release=80,volume=1.5dB,alimiter=limit=0.95',
    ]
    for i, chain in enumerate(levels):
        out = os.path.join(TMP, f'{name}-{i}.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', chain, out], check=True)
        encode(out, f'{name}-{i}')

# kind: target loudness (dB RMS of the sound part) and fade-out ms
KIND = {'land': (-20, 60), 'landsoft': (-31, 60), 'fx': (-18, 120), 'tick': (-22, 20), 'sting': (-16, 300), 'amb': (-38, 0)}
FX = [
    ('land-lid-a.wav', 'land-1', 'land'), ('land-box-a.wav', 'land-2', 'land'), ('land-can-a.wav', 'land-3', 'landsoft'),
    ('land-bag-b.wav', 'land-4', 'land'), ('drop-whoosh-a.wav', 'drop', 'fx'), ('tumble-pop-a.wav', 'pop', 'fx'),
    ('mult-up-a.wav', 'multup', 'fx'), ('petrol-b.wav', 'petrol', 'fx', 0.52), ('bonus-land-b.wav', 'sfx-bonusland', 'fx'),
    ('anticipation-a.wav', 'anticipation', 'fx'), ('win-low-b.wav', 'winlow', 'fx'), ('win-over-b.wav', 'winover', 'fx'),
    ('tick-b.wav', 'tick', 'tick'), ('bigwin-b.wav', 'stinger-bigwin', 'sting'), ('ambience-a.wav', 'ambience', 'amb'),
]

def fx(src, name, kind, keep=None):
    y, _ = librosa.load(os.path.join(SRC, src), sr=SR, mono=True)
    if keep:  # only the first `keep` seconds (the petrol can's shake, without the fire whoosh after it)
        y = y[: int(keep * SR)]
    if kind != 'amb':
        y, _ = librosa.effects.trim(y, top_db=45)
    target, fade = KIND[kind]
    loud = y[np.abs(y) > np.abs(y).max() * 0.05] if kind != 'amb' else y
    y = y * 10 ** ((target - rms_db(loud)) / 20)
    y = y / max(1.0, np.abs(y).max() / 0.97)
    if fade:
        k = min(len(y), int(fade / 1000 * SR))
        y[-k:] *= np.linspace(1, 0, k)
    if kind == 'amb':  # loop seam: crossfade the last half second into the first
        k = int(0.5 * SR)
        y[:k] = y[:k] * np.linspace(0, 1, k) + y[-k:] * np.linspace(1, 0, k)
        y = y[:-k]
    wav = os.path.join(TMP, name + '.wav')
    sf.write(wav, y, SR)
    encode(wav, name)
    print(name, round(len(y) / SR, 2), 's')

import sys
if '--fx-only' not in sys.argv:
    loop('music-base-b.mp3', 'music-base')
    loop('music-bonus-a.mp3', 'music-bonus')
for args in FX:
    if len(sys.argv) < 3 or args[1] in sys.argv[2:]:
        fx(*args)

