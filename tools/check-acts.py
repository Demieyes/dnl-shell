"""Every filmed act is really shown, and the scene is alive. `python3 tools/check-acts.py <id>` (God of Dice, 31 Dec 2026: failed review with "Poor animations";
all its wins went the 'calm' way, which hid every symbol's film, and its background stood still)."""
import re, sys, os
g = sys.argv[1]; t = open(f'games/{g}/game.js').read(); bad = []
t = re.sub(r'(?m)^\s*//.*$', '', t)
calm = re.search(r'calmWin:\s*\{', t)
if 'liveSymbols:' in t and calm and re.search(r'strong:\s*\{', t[calm.start():calm.start() + 1500]) and 'acts: true' not in t[calm.start():calm.start() + 400]:
    bad.append('calmWin.strong without acts: no win ever plays a symbol\'s filmed act')
if 'sceneLife:' in t:
    bad += [f'sceneLife without backgrounds/{n}.png' for n in ('life', 'life.portrait') if not os.path.exists(f'games/{g}/assets/backgrounds/{n}.png')]
elif not re.search(r'\b(life|yard|farm|ambient):\s*(true|\{\s*[a-zA-Z])', t): bad.append('nothing in the scene moves (sceneLife, life, yard or ambient)')
print('\n'.join('FAIL ' + b for b in bad) or f'PASS {g}: filmed acts shown, the scene moves'); sys.exit(bool(bad))
