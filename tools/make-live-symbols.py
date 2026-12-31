"""Living symbols, the studio's repeatable way (as Goat of Valhalla): every symbol plays its own short animated win clip.

Two steps, both from the game folder's symbols:

  1. python3 tools/make-live-symbols.py frames <game-id>
     writes source/live/<ID>_first.png for every symbol: the symbol at 560 px centred on a 768 x 768 flat green
     square, or flat magenta for a symbol that is itself green (an emerald, a green rune: a green screen would key
     the symbol away; Goat's L5 needed the same), recorded in source/live/screens.json. Each one is the first frame of a short image-to-video clip (Layer: MiniMax H3 Max, 720 x 720, 5 s,
     first frame and last frame both this picture, a prompt for the symbol's own move, ending where it began).
     Save each clip as source/live/<ID>.mp4.

  2. python3 tools/make-live-symbols.py sheets <game-id>
     keys each clip off its green, trims the still tail, takes 36 frames and lays them out as one sheet
     (assets/symbols/live/<ID>.webp: 6 columns x 6 rows of 256 px; 160 was blurry on a big board, Dec 2026, as the shell reads them), and prints the
     game.js entry: liveSymbols: { frame: 256, cols: 6, scale: 768 / 560, clips: { ...: { frames: 36, ms } } }.

The shell (game/liveSymbols.ts) loads the sheets at start and plays each symbol's clip over its place when it wins.
"""
import json, os, subprocess, sys, tempfile
import cv2
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAME, COLS, ROWS, CANVAS, SYMBOL = 256, 6, 6, 768, 560


