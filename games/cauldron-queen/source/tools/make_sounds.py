"""ElevenLabs takes (source/audio/elevenlabs, via Layer, 24 Dec 2026) -> listening copies: silence off the front, tail faded, evened out in loudness; songs cut to a seamless loop.
   python3 source/tools/make_sounds.py <out folder>"""
import os, sys, glob, subprocess, numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/elevenlabs')); out = sys.argv[1]; SR = 44100
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def save(x, f): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '160k', f], input=x.astype(np.float32).tobytes(), check=True)
def loud(x, win=.4):
    n = min(len(x), int(win * SR)); p = np.concatenate([[0], np.cumsum((x ** 2).mean(1))]); return 10 * np.log10((p[n:] - p[:-n]).max() / n + 1e-12)
def limit(x, top=.89):
    """softly holds peaks under the top"""
    a = np.abs(x).max(1); w = int(.004 * SR); k = np.lib.stride_tricks.sliding_window_view(np.pad(a, w, mode='edge'), 2 * w + 1).max(1); g = np.minimum(1, top / np.maximum(k, 1e-9)); g = np.convolve(np.pad(g, w, mode='edge'), np.ones(2 * w + 1) / (2 * w + 1), 'valid'); return np.clip(x * g[:, None], -top, top)
def effect(f):
    x = load(f); e = np.abs(x).max(1); m = e.max(); on = max(0, int(np.argmax(e > m * .05)) - int(.004 * SR)); off = len(e) - int(np.argmax(e[::-1] > m * .012)); x = x[on:off + int(.03 * SR)].copy(); r = int(.03 * SR); x[-r:] *= np.linspace(1, 0, r)[:, None]; q = int(.003 * SR); x[:q] *= np.linspace(0, 1, q)[:, None]
    gain = -15 - loud(x); return limit(x * 10 ** (min(gain, 26) / 20)), on / SR, gain
def song(f, lo, bpm):
    x = load(f); m = x.mean(1); H, n = 256, 2048; w = np.hanning(n); S = np.log1p(20 * np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m, n)[::H] * w, axis=1))[:, 2:400]); S -= S.mean(1, keepdims=True); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
    beat = 60 / bpm * SR / H; W = int(beat * 2); best = (-1,)  # two beats after the end must sound like the two after the start
    level = np.array([np.sqrt((m[i * H:i * H + n] ** 2).mean()) for i in range(len(S))])
    for s in range(0, int(beat * 8)):
        for bars in range(lo, 17):
            for d in range(-4, 5):
                L = int(round(bars * 4 * beat)) + d
                if s + L + W >= len(S) or level[s + L:s + L + W].mean() < level.mean() * .5: continue
                q = (S[s:s + W] * S[s + L:s + L + W]).sum(1).mean() + bars * .002
                if q > best[0]: best = (q, s, L, bars)
    q, s, L, bars = best; a, b = s * H, (s + L) * H; seg = int(.03 * SR); ref = m[a:a + seg * 8]; c = [np.dot(ref, m[b + d:b + d + len(ref)]) for d in range(-400, 401)]; b += int(np.argmax(c)) - 400
    y = x[a:b].copy(); r = int(.025 * SR); k = np.linspace(0, 1, r)[:, None]; y[:r] = y[:r] * np.sqrt(k) + x[b:b + r] * np.sqrt(1 - k); y *= 10 ** ((-17 - loud(y, 3)) / 20); print(f, 'loop', round(a / SR, 2), '->', round(b / SR, 2), 'bars', bars, 'match', round(q, 3)); return limit(y)
os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob('*.mp3')):
    if f.startswith('music'): y = song(f, 8, 112 if 'base' in f else 140); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', f'{out}/{f[:-4]}.wav'], input=y.astype(np.float32).tobytes()); save(y, f'{out}/{f}'); continue
    y, on, g = effect(f); save(y, f'{out}/{f}'); print(f'{f:18s} {len(y) / SR:.2f}s front cut {on * 1000:.0f}ms gain {g:+.0f}dB')
