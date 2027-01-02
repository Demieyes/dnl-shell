#!/usr/bin/env python3
"""Hard check for what Engine calls "Low quality assets": "heavy reliance on generic or AI art, standard fonts, emoji icons or gradient fills".
  python3 tools/check-art.py <id>          exit 1 on any FAIL; tools/package-release.mjs will not pack a game that fails
  python3 tools/check-art.py --bench       the numbers of every reviewed game

What the symbols are measured by (256 px copies), and how the reviewed games came out on 27 December 2026:
  tones   how many colours make up 90 % of a symbol:       passed 27 to 49      rejected 56 to 167
  flat    how much of it is plain, unshaded colour:         passed 0.11 to 0.21  rejected 0.00 to 0.09
Shiny, realistic, faceted or grainy art has many tones and nothing flat. Nine games is a small sample: a PASS here means the art is
of the kind that passes, not that the game will. Look at release/<id>/art-contact.jpg (symbols beside the character) as well."""
import json, re, subprocess, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]; TONES, FLAT, OUTLINE, NEAR = 50, .10, .80, 14
NAMES = 'H1 H2 H3 H4 L1 L2 L3 L4 L5'.split()
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\u2B50\u2B55\uFE0F]')

def measure(path):
    im = Image.open(path).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox()); im.thumbnail((240, 240), Image.LANCZOS)
    a = np.pad(np.asarray(im), ((4, 4), (4, 4), (0, 0))).astype(np.float32); al = (a[..., 3] > 200).astype(np.uint8); K = np.ones((3, 3), np.uint8)
    inside = cv2.erode(al, K, iterations=3) > 0; edge = (al > 0) & (cv2.erode(al, K, iterations=2) == 0); lab = cv2.cvtColor(a[..., :3] / 255, cv2.COLOR_RGB2LAB)
    mu = cv2.blur(lab, (7, 7)); sd = np.sqrt(np.maximum(cv2.blur(lab * lab, (7, 7)) - mu * mu, 0).sum(-1))
    q = (lab[inside] / [8, 10, 10]).round().astype(int); _, c = np.unique(q, axis=0, return_counts=True); c = np.sort(c)[::-1]
    return int((np.cumsum(c) / c.sum() < .9).sum() + 1), ((sd < 1.6) & inside).sum() / max(1, inside.sum()), (lab[edge][:, 0] < 35).mean()

def symbols(game):
    d = ROOT / 'games' / game / 'assets' / 'symbols'; return [(n, d / f'{n}.png') for n in NAMES if (d / f'{n}.png').exists()]

if '--bench' in sys.argv:
    for g in sorted(p.name for p in (ROOT / 'games').iterdir() if p.is_dir()):
        v = [measure(p) for _, p in symbols(g)]
        if v: t, f, o = np.mean(v, axis=0); print(f'{g:20} tones {t:4.0f}   flat {f:.2f}   outline {o:.2f}')
    sys.exit()
game = sys.argv[1]; G = ROOT / 'games' / game; A = G / 'assets'; src = (G / 'game.js').read_text(); bad = 0
def say(ok, text):
    global bad; bad += not ok; print('PASS ' if ok else 'FAIL ', text)

# 1 generic or AI look
v = {n: measure(p) for n, p in symbols(game)}; t, f, o = np.mean(list(v.values()), axis=0)
busy = ', '.join(f'{n} {x[0]}' for n, x in sorted(v.items(), key=lambda i: -i[1][0])[:3])
# (notes only since 28 Dec 2026: Captain Squawk met all three and still got "Low quality assets", so they do not tell what passes)
def note(ok, text): print('PASS ' if ok else 'NOTE ', text)
note(t <= TONES, f'symbols are drawn in few colours: {t:.0f} tones (at most {TONES}). Busiest: {busy}')
note(f >= FLAT, f'symbols have plain flat colour: {f:.2f} (at least {FLAT})')
note(o >= OUTLINE, f'symbols have a thick dark outline: {o:.2f} (at least {OUTLINE})')

