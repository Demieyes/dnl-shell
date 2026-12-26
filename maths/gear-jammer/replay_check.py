"""Plays every published round the way the shell does (drops, specials, hitches) and checks each win, load and clear against that board:
    python3 replay_check.py <library/publish_files> [rounds a mode]"""
import io, json, sys, zstandard
L, N = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
tot = err = rounds = 0; why = {}
def bad(test, name):
    global err
    if test: err += 1; why[name] = why.get(name, 0) + 1
for m in ('base', 'boost', 'attack', 'spins', 'swarm', 'super', 'ultra'):
    for k, line in enumerate(io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(open(f'{L}/books_{m}.jsonl.zst', 'rb')), encoding='utf-8')):
        if k >= N: break
        rounds += 1; B = pad = None; rigs = {}; free = False; carried = {}; tier = 0
        for e in json.loads(line)['events']:
            t = e['type']; at = lambda p: B[p['reel']][p['row'] - 1]
            if t == 'freeSpinTrigger': tier = min(6, len(e['positions'])); carried = None
            elif t == 'rigs':
                rigs = {r['id']: r['value'] for r in e['rigs']}; cells = {(p['reel'], p['row'] - 1) for r in e['rigs'] for p in r['cells']}
                bad(any(len(r['cells']) == 4 and r['value'] < (100 if m == 'spins' else 30) for r in e['rigs']), 'big too early')
            elif t == 'reveal':
                B = [[(s['name'], s.get('multiplier')) for s in c[1:6]] for c in e['board']]; pad = [(c[0]['name'], c[0].get('multiplier')) for c in e['board']]; free = e['gameType'] == 'freegame'
                on = {(r, w) for r, c in enumerate(B) for w, s in enumerate(c) if s[0] == 'R'}
                bad(on != (cells if rigs else set()), 'rig cells'); bad(free and any(s[0] == 'S' for c in B for s in c), 'bonus symbol in a bonus')
                if free:
                    bad(carried is None and len(rigs) < tier - 4, 'rigs promised'); bad(carried and any(rigs.get(i) != v for i, v in carried.items()), 'number not kept')
            elif t == 'fullLoad':
                for p in e['positions']: B[p['reel']][p['row'] - 1] = (e['symbol'], None)
            elif t == 'towHook':
                for p in e['positions']: B[p['reel']][p['row'] - 1] = ('W', p['value'])
            elif t == 'hitch':
                for p in e['loads']: bad(at(p) != ('W', p['value']), 'load'); B[p['reel']][p['row'] - 1] = ('P', None)
                for r in e['rigs']:
                    bad(r['start'] != rigs[r['id']] or r['total'] != (r['start'] + sum(p['value'] for p in e['loads'] if p['rig'] == r['id'])) * (2 if e['nitro'] else 1), 'sum'); rigs[r['id']] = r['total']
                    for p in r['cells']: bad(at(p)[0] == 'S', 'covers a bonus symbol'); B[p['reel']][p['row'] - 1] = ('R', r['total'])
            elif t == 'winInfo':
                mult = sum(rigs.values()) or max(1, sum(s[1] for c in B for s in c if s[0] == 'W'))
                for w in e['wins']:
                    tot += 1; bad(any(at(p)[0] not in (w['symbol'], 'W', 'P', 'R') for p in w['positions']), 'win cell'); bad(w['meta']['globalMult'] != mult, 'multiplier'); bad(len(w['positions']) < 8, 'short')
            elif t == 'tumbleBoard':
                gone = {(p['reel'], p['row'] - 1) for p in e['explodingSymbols']}; bad(any(B[r][i][0] == 'R' for r, i in gone), 'rig cleared')
                for r in range(6):
                    still = {i: s for i, s in enumerate(B[r]) if s[0] == 'R'}
                    keep = [s for i, s in enumerate(B[r]) if (r, i) not in gone and i not in still]; inc = [(s['name'], s.get('multiplier')) for s in e['newSymbols'][r]]
                    if inc: keep = inc[1:] + [pad[r]] + keep; pad[r] = inc[0]
                    bad(len(keep) + len(still) != 5, 'column')
                    B[r] = [still[i] if i in still else keep.pop(0) for i in range(5)] if len(keep) + len(still) == 5 else B[r]
            if t == 'freeSpinTrigger': rigs = {}
            elif free and t in ('hitch', 'reveal'): carried = dict(rigs)
            if t == 'reveal' and not free: pass
            if t == 'updateFreeSpin' and not carried: rigs = {}
            if t in ('setWin', 'setTotalWin') and not free: rigs = {}
print(rounds, 'rounds,', tot, 'wins,', err, 'wrong', why); sys.exit(err > 0)
