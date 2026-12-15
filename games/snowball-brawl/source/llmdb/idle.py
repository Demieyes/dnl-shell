"""Snowball Brawl idle / attract loop: base.json without the pulse instruments, softer, the tune kept (no bonus layer).
Run after compose.py: <env python> scores/snowball_brawl_pack/idle.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, 'base.json'), encoding='utf-8'))
keep = {'lead', 'violin', 'strings', 'oompah', 'bass'}
d['tracks'] = [t for t in d['tracks'] if t['name'] in keep and t.get('layer', 1) == 1]
for t in d['tracks']:
    if t['name'] in ('oompah', 'bass'):
        t['mix']['level'] -= 3
d['title'] = 'Snowball Brawl: idle loop (no drums or stomps, the tune kept)'
d['master'] = dict(d['master'], lufs=-17.0)
json.dump(d, open(os.path.join(HERE, 'idle.json'), 'w', encoding='utf-8'), indent=1)
print('idle.json:', len(d['tracks']), 'tracks')
