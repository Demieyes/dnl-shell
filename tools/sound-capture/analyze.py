# Measures every sound in an unpacked capture (from unpack.py) and how the game used it.
#   python3 -I analyze.py <unpacked dir>
# Writes analysis.json, summary.md and sheet.png (spectrograms of the most used sounds) into that folder.
# For each sound: length, loudness, peak, attack, tail, brightness, pitch (or "noise"), key and tempo
# for long ones; and from the log: how often it played, at what pitch steps, in which part of the round.
import json, os, sys
import numpy as np
import librosa

KEYS = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
CATEGORIES = [
    ('music', ['music', 'mus_', 'loop', 'theme', 'bgm', 'ambient', 'amb']),
    ('bigwin', ['bigwin', 'big_win', 'megawin', 'epic', 'mega', 'super', 'max']),
    ('bonus', ['scatter', 'bonus', 'fs_', 'freespin', 'trigger', 'anticip', 'tease']),
    ('win', ['win', 'payout', 'count', 'coin', 'rollup', 'tick']),
    ('land', ['land', 'stop', 'drop', 'hit', 'thud', 'reel']),
    ('tumble', ['tumble', 'cascade', 'explode', 'burst', 'pop', 'remove', 'fall']),
    ('multiplier', ['mult', 'multi', 'x2', 'boost']),
    ('ui', ['click', 'button', 'ui_', 'menu', 'open', 'close', 'bet', 'spin_btn', 'confirm']),
    ('voice', ['vo_', 'voice', 'speech', 'say', 'laugh']),
    ('transition', ['transition', 'whoosh', 'swoosh', 'intro', 'outro']),
]


def category(name):
    low = name.lower()
    for cat, words in CATEGORIES:
        if any(w in low for w in words):
            return cat
    return 'other'


def db(x):
    return float(20 * np.log10(max(x, 1e-9)))


def measure(y, sr):
    out = {}
    peak = float(np.abs(y).max()) if len(y) else 0.0
    out['peak_db'] = round(db(peak), 1)
    out['rms_db'] = round(db(float(np.sqrt(np.mean(y ** 2))) if len(y) else 0), 1)
    env = librosa.feature.rms(y=y, frame_length=512, hop_length=128)[0] if len(y) > 512 else np.array([peak])
    hop_ms = 128 / sr * 1000
    top = int(np.argmax(env))
    out['attack_ms'] = round(top * hop_ms)
    above = np.where(env[top:] > env[top] * 0.01)[0]  # -40 dB under the peak
    out['tail_ms'] = round((above[-1] if len(above) else 0) * hop_ms)
    if len(y) > 2048:
        out['brightness_hz'] = round(float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))))
        try:
            f0, voiced, _ = librosa.pyin(y[: sr * 6], fmin=60, fmax=2000, sr=sr, frame_length=2048)
            share = float(np.mean(voiced)) if len(voiced) else 0
            if share > 0.3:
                hz = float(np.nanmedian(f0[voiced]))
                out['pitch_hz'] = round(hz, 1)
                out['note'] = librosa.hz_to_note(hz)
            else:
                out['note'] = 'noise'
            out['tonal_share'] = round(share, 2)
        except Exception:
            pass
    if len(y) > sr * 6:
        chroma = librosa.feature.chroma_cqt(y=y, sr=sr).mean(axis=1)
        best = max(((np.corrcoef(np.roll(prof, k), chroma)[0, 1], f'{KEYS[k]} {mode}')
                    for k in range(12) for prof, mode in ((MAJOR, 'major'), (MINOR, 'minor'))))
        out['key'] = best[1]
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        out['tempo_bpm'] = round(float(np.atleast_1d(tempo)[0]))
    return out


def phase_of(at, marks):
    label = 'start'
    for m in marks:
        if m['at'] <= at:
            label = m['label']
    return label


def main(folder):
    log = json.load(open(os.path.join(folder, 'log.json')))
    marks = log.get('marks', [])
    usage = {}
    for p in log['plays']:
        if p.get('file') is None:
            continue
        u = usage.setdefault(p['file'], {'plays': 0, 'rates': set(), 'phases': set(), 'first_ms': p['at']})
        u['plays'] += 1
        u['rates'].add(p.get('rate', 1))
        u['phases'].add(phase_of(p['at'], marks))
    sounds = []
    for f in log['files']:
        if 'wav' not in f:
            continue
        y, sr = librosa.load(os.path.join(folder, f['wav']), sr=22050, mono=True)
        entry = {'id': f['id'], 'name': f['name'], 'seconds': f['seconds'], 'category': category(f['name'])}
        entry.update(measure(y, sr))
        u = usage.get(f['id'])
        entry['plays'] = u['plays'] if u else 0
        if u:
            entry['pitch_steps'] = sorted(u['rates'])
            entry['phases'] = sorted(u['phases'])
            entry['first_ms'] = u['first_ms']
        sounds.append(entry)
    json.dump({'page': log.get('page'), 'marks': marks, 'sounds': sounds}, open(os.path.join(folder, 'analysis.json'), 'w'), indent=1)

    # summary by category
    lines = [f"# Sound capture: {os.path.basename(os.path.abspath(folder))}", '',
             f"{len(sounds)} sounds loaded, {sum(s['plays'] for s in sounds)} plays seen.", '']
    for cat in [c for c, _ in CATEGORIES] + ['other']:
        group = [s for s in sounds if s['category'] == cat]
        if not group:
            continue
        used = [s for s in group if s['plays']]
        lines.append(f"## {cat} ({len(group)} sounds, {len(used)} heard)")
        lines.append('| sound | sec | plays | loud dB | attack ms | tail ms | bright Hz | note | key | bpm | pitch steps |')
        lines.append('|---|---|---|---|---|---|---|---|---|---|---|')
        for s in sorted(group, key=lambda s: -s['plays'])[:25]:
            lines.append(f"| {s['name']} | {s['seconds']} | {s['plays']} | {s.get('rms_db')} | {s.get('attack_ms')} | {s.get('tail_ms')} | {s.get('brightness_hz', '')} | {s.get('note', '')} | {s.get('key', '')} | {s.get('tempo_bpm', '')} | {' '.join(str(r) for r in s.get('pitch_steps', []))} |")
        lines.append('')
    open(os.path.join(folder, 'summary.md'), 'w').write('\n'.join(lines))

    # spectrogram sheet of the 24 most played short sounds
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    top = sorted([s for s in sounds if s['plays'] and s['seconds'] < 8], key=lambda s: -s['plays'])[:24]
    if top:
        cols = 6
        rows = (len(top) + cols - 1) // cols
        fig, axes = plt.subplots(rows, cols, figsize=(cols * 3, rows * 2.2))
        for ax in np.atleast_1d(axes).ravel():
            ax.axis('off')
        for ax, s in zip(np.atleast_1d(axes).ravel(), top):
            f = next(f for f in log['files'] if f['id'] == s['id'])
            y, sr = librosa.load(os.path.join(folder, f['wav']), sr=22050)
            S = librosa.amplitude_to_db(np.abs(librosa.stft(y, n_fft=1024, hop_length=128)), ref=np.max)
            ax.imshow(S, origin='lower', aspect='auto', cmap='magma', vmin=-70, vmax=0)
            ax.set_title(f"{s['name'][:22]} x{s['plays']} {s['seconds']}s", fontsize=7)
        plt.tight_layout()
        plt.savefig(os.path.join(folder, 'sheet.png'), dpi=80)
    print('analysed', len(sounds), 'sounds ->', folder)


if __name__ == '__main__':
    main(sys.argv[1])
