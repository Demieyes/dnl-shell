"""The sound track of a film made by tools/film-game.mjs with SOUND=<log.json>: every sound the game really played, from the game's own files, at its own
moment, speed and loudness (the song dips under a win as it does in the game).
  python3 tools/film-sound.py <game id> <log.json> <out.wav> [frames a second, 24]"""
import glob, json, subprocess, sys, numpy as np
SR = 48000
def load(game, name):
    f = [p for p in glob.glob(f'games/{game}/assets/audio/{name}.*')][0]
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def track(game, log, fps=24):
    d = json.load(open(log)); n = int(d['frames'] / fps * SR); out = np.zeros((n + SR, 2)); kept = {}
    for s in d['sounds']:
        if s['name'] == '?' or (s['from'] == 0 and not s['loop'] and s['name'] != 'sfx-confirm'): continue  # (what was ringing from before the film began)
        x = kept.setdefault(s['name'], load(game, s['name'])); a = int(s['from'] / fps * SR); long = len(out) - a if s['loop'] else min(int(len(x) / s['rate']), len(out) - a)
        t = np.arange(long) * s['rate']; t = t % (len(x) - 1) if s['loop'] else t; y = np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
        g = np.array(s['gains']); env = np.interp(np.arange(long) / SR * fps, np.arange(len(g)), g)
        cut = len(g) / fps * SR  # stopped early: a short fade where the game stopped it
        if s['from'] + len(g) < d['frames'] - 1 and cut < long: env *= np.clip((cut + SR * .04 - np.arange(long)) / (SR * .04), 0, 1)
        out[a:a + long] += y * env[:, None]
    return out[:n]
def save(x, path, peak=.89):
    k = np.abs(x).max(); x = x if k < peak else np.where(np.abs(x) > peak * .7, np.sign(x) * (peak * .7 + peak * .3 * np.tanh((np.abs(x) - peak * .7) / (peak * .3))), x)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=x.astype(np.float32).tobytes(), check=True)
if __name__ == '__main__': save(track(sys.argv[1], sys.argv[2], float(sys.argv[4]) if len(sys.argv) > 4 else 24), sys.argv[3]); print(sys.argv[3])
