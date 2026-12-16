#!/usr/bin/env python3
# DNL audio lab: the studio's sound pipeline, from a game's sound list to files the shell plays.
#
#   python3 -I tools/audio-lab/lab.py requirements <game>          the sound sheet for a game (what it needs, what it has)
#   python3 -I tools/audio-lab/lab.py check <file|dir> [--role R]   measure files against the DNL standard
#   python3 -I tools/audio-lab/lab.py process <in> <out.wav> --role R [--pitch S] [--speed X] [--loop] [--fade MS] [--gain DB]
#   python3 -I tools/audio-lab/lab.py vary <in> <outdir> --role R [--count N] [--spread S]
#   python3 -I tools/audio-lab/lab.py layer <out.wav> <in[@ms][:db]> ... --role R
#   python3 -I tools/audio-lab/lab.py sheet <file|dir> <out.png>    spectrogram + waveform sheet to look at
#   python3 -I tools/audio-lab/lab.py export <game> [--picks FILE] [--apply]
#
# Everything is ffmpeg + numpy, no outside service. The standard (loudness per role, lengths, variants) lives in
# events.json beside this file and in docs/SOUND-STANDARD.md. Never fix a file by loosening a check.
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SR = 48000
SPEC = json.load(open(os.path.join(HERE, 'events.json')))
ROLES = SPEC['roles']
EVENTS = {e['id']: e for e in SPEC['events']}
AUDIO_EXT = ('.wav', '.mp3', '.webm', '.ogg', '.flac', '.aiff', '.aif', '.m4a', '.opus')


# ---------- reading, writing, measuring ----------

def run(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode:
        raise SystemExit(f'ffmpeg failed: {" ".join(cmd[:6])}...\n{res.stderr[-800:]}')
    return res


def decode(path):
    """Any audio file as float32 stereo at 48 kHz."""
    res = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True)
    if res.returncode:
        raise SystemExit(f'cannot read {path}: {res.stderr.decode()[-300:]}')
    return np.frombuffer(res.stdout, dtype=np.float32).reshape(-1, 2).copy()


def write_wav(path, x):
    x = np.clip(x, -1, 1).astype(np.float32)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-',
                        '-c:a', 'pcm_s24le', path], input=x.tobytes(), capture_output=True)
    if p.returncode:
        raise SystemExit(p.stderr.decode()[-300:])


def probe_seconds(path):
    res = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True)
    try:
        return float(res.stdout.strip())
    except ValueError:
        return None


def loudness(path):
    """Integrated loudness, loudest 400 ms (momentary max) and true peak, from ffmpeg's EBU R128 meter."""
    # a sound shorter than the meter's 400 ms window is measured with silence after it, so it still gets a reading
    pad = 'apad=whole_dur=0.6,' if (probe_seconds(path) or 1) < 0.45 else ''
    res = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', pad + 'ebur128=peak=true:framelog=info',
                         '-f', 'null', '-'], capture_output=True, text=True)
    log = res.stderr
    moments = [float(m) for m in re.findall(r'\bM:\s*(-?\d+(?:\.\d+)?)', log)]
    summary = log[log.rfind('Summary:'):]
    i = re.search(r'I:\s*(-?\d+(?:\.\d+)?) LUFS', summary)
    tp = re.search(r'Peak:\s*(-?\d+(?:\.\d+)?|-inf) dBFS', summary)
    return {
        'integrated': float(i.group(1)) if i else None,
        'momentary': max(moments) if moments else None,
        'truePeak': float(tp.group(1)) if tp and tp.group(1) != '-inf' else -120.0,
    }


def db(v):
    return 20 * np.log10(max(float(v), 1e-9))