# 2 standard fonts
sheet = A / 'ui' / 'digits.png'; cuts = re.search(r'^\tdigits: \{', src, re.M)
say(sheet.exists() and bool(cuts), 'win amounts are painted, not a font: ui/digits.png and `digits` in game.js (tools/make-digits.py)')

# 3 emoji: characters in the game's own text (shapes that look like emoji still need eyes: star eyes, hearts, white ghosts, smileys)
hits = sorted({m for m in EMOJI.findall(src)}); say(not hits, f'no emoji characters in game.js{": " + " ".join(hits) if hits else ""}')

# 4 gradient fills in the parts every player sees: only hard-edged stops, or a see-through end
soft = []
for name in ('FeatureDeck', 'PaintedNumber'):
    css = (ROOT / f'apps/shell/src/shell/{name}.svelte').read_text().split('<style>')[-1]
    for m in re.finditer(r'(?<!repeating-)linear-gradient\(((?:[^()]|\([^()]*\))*)\)', css):
        stops = [s.strip() for s in re.split(r',(?![^(]*\))', m[1])][1:]; hard = all(re.search(r'\d+%\s*$|^\S+.*\d\s+\d+%$|%\)?$', s) for s in stops)
        if not hard and 'transparent' not in m[1]: soft.append(f'{name}: {m[0][:70]}')
say(not soft, 'menu and numbers are in flat tones' + (': ' + '; '.join(soft) if soft else ''))
say(bool(list(A.glob('ui/deck-frame.*'))) or 'deck:' not in src, 'the bonus menu wears the game board\'s own frame (ui/deck-frame.webp)')

# 5 every copy shows the art of today: phone copies, and pictures made from the symbols
old = []
for p in sorted((A / 'mobile').rglob('*.png')) if (A / 'mobile').exists() else []:
    full = A / p.relative_to(A / 'mobile')
    if not full.exists(): old.append(p.name + ' (no full-size picture)'); continue
    x, y = (np.asarray(Image.open(q).convert('RGBA').resize((64, 64), Image.BOX)).astype(int) for q in (p, full)); x, y = x[..., :3] * x[..., 3:] // 255, y[..., :3] * y[..., 3:] // 255
    if abs(x - y).mean() > NEAR / 2: old.append(p.relative_to(A / 'mobile').as_posix())
say(not old, 'phone copies match the full-size art' + (f': run node tools/make-mobile.mjs {game}. Old: ' + ', '.join(old[:6]) if old else ''))
when = lambda p: int(subprocess.run(['git', 'log', '-1', '--format=%ct', '--', str(p)], cwd=ROOT, capture_output=True, text=True).stdout or 0) if not subprocess.run(['git', 'status', '--porcelain', '--', str(p)], cwd=ROOT, capture_output=True, text=True).stdout else 1 << 40
art = max(when(p) for _, p in symbols(game)); late = [q.name for q in [A / 'cards' / f'intro-{i}.mp4' for i in (1, 2)] + sorted((A / 'cards').glob('deck-*.jpg'))[:1] + list((A / 'ui').glob('buy-coin.*')) if q.exists() and when(q) < art]
print('PASS ' if not late else 'LOOK ', 'intro films, menu cards and buy coin are as new as the symbols' + (': older, check they do not show the old art: ' + ', '.join(late) if late else ''))