def frames(game):
    sym = os.path.join(ROOT, 'games', game, 'assets', 'symbols')
    out = os.path.join(ROOT, 'games', game, 'source', 'live')
    os.makedirs(out, exist_ok=True)
    ids = sorted(f[:-4] for f in os.listdir(sym) if f.endswith('.png') and len(f) <= 6)
    screens = {}
    for sid in ids:
        art = Image.open(os.path.join(sym, sid + '.png')).convert('RGBA')
        art = art.resize((SYMBOL, SYMBOL), Image.LANCZOS)
        px = np.asarray(art).astype(np.int16)
        solid = px[..., 3] > 128
        greenish = (px[..., 1] - np.maximum(px[..., 0], px[..., 2]) > 25) & solid
        screens[sid] = 'magenta' if greenish.sum() > 0.04 * solid.sum() else 'green'
        canvas = Image.new('RGBA', (CANVAS, CANVAS), (255, 0, 255, 255) if screens[sid] == 'magenta' else (0, 255, 0, 255))
        canvas.alpha_composite(art, ((CANVAS - SYMBOL) // 2, (CANVAS - SYMBOL) // 2))
        canvas.convert('RGB').save(os.path.join(out, sid + '_first.png'))
    json.dump(screens, open(os.path.join(out, 'screens.json'), 'w'), indent=1)
    print(' '.join(f'{i}({screens[i][0]})' for i in ids), '->', out, '(m = magenta screen: say "flat pure magenta" in its prompt)')


def key(rgb, screen='green', square=False):
    """The screen colour off (soft edge, spill removed), with a round fade at the border so a splash never shows a
    square. Green: green above red and blue; magenta: red and blue above green."""
    rgb = rgb.astype(np.int16)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    if screen == 'magenta':
        a = np.clip(255 - (np.minimum(r, b) - g - 30) * 4, 0, 255)
        spill = np.maximum(0, np.minimum(r, b) - g - 6)  # only what red and blue share over green: a red cap stays red
        r, b = r - spill, b - spill
    else:
        a = np.clip(255 - (g - np.maximum(r, b) - 30) * 4, 0, 255)
        # something green inside the symbol (the eyeball jar's green eye): closed in on all sides and not the screen's own green
        over = g - np.maximum(r, b)
        n, lab, st, _ = cv2.connectedComponentsWithStats((a < 250).astype(np.uint8))
        own = np.zeros(a.shape, bool)
        # screens.json 'green only': nothing in this symbol is green, so a green gap in its flames is always the screen
        for k in range(1, n if screen != 'green only' else 1):
            x, y, w_, h_, area = st[k]
            if area < 0.01 * a.size and x > 0 and y > 0 and x + w_ < a.shape[1] and y + h_ < a.shape[0]:
                m = lab == k
                if over[m].mean() < 120 and np.percentile(over[m], 90) < 170:
                    own |= m
        own = cv2.dilate(own.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        green, a = g.copy(), np.where(own, 255, a)
        g = np.minimum(g, np.maximum(r, b) + 8)
        # soft and blurred edges keep the screen's colour under that line and turn yellow-green: held lower there
        rim = np.asarray(Image.fromarray(((a < 245) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
        g = np.where(rim, np.minimum(g, (0.66 * r + 0.34 * b + 6).astype(np.int16)), g)
        g = np.where(own, green, g)
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    rr = np.hypot(xx - (w - 1) / 2, yy - (h - 1) / 2) / (w / 2)
    # screens.json "_square": true: a big move may use the picture's corners, only its very edge fades (God of Dice)
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / (0.03 * w) if square else (1.0 - rr) / 0.16
    a = (a * np.clip(edge, 0, 1)).astype(np.uint8)
    return np.dstack([r, g, b, a]).astype(np.uint8)


def sheets(game):
    src = os.path.join(ROOT, 'games', game, 'source', 'live')
    out = os.path.join(ROOT, 'games', game, 'assets', 'symbols', 'live')
    os.makedirs(out, exist_ok=True)
    clips = {}
    screens_path = os.path.join(src, 'screens.json')
    screens = json.load(open(screens_path)) if os.path.exists(screens_path) else {}
    for f in sorted(os.listdir(src)):
        if not f.endswith('.mp4') or f.startswith('intro'):
            continue
        sid = f[:-4]
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(src, f), '-vf', 'fps=24,scale=512:512:flags=lanczos',
                            os.path.join(tmp, '%03d.png')], check=True)
            raw = [np.asarray(Image.open(os.path.join(tmp, p)).convert('RGB')) for p in sorted(os.listdir(tmp))]
        # skip an opening that does not match the symbol (a chest clip that starts closed): start on the first frame
        # within the first second that looks like the symbol as it rests on the reels
        ref_path = os.path.join(src, sid + '_first.png')
        if os.path.exists(ref_path):
            ref = np.asarray(Image.open(ref_path).convert('RGB').resize((512, 512), Image.LANCZOS), dtype=np.int16)
            d = [np.abs(fr.astype(np.int16) - ref).mean() for fr in raw[:24]]
            start = next(i for i, v in enumerate(d) if v <= min(d) + 3)
            raw = raw[start:]
            if start:
                print(sid, 'skips', start, 'opening frames')
        # source/live/cuts.json, {"H2": [[0.2, 3.2], [4.6, 4.8]]}: only these seconds of a clip (a stray puff or a slow
        # start is left out); join them where the pose is the same, a blend shows two of it
        cuts = json.load(open(os.path.join(src, 'cuts.json'))).get(sid) if os.path.exists(os.path.join(src, 'cuts.json')) else None
        if cuts:
            whole, raw = raw, []
            for x, y in cuts:
                part = whole[round(x * 24):round(y * 24) + 1]
                raw += part
        # trim the still tail: the clip ends a few frames after it last moves
        last = raw[-1].astype(np.int16)
        moving = [i for i, fr in enumerate(raw) if np.abs(fr.astype(np.int16) - last).mean() > 1.2]
        end = min(len(raw) - 1, (max(moving) if moving else len(raw) - 1) + 5)
        keep = raw[:end + 1]
        pick = [keep[round(i * (len(keep) - 1) / (COLS * ROWS - 1))] for i in range(COLS * ROWS)]
        sheet = Image.new('RGBA', (COLS * FRAME, ROWS * FRAME), (0, 0, 0, 0))
        for i, fr in enumerate(pick):
            cell = Image.fromarray(key(fr, screens.get(sid, 'green'), bool(screens.get('_square'))), 'RGBA').resize((FRAME, FRAME), Image.LANCZOS)
            sheet.paste(cell, ((i % COLS) * FRAME, (i // COLS) * FRAME))
        sheet.save(os.path.join(out, sid + '.webp'), quality=85, method=5)
        # played a little faster than filmed (as Goat's), at most 2 s
        clips[sid] = {'frames': COLS * ROWS, 'ms': int(min(2000, round(len(keep) / 24 * 1000 / 1.6)))}
        print(sid, len(raw), '->', len(keep), 'frames,', clips[sid]['ms'], 'ms')
    print('\nliveSymbols: { frame: %d, cols: %d, scale: 768 / 560, clips: %s },' % (FRAME, COLS, json.dumps(clips).replace('"', '')))


if __name__ == '__main__':
    {'frames': frames, 'sheets': sheets}[sys.argv[1]](sys.argv[2])
