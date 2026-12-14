"""The harsh final review. Scores what can be measured against the top-10 benchmark, makes a contact
sheet of every captured moment, and writes release/<id>/REVIEW.md with the measured scores and the
looked-at categories still to grade (Claude grades those from the contact sheet next to the benchmark
notes; any category under 7/10 is a fail, and the game passes only with no fail and an average of 8+).
usage: python3 tools/review/score.py <id>     (after capture.mjs)"""
import json, statistics, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[2]
gid = sys.argv[1]
shots = root / 'tools' / 'review' / 'shots' / gid
bench = json.loads((root / 'tools' / 'review' / 'benchmark.json').read_text())
measure = lambda files: json.loads(subprocess.run(['python3', str(root / 'tools/review/measure.py'), *map(str, files)], capture_output=True, text=True, check=True).stdout)

idle = measure(sorted(shots.glob('idle-*.png')))
intro = measure(sorted(shots.glob('intro-*.png')))
mo, br = bench['idle_motion_pct'], bench['idle_brightness_pct']
q1 = lambda xs: statistics.quantiles(xs, n=4)[0]
def grade_motion(v):
    if v < min(mo): return 3, f'stiller than every top-10 game ({min(mo)}% is the stillest)'
    if v < q1(mo): return 6, f'in the bottom quarter of the top 10 (quarter line {q1(mo):.1f}%)'
    if v > max(mo): return 6, f'busier than every top-10 game ({max(mo)}% is the busiest); the board may not read'
    return 9, f'inside the top-10 range ({min(mo)}-{max(mo)}%, median {statistics.median(mo)}%)'
def grade_bright(v):
    if v < min(br): return 3, f'darker than every top-10 game ({min(br)}% is the darkest)'
    if v > max(br) + 10: return 6, 'much brighter than every top-10 game; may look washed out'
    return 9, f'inside the top-10 range ({min(br)}-{max(br)}%)'
errors = json.loads((shots / 'errors.json').read_text())
ship = subprocess.run(['node', str(root / 'tools/validate-assets.mjs'), gid, '--ship'], capture_output=True, text=True).stdout
measured = [
    ('Idle life (share of the screen moving)', *grade_motion(idle['motion_pct']), f"{idle['motion_pct']}%"),
    ('Brightness', *grade_bright(idle['brightness_pct']), f"{idle['brightness_pct']}%"),
    ('Errors in the browser console', 10 if not errors else 0, 'none' if not errors else '; '.join(errors[:3]), str(len(errors))),
    ('Assets complete and the right sizes', 10 if 'No problems' in ship else 0, 'validate-assets --ship', 'ok' if 'No problems' in ship else 'problems'),
]

# contact sheet: every captured frame in order, labelled
files = sorted(p for p in shots.glob('*.png'))
thumbs = []
for f in files:
    im = Image.open(f).convert('RGB'); im.thumbnail((420, 420))
    canvas = Image.new('RGB', (420, im.height + 22), (20, 20, 28)); canvas.paste(im, (0, 22))
    ImageDraw.Draw(canvas).text((6, 4), f.stem, fill=(255, 255, 255)); thumbs.append(canvas)
cols = 4; rows = (len(thumbs) + cols - 1) // cols; h = max(t.height for t in thumbs)
sheet = Image.new('RGB', (cols * 420, rows * h), (10, 10, 14))
for i, t in enumerate(thumbs): sheet.paste(t, ((i % cols) * 420, (i // cols) * h))
out = root / 'release' / gid; out.mkdir(parents=True, exist_ok=True)
sheet.save(out / 'review-contact.jpg', quality=82)

looked = ['First impression: intro (max win stated, real symbols, tap to continue)', 'Layout: logo, framed board, character grounded and clear of symbols, buy button',
          'Symbols: readable at phone size, one design per object, specials stand out', 'Spin and slow-spin tease', 'Wins: banners, count-up, feature focus (the rest dims)',
          'Bonus: buy menu, trigger, transition, bonus scene, end', 'Phone portrait', 'Theme committed everywhere (no leftovers from another game)']
md = [f'# Final review: {gid}', '', 'Judged against the 10 most-played Engine games on Stake (tools/review/benchmark.json).',
      'Any category under 7 is a fail. The game passes only with no fail and an average of 8 or more.', '',
      '## Measured', '', '| Category | Score | Value | Why |', '|---|---|---|---|']
md += [f'| {n} | {s}/10 | {v} | {w} |' for n, s, w, v in measured]
md += ['', '## Looked at (graded from review-contact.jpg next to the benchmark notes)', '', '| Category | Score | Why |', '|---|---|---|']
md += [f'| {n} | _/10 | |' for n in looked]
(out / 'REVIEW.md').write_text('\n'.join(md) + '\n')
print(json.dumps({'intro': intro, 'idle': idle, 'measured': [(n, s) for n, s, _, _ in measured], 'sheet': str(out / 'review-contact.jpg')}, indent=1))
