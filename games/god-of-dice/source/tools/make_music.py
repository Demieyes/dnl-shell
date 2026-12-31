"""The two songs (Lyria 3 Pro through Layer, 31 Dec 2026: an anime action theme for the main game, a final battle for the bonus) -> seamless loops,
as loud as the other games' songs.   python3 games/god-of-dice/source/tools/make_music.py [out folder]   (from the repo root)
The tempo is measured, then every start beat and length of 16 to 44 bars is tried: the loop kept is the one whose next two bars
after the end are most like its first two, inside the steady middle of the song."""
import subprocess, sys, os, numpy as np
G = 'games/god-of-dice/'; OUT = sys.argv[1] if len(sys.argv) > 1 else G + 'assets/audio'; SR, H, N = 44100, 256, 2048
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def loudest(x, win=3.0): n = int(win * SR); p = np.concatenate([[0], np.cumsum((x ** 2).mean(1))]); return 10 * np.log10((p[n:] - p[:-n]).max() / n)
def loop(x, want, bars_to_try=range(16, 45)):
    m = x.mean(1); S = np.log1p(20 * np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m, N)[::H] * np.hanning(N), axis=1))[:, 2:400]).astype(np.float32)
    on = np.maximum(np.diff(S, axis=0), 0).sum(1); on -= np.convolve(on, np.ones(87) / 87, 'same'); fps = SR / H
    # tempo: a comb over many beats, finely stepped
    best = (-1e9, 0, 0)
    for bpm in np.arange(want * .9, want * 1.1, .02):
        b = 60 / bpm * fps; k = np.arange(16, 220)
        ph = np.arange(0, b, 1.0); idx = (ph[:, None] + k * b).astype(int); idx = idx[:, idx.max(0) < len(on)]; v = on[idx].mean(1); j = int(v.argmax())
        if v[j] > best[0]: best = (v[j], bpm, ph[j])
    _, bpm, phase = best; beat = 60 / bpm * fps
    F = S - S.mean(1, keepdims=True); F /= np.linalg.norm(F, axis=1, keepdims=True) + 1e-9; bar = int(beat * 4); lev = np.convolve((m[:len(S) * H].reshape(-1, H) ** 2).mean(1), np.ones(bar) / bar, 'same'); lev = 10 * np.log10(lev + 1e-9)
    cand = []
    for bars in bars_to_try:
        for b in range(8, int(len(S) / beat)):
            s = int(phase + b * beat); L0 = bars * 4 * beat
            if s + L0 + 2 * bar + 6 >= len(S) - 6 * fps: continue
            sp = np.ptp(lev[s:int(s + L0)][::40])
            for d in range(-3, 4):
                e = int(round(s + L0)) + d; q = float((F[s:s + 2 * bar] * F[e:e + 2 * bar]).sum(1).mean()) + .5 * float((F[s - bar // 2:s] * F[e - bar // 2:e]).sum(1).mean())
                cand.append((q / 1.5 - .008 * max(0, sp - 5) + .0008 * bars, s, e, bars, q / 1.5, sp))
    if len(sys.argv) > 2: print([(round(t[4], 3), t[3], round(t[1] * H / SR, 1)) for t in sorted(cand, reverse=True)[:40:8]])
    c = max(cand); _, s, e, bars, q, sp = c; a, b = s * H, e * H; ref = m[a:a + int(.24 * SR)]; r = [ref @ m[b + d:b + d + len(ref)] for d in range(-500, 501)]; b += int(np.argmax(r)) - 500
    y = x[a:b].copy(); f = int(.03 * SR); k = np.linspace(0, 1, f)[:, None]; y[:f] = y[:f] * np.sqrt(k) + x[b:b + f] * np.sqrt(1 - k)
    print(f'{bpm:.2f} bpm, {bars} bars, {a / SR:.2f} -> {b / SR:.2f} s ({(b - a) / SR:.1f} s), match {q:.3f}, level swing {sp:.1f} dB'); return y
for name, want in (('music-base', 112), ('music-bonus', 152)):
    y = loop(load(f'{G}source/audio/{name.replace("music","song")}.mp3'), want); y *= 10 ** ((loudest(load(f'games/cauldron-queen/assets/audio/{name}.mp3')) - loudest(y)) / 20); y = np.tanh(y / .9) * .9 if np.abs(y).max() > .89 else y
    for ext, codec in (('mp3', ['-c:a', 'libmp3lame', '-b:a', '160k']), ('webm', ['-c:a', 'libopus', '-b:a', '112k'])):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *codec, f'{OUT}/{name}.{ext}'], input=y.astype(np.float32).tobytes(), check=True)
    # for listening: the loop, then its first 12 seconds again, so the join can be heard
    if len(sys.argv) > 1: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', f'{OUT}/{name}-listen.mp3'], input=np.concatenate([y, y[:12 * SR]]).astype(np.float32).tobytes(), check=True)
