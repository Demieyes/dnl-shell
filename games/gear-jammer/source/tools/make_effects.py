"""The 17 sound effects Dylan picked (25 Dec 2026): ElevenLabs takes in source/audio/elevenlabs -> assets/audio.
Silence off the front, tail faded, each as loud as Cauldron Queen's sound in the same place.   python3 source/tools/make_effects.py"""
import os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, OUT, REF, SR = f'{HERE}/../audio/elevenlabs', f'{HERE}/../../assets/audio', f'{HERE}/../../../cauldron-queen/assets/audio', 44100
# file in the game: (take, the Cauldron Queen sound it is levelled to, dB on top)
SLOTS = {'sfx-reelstop': ('reelstop-b', 'sfx-reelstop', 0), 'sfx-wildland': ('wild-a', 'sfx-wildland', 0), 'sfx-bonusland': ('bonusland-a', 'sfx-bonusland', 0),
         'sfx-win': ('win-a', 'sfx-win', 0), 'sfx-bonustrigger': ('bonusstart-b', 'sfx-bonustrigger', 0), 'sfx-transition': ('scene-a', 'sfx-transition', 0),
         'stinger-bigwin': ('bigwin-a', 'stinger-bigwin', 0), 'stinger-maxwin': ('maxwin-a', 'stinger-maxwin', 0)}
FX = {'horn': ('horn-a', 'move-frogs', 0), 'chain': ('chain-a', 'move-frogs', -1), 'climb': ('climb-b', 'move-frogs', -5), 'grow': ('grow-b', 'move-boil', 1), 'nitro': ('nitro-a', 'move-boil', 0),
      'load': ('load-a', 'move-frogs', 0), 'tease': ('tease-a', 'tease', 0), 'laugh': ('laugh-a', 'cackle-a', 0), 'woo': ('woo-b', 'cackle-a', 0)}


def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def loudest(x, win=.4):
    n = min(len(x), int(win * SR)); p = np.concatenate([[0], np.cumsum((x ** 2).mean(1))])
    return 10 * np.log10((p[n:] - p[:-n]).max() / n + 1e-12)


def limit(x, top=.8):
    """peaks held under the top, smoothly"""
    a, w = np.abs(x).max(1), int(.004 * SR)
    k = np.lib.stride_tricks.sliding_window_view(np.pad(a, w, mode='edge'), 2 * w + 1).max(1)
    g = np.convolve(np.pad(np.minimum(1, top / np.maximum(k, 1e-9)), w, mode='edge'), np.ones(2 * w + 1) / (2 * w + 1), 'valid')
    return np.clip(x * g[:, None], -top, top)


def trim(x):
    e = np.abs(x).max(1); m = e.max(); on = max(0, int(np.argmax(e > m * .05)) - int(.004 * SR)); off = len(e) - int(np.argmax(e[::-1] > m * .012))
    y = x[on:off + int(.03 * SR)].copy(); r = min(len(y) // 3, int(.03 * SR)); y[-r:] *= np.linspace(1, 0, r)[:, None]; return y


for name, (take, like, db) in {**SLOTS, **FX}.items():
    x, want = trim(load(f'{SRC}/{take}.mp3')), loudest(load(f'{REF}/{like}.mp3')) + db
    for _ in range(3): x = limit(x * 10 ** ((want - loudest(x)) / 20))
    for ext, codec in (('mp3', ['-c:a', 'libmp3lame', '-b:a', '160k']), ('webm', ['-c:a', 'libopus', '-b:a', '112k'])):
        if ext == 'webm' and name in SLOTS: continue
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *codec, f'{OUT}/{name}.{ext}'], input=x.astype(np.float32).tobytes(), check=True)
    print(f'{name:17s} {len(x) / SR:4.2f} s  {loudest(x):6.1f} dB (wanted {want:.1f})  peak {np.abs(x).max():.2f}')