# 6 the Captain Squawk standard, for every game (Dylan, 28 Dec 2026: "all these changes to apply to all games ... going forward")
wipe = re.search(r"^\t(?:wipe: \{[^\n]*(?:flame|tide|doors|curtains):|road: \{|foam: true)", src, re.M) or (list((A / 'decor').glob('flyer*')) and 'flyers: false' not in src)
say(bool(wipe), 'the change from game to bonus is its own moving scene, not a plain fade (game.wipe or decor/flyer)')
say(bool(re.search(r"^\twipe: \{ curtains:", src, re.M)) or bool(re.search(r"^\tentrance: \{[^\n]*(?:hero:|move:|style: '(?:storm|sauce|bats|snowball|blaze|cut)')|^\troad: \{", src, re.M)), 'he makes an entrance of his own, he does not only slide in (game.entrance: hero, move or a themed style)')
# (Dylan, 1 Jan 2027: small movements and lighting in the background, in every game from now on; the games from before it are only told)
BEFORE = {'bad-ink', 'captain-squawk', 'cauldron-queen', 'dumpster-fire', 'full-service', 'gear-jammer', 'goat-of-valhalla', 'hot-mess', 'jade-dragon', 'sample-scatter', 'snowball-brawl', 'vampire-husband', 'wicker-husband', 'zombie-bride'}
moving = bool(re.search(r'^\tsceneLife: \{|^\troad: \{', src, re.M)) and (bool(list((A / 'backgrounds').glob('life*.png'))) or 'road: {' in src)
if moving or game not in BEFORE: say(moving, 'the background moves: clouds, leaves, water, lights (game.sceneLife; tools/make-scene-life.py, then tools/film-scene.mjs to look)')
else: print('LOOK ', 'the background hardly moves (an older game): tools/make-scene-life.py gives it clouds, leaves, water and lights')
say(bool(re.search(r'^\t\tlane: \[', src, re.M)) and bool(re.search(r'^\t\tduck: \{', src, re.M)), 'win and bonus sounds take turns over a lowered song (audio.lane, audio.duck; then tools/check-sound-overlap.mjs)')
def tune(p):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-t', '45', '-ac', '1', '-ar', '22050', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); n = 8192
    hz = np.fft.rfftfreq(n, 1 / 22050); k = (hz > 80) & (hz < 2000); note = (np.round(12 * np.log2(hz[k] / 440)) % 12).astype(int)
    c = np.array([np.bincount(note, np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n)))[k], 12) for i in range(0, len(x) - n, 4096)]); return c / (np.linalg.norm(c, axis=1, keepdims=True) + 1e-9)
songs = [next(iter(sorted((A / 'audio').glob(f'music-{k}.*'))), None) for k in ('base', 'bonus')]
if all(songs):
    a, b = map(tune, songs); n = min(len(a), len(b)); same = float((a[:n] * b[:n]).sum(1).mean()); say(same < .93, f'the bonus has its own song: {same:.2f} alike (under 0.93; the same tune is 0.98)')
else: say(False, 'the bonus has its own song: a music file is missing')
print('LOOK  the wild says WILD and the bonus symbol says what it gives, in raised lettering (tools/letters.py); the feature symbol is the star of the board')

# the picture to look at: the symbols beside the character, big and at board size
W = Image.new('RGB', (1500, 640), (34, 28, 48)); who = next((q for q in (A / 'character/poster.png', G / 'source/gator.png') if q.exists()), None); x = 10
if who: c = Image.open(who).convert('RGBA'); c = c.crop(c.getbbox()); c.thumbnail((420, 620)); W.paste(c, (10, 10), c); x = c.width + 40
for i, (n, p) in enumerate(symbols(game)):
    s = Image.open(p).convert('RGBA'); b = s.resize((190, 190), Image.LANCZOS); W.paste(b, (x + i % 5 * 200, 10 + i // 5 * 200), b); m = s.resize((60, 60), Image.LANCZOS); W.paste(m, (x + i * 70, 440), m)
out = ROOT / 'release' / game; out.mkdir(parents=True, exist_ok=True); W.save(out / 'art-contact.jpg', quality=90)
print('LOOK  symbols, character and scenery are shaded the same way: flat beside flat, painted beside painted (Engine names "mismatched art styles")')
print(f'LOOK  release/{game}/art-contact.jpg: one hand? readable at 60 px? anything a phone keyboard has (star eyes, hearts, ghosts, smileys)?')
print('ART PASS' if not bad else f'ART FAIL ({bad})'); sys.exit(1 if bad else 0)
