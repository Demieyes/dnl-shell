"""The faults Engine's community named in Captain Squawk (Discord, 29 Dec 2026: bush, REKT), measured for any game.
    python3 tools/check-crisp.py <game> [<game> ...]        exit 1 if any game has a FAIL

 1. Character clips as sharp as his still picture ("the character's animation looks pretty blurry"): fine detail in a
    frame of idle.webm against poster.png; under 88% fails.
 2. The frame's ornaments not cut by the edge of the frame picture ("this part doesn't look right": a corner badge cut flat).
 3. Every paying and special symbol has its own animation sheet ("the symbols on the reels feel a bit static").
 4. No symbol animation cut by the edge of its frame ("the parrot symbol animation is cut off").
 5. No lit box round a painted frame in the bonus (game.bonus.looks; "an extra frame appears outside the reels"). Since
    29 Dec 2026 the shell draws no box when the game says frameDye: false, and keeps the whole frame picture on a phone's
    screen (stateGame frameFit), so a corner ornament is never cut by the screen's edge.
And the two Dylan named in Wicker Husband the same day ("the husband has 0 animation while spinning", "symbols feel stiff"):
 6. The character moves while he rests, which is what he does while the reels turn: how far the part of him that moves
    most travels in idle.webm, as a share of his height. The games that passed review measure 4.9% to 7.9%; Wicker Husband's
    rest was the still end of a take, 1.5%. Under 3.5% fails. (What he does as a spin starts, game.character.spinBeats,
    is reported beside it.)
 7. Every symbol's animation moves the symbol, not just something on it: the share of its solid shape that is somewhere
    new at the busiest frame of its sheet. The games that passed measure 26% and up; the stiff ones here were 8% to 24%
    (a picture nudged a few pixels). Under 25% fails. A symbol that is meant to stay inside its outline says so in
    game.js with still: true on its clip, and is then only reported.
And the two that made Wicker Husband fail again (Dylan, 29 Dec 2026: "choppy and laggy and so many after images ... should never
have been submitted"). Measures 6 and 7 only asked whether things move; these ask whether they move cleanly:
 8. No double images in the character's clips. A clip must never fake an in-between by fading one picture over another: for a
    few frames he has two hats and two cups (Wicker Husband: 20 such frames in 5 clips, two of them played on every spin). A
    cross-fade leaves the parts only one of the two pictures covers at exactly its weight, so a frame is a double image when
    it has an area wider than an edge that is half see-through at one or two flat levels (0.88 or more of it; real soft
    edges, smoke and flame spread over every level: 0.30 to 0.72 in the games measured) and the clip's other frames have no
    such area. The games that passed review have none.
 9. Every clip starts and ends on the rest pose. The shell fades one clip in over the last, so a clip that begins or ends
    somewhere else shows two bodies for that moment. Measured as the shell places it (game.character.clipZoom, clipShift):
    the share of the two outlines that do not overlap, against the nearest frame of the rest clip. The games that passed
    measure 0% to 3%; Wicker Husband's tease 46%. Over 8% fails.
Not measured here (looked at or heard by a person): reel and win animation, sound, symbol hierarchy, the board cut off.
Not measured anywhere yet: how smoothly a real phone draws the game (the test machine draws every game equally slowly)."""
import glob, json, os, re, shutil, subprocess, sys
import numpy as np
from PIL import Image

def travel(clip):
    """How far the part of the figure that moves most travels in a see-through clip, as a share of his height."""
    import cv2
    d = '/tmp/crisp-frames'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-c:v', 'libvpx-vp9', '-i', clip, '-vf', 'select=not(mod(n\\,3)),scale=180:-1', '-vsync', '0', f'{d}/%03d.png'])
    fs = [np.asarray(Image.open(f).convert('RGBA')) for f in sorted(glob.glob(d + '/*.png'))]
    if len(fs) < 3: return None
    grey = lambda f: (f[..., :3].mean(-1) * (f[..., 3] / 255.0) + 90 * (1 - f[..., 3] / 255.0)).astype(np.uint8)
    fig = fs[0][..., 3] > 128; ys = np.where(fig.any(1))[0]
    if not len(ys): return None
    g0 = grey(fs[0]); best = 0.0
    for f in fs[1:]:
        fl = cv2.calcOpticalFlowFarneback(g0, grey(f), None, 0.5, 4, 19, 3, 5, 1.2, 0)
        best = max(best, float(np.percentile(np.hypot(fl[..., 0], fl[..., 1])[fig], 95)))
    return best / max(1, ys.max() - ys.min())