def measure(path):
    x = decode(path)
    mono = x.mean(axis=1)
    n = len(mono)
    out = {'file': os.path.relpath(path, REPO) if path.startswith(REPO) else path, 'seconds': round(n / SR, 3)}
    out.update(loudness(path))
    level = np.abs(mono)
    above = np.nonzero(level > 10 ** (-50 / 20))[0]
    out['startSilence'] = round(above[0] / SR, 3) if len(above) else out['seconds']
    out['endSilence'] = round((n - 1 - above[-1]) / SR, 3) if len(above) else out['seconds']
    out['clipped'] = int(np.sum(np.abs(x) >= 0.999))
    out['dc'] = round(float(np.abs(x.mean(axis=0)).max()), 4)
    # a loop's seam: the jump between the last and first samples, against the file's typical sample-to-sample step
    step = np.abs(np.diff(mono)).mean() + 1e-9
    out['seamJump'] = round(float(abs(mono[-1] - mono[0]) / step), 1) if n > 1 else 0
    # a hard start: the first 2 ms jump straight to a loud sample (a click)
    head = level[: int(SR * 0.002)]
    out['clickStart'] = bool(len(head) and head[0] > 0.05)
    out['stereoCorr'] = round(float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]), 2) if n > 10 and x[:, 0].std() > 0 and x[:, 1].std() > 0 else 1.0
    return out


def check(m, role, event=None):
    """Pass, warn or fail lines for one measured file against its role (and its event's length range)."""
    r = ROLES[role]
    notes = []
    level = m['integrated'] if r['measure'] == 'integrated' else m['momentary']
    if level is None or level < -69:
        level = m['momentary']
    if level is not None:
        off = level - r['target']
        kind = 'pass' if abs(off) <= r['tolerance'] else ('warn' if abs(off) <= r['tolerance'] * 2 else 'fail')
        notes.append((kind, f"loudness {level:.1f} ({r['measure']}), target {r['target']} ±{r['tolerance']}"))
    if m['truePeak'] > r['peak'] + 0.05:
        bad = m['truePeak'] > -0.3
        notes.append(('fail' if bad else 'warn', f"peak {m['truePeak']:.1f} dB over the {r['peak']} dB ceiling" + (' (will clip on some phones)' if bad else '')))
    if m['clipped']:
        notes.append(('fail', f"{m['clipped']} clipped samples"))
    if m['startSilence'] > r['maxStartSilence']:
        notes.append(('warn', f"{m['startSilence'] * 1000:.0f} ms of silence before it starts (feels late)"))
    if m['clickStart'] and not r['loop']:
        notes.append(('warn', 'starts on a hard edge (may click)'))
    if m['dc'] > 0.01:
        notes.append(('warn', f"DC offset {m['dc']}"))
    if r['loop']:
        notes.append(('pass' if m['seamJump'] < 8 else 'fail', f"loop seam jump {m['seamJump']} (under 8 loops cleanly)"))
    if event and event.get('dur') and event['dur'][1] > 0:
        lo, hi = event['dur']
        kind = 'pass' if lo * 0.8 <= m['seconds'] <= hi * 1.25 else 'warn'
        notes.append((kind, f"{m['seconds']:.2f} s long, {lo}-{hi} s expected"))
    if m['stereoCorr'] < -0.2:
        notes.append(('warn', f"left and right out of phase (corr {m['stereoCorr']}): thin on phone speakers"))
    return notes


def verdict(notes):
    kinds = {k for k, _ in notes}
    return 'fail' if 'fail' in kinds else 'warn' if 'warn' in kinds else 'pass'


# ---------- processing ----------

def trim(x, threshold_db=-50, keep_ms=3):
    level = np.abs(x).max(axis=1)
    above = np.nonzero(level > 10 ** (threshold_db / 20))[0]
    if not len(above):
        return x
    pad = int(SR * keep_ms / 1000)
    return x[max(0, above[0] - pad): min(len(x), above[-1] + pad * 10)]


