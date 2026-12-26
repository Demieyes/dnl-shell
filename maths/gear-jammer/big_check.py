"""What a 2x2 Big Rig is worth, by the published weights (Dylan, 25 Dec 2026: "a big multi should be around 30-50x and pay big"):
    python3 big_check.py <library/publish_files>"""
import csv, io, json, sys, zstandard
L = sys.argv[1]
def q(v, p):
    n = sum(w for w, _ in v); a = 0
    for w, x in sorted(v, key=lambda t: t[1]):
        a += w
        if a >= n * p: return x
    return 0
for m, c in dict(base=1, boost=3, attack=100, spins=1000, swarm=100, super=300, ultra=500).items():
    W = {int(i): (int(w), int(p) / 100) for i, w, p in csv.reader(open(f'{L}/lookUpTable_{m}_0.csv'))}; G = {0: [], 1: [], 2: []}; top = []
    for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(open(f'{L}/books_{m}.jsonl.zst', 'rb')), encoding='utf-8'):
        big = 0; at = 0
        if '"cells"' in line:
            b = json.loads(line)
            for e in b['events']:
                if e['type'] in ('rigs', 'hitch'): big = max(big, sum(len(r['cells']) == 4 for r in e['rigs'])); at = max([at] + [r.get('total', r.get('value', 0)) for r in e['rigs'] if len(r['cells']) == 4])
            i = b['id']
        else: i = json.loads(line)['id']
        G[big].append(W[i]); top += [(W[i][0], at)] if at else []
    n = sum(w for v in G.values() for w, _ in v)
    print(f'{m:7}', ' | '.join(f"{('none', 'one big', 'two big')[k]} 1 in {n / max(1, sum(w for w, _ in v)):.1f}: median {q(v, .5):.0f}x, pays the price back {sum(w for w, x in v if x >= c) / max(1, sum(w for w, _ in v)):.0%}" for k, v in G.items() if v), '| its number, median', q(top, .5))
