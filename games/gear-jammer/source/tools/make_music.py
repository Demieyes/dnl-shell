"""The two songs Dylan picked (25 Dec 2026, "A and A"): ElevenLabs takes in source/audio/elevenlabs -> seamless loops in assets/audio,
as loud as the other games' songs.   python3 source/tools/make_music.py
The loops start and end on a bar (12 bars each); found by comparing the two beats after the end with the two after the start."""
import os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, OUT, SR = f'{HERE}/../audio/elevenlabs', f'{HERE}/../../assets/audio', 44100


def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def loudest(x, win=3.0):
    n = int(win * SR); p = np.concatenate([[0], np.cumsum((x ** 2).mean(1))])
    return 10 * np.log10((p[n:] - p[:-n]).max() / n)


def loop(x, near, bpm, bars=12):
    """12 bars from about `near` seconds; the start is set on a drum hit and the end where the wave repeats best."""
    m = x.mean(1); H, n = 256, 2048
    S = np.log1p(20 * np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m, n)[::H] * np.hanning(n), axis=1))[:, 2:400])
    S -= S.mean(1, keepdims=True); S /= np.linalg.norm(S, axis=1, keepdims=True)
    beat = 60 / bpm * SR / H; W = int(beat * 2); best = (-1, 0, 0)
    for s in range(int((near - .3) * SR / H), int((near + .3) * SR / H)):
        for d in range(-4, 5):
            L = int(round(bars * 4 * beat)) + d
            if s + L + W < len(S): best = max(best, ((S[s:s + W] * S[s + L:s + L + W]).sum(1).mean(), s, L))
    q, s, L = best; a, b = s * H, (s + L) * H; ref = m[a:a + int(.24 * SR)]
    b += int(np.argmax([ref @ m[b + d:b + d + len(ref)] for d in range(-400, 401)])) - 400
    y = x[a:b].copy(); r = int(.025 * SR); k = np.linspace(0, 1, r)[:, None]
    y[:r] = y[:r] * np.sqrt(k) + x[b:b + r] * np.sqrt(1 - k)
    print(f'loop {a / SR:.2f} -> {b / SR:.2f} s, match {q:.2f}'); return y


for name, take, near, bpm in (('music-base', 'music-base-a', 2.96, 111.8), ('music-bonus', 'music-bonus-a', 5.91, 143.6)):
    y = loop(load(f'{SRC}/{take}.mp3'), near, bpm)
    y *= 10 ** ((loudest(load(f'{HERE}/../../../cauldron-queen/assets/audio/{name}.mp3')) - loudest(y)) / 20)
    y = np.tanh(y / .9) * .9 if np.abs(y).max() > .89 else y
    for ext, codec in (('mp3', ['-c:a', 'libmp3lame', '-b:a', '160k']), ('webm', ['-c:a', 'libopus', '-b:a', '112k'])):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *codec, f'{OUT}/{name}.{ext}'], input=y.astype(np.float32).tobytes(), check=True)
    print(name, f'{len(y) / SR:.2f} s, loudest {loudest(y):.1f} dB, peak {np.abs(y).max():.2f}')