def fades(x, in_ms=2, out_ms=30):
    x = x.copy()
    a = min(len(x) // 4, int(SR * in_ms / 1000))
    b = min(len(x) // 2, int(SR * out_ms / 1000))
    if a:
        x[:a] *= np.linspace(0, 1, a)[:, None]
    if b:
        x[-b:] *= np.linspace(1, 0, b)[:, None] ** 2
    return x


def resample(x, factor):
    """Plays faster/higher (factor > 1) or slower/lower, like a tape: pitch and speed together."""
    n = int(len(x) / factor)
    src = np.linspace(0, len(x) - 1, n)
    return np.stack([np.interp(src, np.arange(len(x)), x[:, c]) for c in range(2)], axis=1).astype(np.float32)


def tempo(path_in, path_out, speed):
    """Changes speed and keeps the pitch (ffmpeg atempo)."""
    chain = []
    s = speed
    while s > 2:
        chain.append('atempo=2.0'); s /= 2
    while s < 0.5:
        chain.append('atempo=0.5'); s /= 0.5
    chain.append(f'atempo={s:.4f}')
    run(['ffmpeg', '-v', 'error', '-y', '-i', path_in, '-af', ','.join(chain), '-ar', str(SR), '-ac', '2', path_out])


def make_loop(x, cross_ms=400):
    """Crossfades the end into the start so the file repeats with no seam."""
    n = min(int(SR * cross_ms / 1000), len(x) // 3)
    if n < 10:
        return x
    head, tail = x[:n], x[-n:]
    t = np.linspace(0, np.pi / 2, n)[:, None]
    body = x[:-n].copy()
    body[:n] = head * np.sin(t) + tail * np.cos(t)  # equal-power
    return body


def limit(x, ceiling_db):
    """A gentle look-ahead peak limiter (5 ms attack, 80 ms release) to the ceiling, then a safety clip."""
    ceil = 10 ** (ceiling_db / 20) * 0.98
    env = np.abs(x).max(axis=1)
    if env.max() <= ceil:
        return x
    gain = np.minimum(1.0, ceil / np.maximum(env, 1e-9))
    look = int(SR * 0.005)
    # hold the lowest gain over the look-ahead window, then smooth the recovery
    g = np.copy(gain)
    for k in range(1, look):
        g[:-k] = np.minimum(g[:-k], gain[k:])
    rel = np.exp(-1 / (SR * 0.08))
    out = np.empty_like(g)
    cur = 1.0
    for i, v in enumerate(g):
        cur = v if v < cur else v + (cur - v) * rel
        out[i] = cur
    return np.clip(x * out[:, None], -ceil, ceil)


def level_to(path_wav, role):
    """Measures, then sets the gain so the file sits at its role's loudness, limited under its peak ceiling."""
    r = ROLES[role]
    m = loudness(path_wav)
    level = m['integrated'] if r['measure'] == 'integrated' and m['integrated'] and m['integrated'] > -69 else m['momentary']
    x = decode(path_wav)
    if level is None:
        return x
    x = x * 10 ** ((r['target'] - level) / 20)
    return limit(x, r['peak'] - 0.3)


def process(src, dst, role, pitch=0.0, speed=1.0, loop=False, fade_ms=None, gain=0.0, keep_silence=False):
    with tempfile.TemporaryDirectory() as tmp:
        work = src
        if abs(speed - 1) > 1e-3:
            work = os.path.join(tmp, 'tempo.wav')
            tempo(src, work, speed)
        x = decode(work)
        if not keep_silence and not ROLES[role]['loop']:
            x = trim(x)
        if abs(pitch) > 1e-3:
            x = resample(x, 2 ** (pitch / 12))
        x = x - x.mean(axis=0)  # remove DC
        if loop or ROLES[role]['loop']:
            x = make_loop(x)
        else:
            x = fades(x, 2, fade_ms if fade_ms is not None else max(15, min(250, len(x) / SR * 1000 * 0.08)))
        mid = os.path.join(tmp, 'mid.wav')
        write_wav(mid, x)
        x = level_to(mid, role) * 10 ** (gain / 20)
        write_wav(dst, x)
    return dst


def vary(src, outdir, role, count=4, spread=1.0, seed=7):
    """Variants for a sound the game repeats: small pitch, speed and tone changes, matched in loudness."""
    rng = np.random.default_rng(seed)
    os.makedirs(outdir, exist_ok=True)
    base = os.path.splitext(os.path.basename(src))[0]
    made = []
    for i in range(count):
        pitch = float(rng.uniform(-1.2, 1.2) * spread)
        with tempfile.TemporaryDirectory() as tmp:
            x = trim(decode(src))
            x = resample(x, 2 ** (pitch / 12))
            # a small tone tilt: blend in a little of a smoothed (darker) or differenced (brighter) copy
            k = float(rng.uniform(-0.25, 0.25) * spread)
            smooth = np.copy(x)
            smooth[1:] = 0.5 * (x[1:] + x[:-1])
            x = x + k * (smooth - x) * -2 if k < 0 else x + k * (x - smooth) * 2
            mid = os.path.join(tmp, 'v.wav')
            write_wav(mid, fades(x, 2, 30))
            dst = os.path.join(outdir, f'{base}-var-{i + 1:02d}.wav')
            write_wav(dst, level_to(mid, role))
            made.append((dst, round(pitch, 2)))
    return made


def layer(dst, parts, role):
    """Mixes parts (path, offset ms, gain dB) into one file, then levels it to its role."""
    tracks = []
    for path, at, g in parts:
        x = decode(path) * 10 ** (g / 20)
        tracks.append(np.concatenate([np.zeros((int(SR * at / 1000), 2), np.float32), x]))
    n = max(len(t) for t in tracks)
    mix = np.zeros((n, 2), np.float32)
    for t in tracks:
        mix[: len(t)] += t
    with tempfile.TemporaryDirectory() as tmp:
        mid = os.path.join(tmp, 'mix.wav')
        write_wav(mid, mix / max(1.0, np.abs(mix).max()))
        write_wav(dst, level_to(mid, role))
    return dst


def encode(wav, base, music=False):
    """The two files the shell loads for each sound: .webm (Opus, gapless loops) and .mp3 (44.1 kHz)."""
    os.makedirs(os.path.dirname(base), exist_ok=True)
    run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libopus', '-b:a', '128k' if music else '96k', '-ar', '48000', base + '.webm'])
    run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libmp3lame', '-b:a', '192k' if music else '160k', '-ar', '44100', base + '.mp3'])
    return [base + '.webm', base + '.mp3']


# ---------- sheets ----------

def sheet(files, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    files = files[:24]
    rows = len(files)
    fig, axes = plt.subplots(rows, 2, figsize=(12, 1.6 * rows), squeeze=False, gridspec_kw={'width_ratios': [1, 2]})
    for ax, f in zip(axes, files):
        x = decode(f).mean(axis=1)
        t = np.arange(len(x)) / SR
        ax[0].plot(t, x, lw=0.4, color='#1d2bd8')
        ax[0].set_ylim(-1, 1)
        ax[0].set_title(os.path.basename(f), fontsize=8, loc='left')
        ax[0].tick_params(labelsize=6)
        ax[1].specgram(x + 1e-9, NFFT=1024, Fs=SR, noverlap=768, cmap='magma', vmin=-120)
        ax[1].set_ylim(0, 16000)
        ax[1].tick_params(labelsize=6)
    fig.tight_layout()
    fig.savefig(out, dpi=90)
    return out


# ---------- game side ----------

def game_config(game):
    """Reads games/<game>/game.js through node, so the sheet sees the same config the shell does."""
    path = os.path.join(REPO, 'games', game, 'game.js')
    if not os.path.exists(path):
        raise SystemExit(f'no game {game}')
    js = ("import(process.argv[1]).then(m=>{const g=m.default||m.game||m;"
          "process.stdout.write(JSON.stringify({name:g.name,board:g.board,audio:g.audio,features:Object.keys(g)}))})")
    res = subprocess.run(['node', '-e', js, path], capture_output=True, text=True, cwd=REPO)
    if res.returncode:
        return {'name': game, 'board': {}, 'audio': {}}
    return json.loads(res.stdout)


def shell_files(key, variants=1):
    """The file names (no extension) a shell key loads: 12 slots by fixed name, game.audio extras by our naming."""
    if not key.startswith('game.audio'):
        return ['audio/' + key.replace('.', '-')]
    k = key.split('.')[-1]
    if k == 'levels':
        return [f'audio/music-level-{i}' for i in range(variants)]
    if k == 'ambience':
        return ['audio/ambience']
    if variants > 1:
        return [f'audio/{k}-{i + 1}' for i in range(variants)]
    return [f'audio/{k}']


def requirements(game):
    cfg = game_config(game)
    kind = (cfg.get('board') or {}).get('kind', 'reels')
    applies = 'tumble' if kind == 'tumble' else 'reels'
    adir = os.path.join(REPO, 'games', game, 'assets')
    fx = ((cfg.get('audio') or {}).get('fx') or {})
    rows = []
    for e in SPEC['events']:
        if e['applies'] not in ('all', applies):
            continue
        have = []
        for key in e['shell']:
            if key.startswith('game.audio.fx.'):
                name = key.split('.')[-1]
                if name in fx:
                    have.append(f'{name} ({len(fx[name]) if isinstance(fx[name], list) else 1})')
            elif not key.startswith('game.audio'):
                base = os.path.join(adir, 'audio', key.replace('.', '-'))
                if os.path.exists(base + '.mp3') or os.path.exists(base + '.webm'):
                    have.append(key)
        status = 'have' if have else ('missing' if e['need'] == 'required' else 'not yet')
        rows.append({**e, 'have': have, 'status': status})
    out = {'game': game, 'name': cfg.get('name'), 'board': kind, 'events': rows}
    md = [f"# Sound sheet: {cfg.get('name') or game}", '',
          f"Board: {kind}. Built from tools/audio-lab/events.json against games/{game}. "
          'Required = the shell plays it; recommended = top slots have it; optional = only if the game has the feature.', '']
    for group in SPEC['groups']:
        part = [r for r in rows if r['group'] == group]
        if not part:
            continue
        md += [f'## {group}', '', '| event | need | have | role | length | variants | plugs into | notes |', '|---|---|---|---|---|---|---|---|']
        for r in part:
            plug = ', '.join(r['shell']) if r['shell'] else '(needs shell code)' if not r['wired'] else '-'
            length = f"{r['dur'][0]}-{r['dur'][1]} s" if r['dur'][1] else 'silent'
            md.append(f"| {r['name']} | {r['need']} | {'yes: ' + ', '.join(r['have']) if r['have'] else 'no'} | {r['role']} | {length} | "
                      f"{r['variants']}{' rising' if r.get('progressive') else ''} | {plug} | {r['when']} |")
        md.append('')
    return out, '\n'.join(md)


def fetch(src, tmp):
    """A pick's file: a local path as it is, or an https link downloaded first (Soundza, Freesound and other
    hosts must be allowed in the session's network settings)."""
    if not str(src).startswith('https://'):
        return src if os.path.isabs(src) else os.path.join(REPO, src)
    dst = os.path.join(tmp, 'dl-' + re.sub(r'[^A-Za-z0-9._-]', '_', src.split('?')[0].rsplit('/', 1)[-1])[-60:])
    res = subprocess.run(['curl', '-sSfL', '--max-time', '60', '-o', dst, src], capture_output=True, text=True)
    if res.returncode or not os.path.exists(dst) or os.path.getsize(dst) < 200:
        raise SystemExit(f'could not download {src.split("?")[0]} ({res.stderr.strip()[-120:] or "blocked"})')
    return dst


def export(game, picks_path, apply=False):
    """picks: {"event id": {"file": path, "source": ..., "license": ..., "url": ..., "author": ..., "pitch": 0,
    "speed": 1, "gain": 0, "variants": [paths]}}. Processes each to its role, writes .webm + .mp3 under the game's
    assets (with --apply) or out/<game>-audio/ (without), plus audio-manifest.json, SOUND-CREDITS.md, a zip."""
    picks = json.load(open(picks_path))
    stage = os.path.join(REPO, 'out', f'{game}-audio')
    shutil.rmtree(stage, ignore_errors=True)
    os.makedirs(stage)
    manifest = {'game': game, 'standard': 'tools/audio-lab/events.json v%d' % SPEC['version'], 'sounds': [], 'gameAudioFx': {}}
    credits = [f'# Sound credits: {game}', '', 'Every sound in this game, where it came from and under which licence.', '']
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        for eid, p in picks.items():
            e = EVENTS.get(eid)
            if not e:
                problems.append(f'unknown event {eid}'); continue
            if not p.get('license'):
                problems.append(f'{eid}: no licence recorded, not exported'); continue
            try:
                sources = [fetch(f, tmp) for f in [p['file']] + list(p.get('variants') or [])]
            except SystemExit as err:
                problems.append(f'{eid}: {err}'); continue
            keys = e['shell'] or []
            if not keys:
                problems.append(f"{eid}: the shell has no hook for it yet ({e['name']}); exported for later")
            key = keys[-1] if len(sources) > 1 and len(keys) > 1 else (keys[0] if keys else f"game.audio.fx.{eid.replace('.', '-')}")
            names = shell_files(key, len(sources))
            for i, (src, name) in enumerate(zip(sources, names)):
                wav = os.path.join(tmp, f'{eid}-{i}.wav')
                process(src, wav, e['role'], pitch=p.get('pitch', 0) + (p.get('steps', 0) * i if e.get('progressive') else 0),
                        speed=p.get('speed', 1), gain=p.get('gain', 0))
                m = measure(wav)
                notes = check(m, e['role'], e)
                files = encode(wav, os.path.join(stage, name), music=e['role'] == 'music')
                manifest['sounds'].append({'event': eid, 'shellKey': key, 'files': [os.path.relpath(f, stage) for f in files],
                                           'role': e['role'], 'seconds': m['seconds'], 'loudness': m['momentary'] if ROLES[e['role']]['measure'] == 'momentary' else m['integrated'],
                                           'truePeak': m['truePeak'], 'check': verdict(notes), 'notes': [n for _, n in notes if _ != 'pass'],
                                           'source': p.get('source'), 'license': p.get('license'), 'url': p.get('url'), 'author': p.get('author'),
                                           'ai': bool(p.get('ai'))})
            if key.startswith('game.audio.fx.'):
                manifest['gameAudioFx'][key.split('.')[-1]] = names if len(names) > 1 else names[0]
            credits.append(f"- **{e['name']}** ({eid}): {p.get('title') or os.path.basename(p['file'])} - {p.get('source', '?')}, "
                           f"{p.get('license')}{' (AI-generated)' if p.get('ai') else ''}{' - ' + p['url'] if p.get('url') else ''}")
    json.dump(manifest, open(os.path.join(stage, 'audio-manifest.json'), 'w'), indent=1)
    open(os.path.join(stage, 'SOUND-CREDITS.md'), 'w').write('\n'.join(credits) + '\n')
    zpath = os.path.join(REPO, 'out', f'{game}-audio.zip')
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, fs in os.walk(stage):
            for f in fs:
                z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), stage))
    if apply:
        dst = os.path.join(REPO, 'games', game, 'assets')
        for root, _, fs in os.walk(stage):
            for f in fs:
                if f.endswith(('.webm', '.mp3')):
                    rel = os.path.relpath(os.path.join(root, f), stage)
                    os.makedirs(os.path.dirname(os.path.join(dst, rel)), exist_ok=True)
                    shutil.copy2(os.path.join(root, f), os.path.join(dst, rel))
        shutil.copy2(os.path.join(stage, 'SOUND-CREDITS.md'), os.path.join(REPO, 'games', game, 'source', 'SOUND-CREDITS.md'))
    return manifest, problems, zpath


# ---------- command line ----------

def files_in(path):
    if os.path.isdir(path):
        return sorted(os.path.join(path, f) for f in os.listdir(path) if f.lower().endswith(AUDIO_EXT))
    return [path]


def guess_role(path):
    name = os.path.basename(path).lower()
    for key, role in [('music', 'music'), ('wildland', 'impact'), ('bonusland', 'bonus'), ('bonustrigger', 'impact'), ('countup', 'tick'), ('ambience', 'ambience'), ('stinger', 'stinger'), ('reelstop', 'land'), ('land', 'land'),
                      ('bonusland', 'bonus'), ('scatter', 'bonus'), ('click', 'ui'), ('confirm', 'ui'), ('tick', 'tick'), ('count', 'tick'),
                      ('transition', 'whoosh'), ('drop', 'whoosh'), ('anticipation', 'build'), ('win', 'win'), ('pop', 'impact')]:
        if key in name:
            return role
    return 'impact'


def main():
    ap = argparse.ArgumentParser(description='DNL audio lab')
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('requirements'); a.add_argument('game'); a.add_argument('--out')
    a = sub.add_parser('check'); a.add_argument('path'); a.add_argument('--role'); a.add_argument('--json', action='store_true')
    a = sub.add_parser('process'); a.add_argument('src'); a.add_argument('dst'); a.add_argument('--role', required=True)
    a.add_argument('--pitch', type=float, default=0); a.add_argument('--speed', type=float, default=1); a.add_argument('--loop', action='store_true')
    a.add_argument('--fade', type=float); a.add_argument('--gain', type=float, default=0); a.add_argument('--keep-silence', action='store_true')
    a = sub.add_parser('vary'); a.add_argument('src'); a.add_argument('outdir'); a.add_argument('--role', required=True)
    a.add_argument('--count', type=int, default=4); a.add_argument('--spread', type=float, default=1.0)
    a = sub.add_parser('layer'); a.add_argument('dst'); a.add_argument('parts', nargs='+'); a.add_argument('--role', required=True)
    a = sub.add_parser('sheet'); a.add_argument('path'); a.add_argument('out')
    a = sub.add_parser('export'); a.add_argument('game'); a.add_argument('--picks'); a.add_argument('--apply', action='store_true')
    args = ap.parse_args()

    if args.cmd == 'requirements':
        data, md = requirements(args.game)
        out = args.out or os.path.join(REPO, 'games', args.game, 'source', 'SOUND-SHEET')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out + '.md', 'w').write(md)
        json.dump(data, open(out + '.json', 'w'), indent=1)
        need = [r for r in data['events'] if r['status'] == 'missing']
        print(f"{len(data['events'])} events for a {data['board']} game; {sum(r['status'] == 'have' for r in data['events'])} covered, "
              f"{len(need)} required missing. Wrote {os.path.relpath(out, REPO)}.md/.json")
    elif args.cmd == 'check':
        results = []
        for f in files_in(args.path):
            role = args.role or guess_role(f)
            m = measure(f)
            notes = check(m, role)
            results.append({**m, 'role': role, 'check': verdict(notes), 'notes': notes})
            if not args.json:
                print(f"{verdict(notes).upper():5} {os.path.basename(f):32} {role:8} {m['seconds']:6.2f}s  "
                      f"M {m['momentary'] if m['momentary'] is not None else float('nan'):6.1f}  I {m['integrated'] if m['integrated'] is not None else float('nan'):6.1f}  TP {m['truePeak']:5.1f}")
                for kind, text in notes:
                    if kind != 'pass':
                        print(f'        {kind}: {text}')
        if args.json:
            print(json.dumps(results, indent=1))
    elif args.cmd == 'process':
        process(args.src, args.dst, args.role, args.pitch, args.speed, args.loop, args.fade, args.gain, args.keep_silence)
        m = measure(args.dst)
        notes = check(m, args.role)
        print(f"{verdict(notes)}: {args.dst} {m['seconds']}s M {m['momentary']} I {m['integrated']} TP {m['truePeak']}")
    elif args.cmd == 'vary':
        for path, pitch in vary(args.src, args.outdir, args.role, args.count, args.spread):
            print(f'{path}  pitch {pitch:+} st')
    elif args.cmd == 'layer':
        parts = []
        for spec in args.parts:
            m = re.match(r'^(.*?)(?:@(-?\d+(?:\.\d+)?))?(?::(-?\d+(?:\.\d+)?))?$', spec)
            parts.append((m.group(1), float(m.group(2) or 0), float(m.group(3) or 0)))
        layer(args.dst, parts, args.role)
        print(args.dst)
    elif args.cmd == 'sheet':
        print(sheet(files_in(args.path), args.out))
    elif args.cmd == 'export':
        picks = args.picks or os.path.join(REPO, 'games', args.game, 'source', 'audio-picks.json')
        manifest, problems, zpath = export(args.game, picks, args.apply)
        bad = [s for s in manifest['sounds'] if s['check'] == 'fail']
        print(f"{len(manifest['sounds'])} files, {len(bad)} failing checks. Zip: {os.path.relpath(zpath, REPO)}"
              f"{' (copied into the game)' if args.apply else ''}")
        for p in problems:
            print('  note:', p)
        for s in bad:
            print('  FAIL', s['event'], s['notes'])


if __name__ == '__main__':
    main()