def outline_move(sheet, cols):
    """The share of a symbol's solid shape that is somewhere new at the busiest frame of its sheet."""
    a = np.asarray(Image.open(sheet).convert('RGBA'))[..., 3] > 200; h, w = a.shape; c = w // cols
    if not c or w % cols: return None
    cells = [a[r * c:(r + 1) * c, k * c:(k + 1) * c] for r in range(h // c) for k in range(cols)]
    cells = [x for x in cells if x.mean() > 0.01]
    if len(cells) < 3: return None
    return max(float((x ^ cells[0]).sum() / max(1, cells[0].sum())) for x in cells[1:])

def clip_frames(path, w=360, h=640):
    """Every frame of a see-through clip, small: (frames, height, width, RGBA)."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', path, '-vf', f'scale={w}:{h}:flags=area', '-pix_fmt', 'rgba', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 4)

def double_images(frames):
    """The frames that are one picture faded over another (measure 8)."""
    import cv2
    rows = []
    for f in frames:
        a = f[..., 3]; core = cv2.erode(((a > 40) & (a < 215)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0   # wider than an edge
        wide = core.sum() / max(1, (a > 40).sum()); v = a[core]; flat = 0.0
        if len(v) >= 30:
            hist = np.bincount(v.astype(int), minlength=256).astype(float); win = np.convolve(hist, np.ones(21), 'same'); p = int(win.argmax())
            rest = hist.copy(); rest[max(0, p - 14):p + 15] = 0
            flat = (win[p] + np.convolve(rest, np.ones(21), 'same').max()) / len(v)
        rows.append((wide, flat))
    usual = float(np.median([w for w, _ in rows])) if rows else 0.0
    return [i for i, (w, flat) in enumerate(rows) if flat >= 0.88 and w - usual >= 0.008]

def placed(f, zoom, shift):
    """A clip's frame where the shell draws it: scaled about the bottom middle, then moved along (Character.svelte zoomClip)."""
    import cv2
    if not zoom and not shift: return f
    h, w = f.shape[:2]; z = zoom or 1.0
    return cv2.warpAffine(f, np.float32([[z, 0, (1 - z) * w / 2 + (shift or 0) * w], [0, z, (1 - z) * h]]), (w, h), flags=cv2.INTER_LINEAR, borderValue=0)

def apart(a, b):
    """The share of two figures' outlines that do not overlap."""
    A, B = a[..., 3] > 128, b[..., 3] > 128
    return float((A ^ B).sum() / max(1, (A | B).sum()))

def detail(im):
    a = np.asarray(im)[..., 3] > 128
    g = np.asarray(Image.alpha_composite(Image.new('RGBA', im.size, (40, 40, 40, 255)), im).convert('L')).astype(np.float32)
    lap = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    m = a[1:-1, 1:-1]
    return float(np.abs(lap[m]).mean()) if m.sum() > 100 else 0.0

def check(game):
    base = f'games/{game}/'; cfg = open(base + 'game.js').read(); rows = []
    # 1 sharpness
    clip, poster = base + 'assets/character/idle.webm', base + 'assets/character/poster.png'
    if os.path.exists(clip) and os.path.exists(poster):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-c:v', 'libvpx-vp9', '-ss', '1', '-i', clip, '-frames:v', '1', '/tmp/crisp.png'])
        f = Image.open('/tmp/crisp.png').convert('RGBA'); p = Image.open(poster).convert('RGBA').resize(f.size, Image.LANCZOS)
        r = detail(f) / max(detail(p), 1e-6)
        rows.append(('FAIL' if r < 0.88 else 'ok', f'character clip keeps {r:.0%} of the still picture\'s detail ({f.width}x{f.height})'))
    else:
        rows.append(('note', 'no idle.webm with a poster to compare (another kind of character)'))
    # 2 frame ornaments cut by the picture's edge (a plain bar along a whole edge is not a cut)
    f = base + 'assets/frame/reels.png'
    if os.path.exists(f):
        a = np.asarray(Image.open(f).convert('RGBA'))[..., 3] > 60
        cut = {k: v for k, v in {'top': a[0].mean(), 'bottom': a[-1].mean(), 'left': a[:, 0].mean(), 'right': a[:, -1].mean()}.items() if 0.01 < v < 0.9}
        rows.append(('FAIL' if cut else 'ok', 'frame art cut by the picture edge: ' + (', '.join(f'{k} {v:.0%}' for k, v in cut.items()) if cut else 'none')))
    # 3 and 4 symbol sheets
    names = sorted(os.path.basename(p)[:-4] for p in glob.glob(base + 'assets/symbols/*.png') if '.' not in os.path.basename(p)[:-4])
    try:  # only the symbols that land on the reels (the maths' own list): not a feature's card pictures kept beside them
        listed = json.load(open(base + 'math/config_fe.json'))['symbols']
        on_reels = set()
        for x in (listed if isinstance(listed, list) else [listed]):
            on_reels |= set(x) if isinstance(x, dict) else {x}
        names = [n for n in names if n in on_reels] or names
    except Exception:
        pass
    # 5 the dice at rest and as they land (Dylan, 29 Dec 2026, Dice Yard: "None of the dice have idle animations and all of the spin landing animations are dull or non existent")
    if "studio: 'dice-studios'" in cfg:
        landing = re.search(r"landing: \{([^}]*)\}", cfg); lands = set(re.findall(r"(\w+):", landing.group(1))) if landing else set()
        idles = {os.path.basename(p)[:-6] for p in glob.glob(base + 'assets/symbols/live/*2.webp')} if 'liveIdle: true' in cfg else set()
        # a tumbling board: each symbol's own big movement in code (game.idle, a kind nobody else has) and its filmed clip as a glance between spins
        if "kind: 'tumble'" in cfg and 'livingBoard: true' in cfg:
            m = re.search(r"^\tidle: \{([^}]*)\}", cfg, re.M); kinds = dict(re.findall(r"(\w+): '(\w+)'", m.group(1))) if m else {}
            big = set('strut boil munch sprout laugh hatch rage sob woozy swagger startle'.split()); idles |= {n for n, k in kinds.items() if k in big and list(kinds.values()).count(k) == 1 and os.path.exists(base + f'assets/symbols/live/{n}.webp')}
        # (a live rig carries both inside it: its clips `land` and `pass`)
        for n in [os.path.basename(p)[:-5] for p in glob.glob(base + 'assets/rigs/*.l2db')]:
            b = open(base + f'assets/rigs/{n}.l2db', 'rb').read()
            if b'land' in b: lands.add(n)
            if b'pass' in b: idles.add(n)
        for what, have in (('a landing of its own', lands), ('an idle act of its own', idles)):
            short = [n for n in names if n not in have]; rows.append(('FAIL' if short else 'ok', f'every symbol has {what}: ' + (f'missing {short}' if short else f'{len(names)} of {len(names)}')))
    sheets = {os.path.basename(p).split('.')[0]: p for p in glob.glob(base + 'assets/symbols/live/*') if p.lower().endswith(('.webp', '.png'))}
    rigged = 'l2d' in cfg
    # (a live rig of its own is an animation too: assets/rigs/<id>.l2db; a wild that wears several faces has one each)
    rigs = {os.path.basename(p)[:-5] for p in glob.glob(base + 'assets/rigs/*.l2db')}
    missing = [n for n in names if n not in sheets and n not in rigs and n + '1' not in rigs]
    rows.append(('ok' if not missing or rigged else 'FAIL', f'symbols with their own animation: {len(names) - len(missing)} of {len(names)}' + (' (rigged set)' if rigged else '') + (f'; none for {", ".join(missing)}' if missing and not rigged else '')))
    m = re.search(r'liveSymbols:\s*\{[^\n]*?cols:\s*(\d+)', cfg); cols = int(m.group(1)) if m else 6
    cutoff = []
    for n, p in sorted(sheets.items()):
        a = np.asarray(Image.open(p).convert('RGBA'))[..., 3] > 60; h, w = a.shape; c = w // cols
        if not c or w % cols: continue
        cells = [a[r * c:(r + 1) * c, k * c:(k + 1) * c] for r in range(h // c) for k in range(cols)]
        cells = [x for x in cells if x.mean() > 0.01]
        bad = sum(np.concatenate([x[0], x[-1], x[:, 0], x[:, -1]]).mean() > 0.03 for x in cells)
        if cells and bad / len(cells) > 0.05: cutoff.append(f'{n} ({bad} of {len(cells)} frames)')
    rows.append(('FAIL' if cutoff else 'ok', 'symbol animation cut by its frame: ' + (', '.join(cutoff) if cutoff else 'none')))
    # 5 the dyed band in the bonus
    # (a plain box frame may be dyed and lit: the box is the frame. A painted frame with ornaments must say frameDye: false, and
    # the shell then washes the painted frame itself in the bonus's colour and draws nothing round it.)
    ornate = False
    if os.path.exists(f):
        a = np.asarray(Image.open(f).convert('RGBA'))[..., 3] > 60
        ornate = min(a[0].mean(), a[-1].mean(), a[:, 0].mean(), a[:, -1].mean()) < 0.9
    box = 'looks:' in cfg and 'frameDye: false' not in cfg and ornate
    rows.append(('FAIL' if box else 'ok', 'a lit box is drawn round a painted frame in the bonus: set frameDye: false' if box else 'no extra box round the frame in the bonus'))
    # 6 the character at rest (and so while the reels turn)
    if os.path.exists(clip):
        t = travel(clip)
        beats = re.search(r'spinBeats:\s*\[([^\]]*)\]', cfg)
        lost = [b for b in re.findall(r"'([^']+)'", beats.group(1)) if not os.path.exists(f'{base}assets/character/{b}.webm')] if beats else []
        doing = (f'; as a spin starts: {beats.group(1).strip()}' if beats else '; nothing of his own as a spin starts') + (f' (no clip for {", ".join(lost)})' if lost else '')
        if t is not None: rows.append(('FAIL' if t < 0.035 or lost else 'ok', f'character at rest travels {t:.1%} of his height (3.5% or more: he must not stand frozen while the reels turn)' + doing))
    # 7 symbols that move, not pictures being nudged
    stiff, held = [], []
    for n, p in sorted(sheets.items()):
        own = re.search(r"\b%s:\s*\{[^}]*\}" % re.escape(n), cfg[cfg.find('liveSymbols'):] if 'liveSymbols' in cfg else '')
        v = outline_move(p, cols)
        if v is None: continue
        if own and 'still: true' in own.group(0): held.append(f'{n} {v:.0%}')
        elif v < 0.25: stiff.append(f'{n} {v:.0%}')
    # 8 and 9 clean motion: no picture faded over another, and every clip begins and ends where he rests
    clips = sorted(glob.glob(base + 'assets/character/*.webm'))
    if os.path.exists(clip) and len(clips) > 1:
        try:
            got = json.loads(subprocess.run(['node', '-e', f"import('./{base}game.js').then(m=>console.log(JSON.stringify({{c:m.default.character??{{}},m:Object.keys(m.default.moves??{{}})}})))"], capture_output=True, text=True).stdout)
            ch, moves = got['c'], got['m']
        except Exception:
            ch, moves = {}, []
        zoom, shift = ch.get('clipZoom') or {}, ch.get('clipShift') or {}
        # the clips the shell fades in over his rest (Character.svelte REACTIONS, his extras, the game's moves); a clip made
        # for a card or an entrance is never drawn over the rest clip, so it has no pose to meet
        over_rest = {'win', 'bigwin', 'bonus', 'letdown', 'tease', 'smallwin', 'anticipate', *(ch.get('extras') or []), *moves}
        rest = [placed(f, zoom.get('idle'), shift.get('idle')) for f in clip_frames(clip)[::3]]
        doubled, off, frames_seen = [], [], 0
        for path in clips:
            n = os.path.basename(path)[:-5]; fr = clip_frames(path)
            if len(fr) < 3: continue
            frames_seen += len(fr); bad = double_images(fr)
            if bad: doubled.append(f'{n} ({len(bad)} frames: {", ".join(map(str, bad[:6]))}{"..." if len(bad) > 6 else ""})')
            if n in over_rest:
                a, b = (min(apart(placed(fr[k], zoom.get(n), shift.get(n)), r) for r in rest) for k in (0, -1))
                if max(a, b) > 0.08: off.append(f'{n} ({"starts %.0f%%" % (a * 100) if a > 0.08 else ""}{" and " if a > 0.08 and b > 0.08 else ""}{"ends %.0f%%" % (b * 100) if b > 0.08 else ""} off)')
        rows.append(('FAIL' if doubled else 'ok', f'double images in the character\'s clips (one picture faded over another): ' + (', '.join(doubled) if doubled else f'none in {len(clips)} clips, {frames_seen} frames')))
        rows.append(('FAIL' if off else 'ok', 'clips that do not start and end on the rest pose (two bodies as one fades into the other): ' + (', '.join(off) if off else 'none')))
    if sheets: rows.append(('FAIL' if stiff else 'ok', 'symbol animations that barely move the symbol (under 25% of its shape): ' + (', '.join(stiff) if stiff else 'none') + (f'; meant to stay in their outline: {", ".join(held)}' if held else '')))
    return rows

fail = False
for game in sys.argv[1:]:
    print(game)
    for state, text in check(game):
        fail |= state == 'FAIL'; print(f'  {state:4} {text}')
sys.exit(1 if fail else 0)
