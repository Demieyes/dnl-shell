"""Plays every published round the way the shell does (drops, specials, hitches) and checks each win, load and clear against that board:
    python3 replay_check.py <library/publish_files> [rounds a mode]"""
import io, json, sys, zstandard
L, N = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
tot = err = rounds = 0
for m in ('base', 'boost', 'attack', 'swarm'):
    for k, line in enumerate(io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(open(f'{L}/books_{m}.jsonl.zst', 'rb')), encoding='utf-8')):
        if k >= N: break
        rounds += 1; B = pad = None; num = 0; free = False
        for e in json.loads(line)['events']:
            t = e['type']; at = lambda p: B[p['reel']][p['row'] - 1]
            if t == 'reveal':
                B = [[(s['name'], s.get('multiplier')) for s in c[1:6]] for c in e['board']]; pad = [(c[0]['name'], c[0].get('multiplier')) for c in e['board']]; free = e['gameType'] == 'freegame'
                R = [s for c in B for s in c if s[0] == 'R']; err += len(R) not in (0, 1, 4) or (free and not R) or (free and any(s[0] == 'S' for c in B for s in c)); num = R[0][1] if R else 0; err += len(R) == 4 and num < 20
            elif t == 'fullLoad':
                for p in e['positions']: B[p['reel']][p['row'] - 1] = (e['symbol'], None)
            elif t == 'towHook':
                for p in e['positions']: B[p['reel']][p['row'] - 1] = ('W', p['value'])
            elif t == 'hitch':
                err += e['start'] != num or e['total'] != (num + sum(p['value'] for p in e['loads'])) * (2 if e['nitro'] else 1) or any(at(p)[0] != 'R' for p in e['rig']); num = e['total']
                for p in e['loads']: err += at(p) != ('W', p['value']); B[p['reel']][p['row'] - 1] = ('P', None)
            elif t == 'winInfo':
                loads = sum(s[1] for c in B for s in c if s[0] == 'W'); mult = num or max(1, loads)
                for w in e['wins']: tot += 1; err += any(at(p)[0] not in (w['symbol'], 'W', 'P', 'R') for p in w['positions']) or w['meta']['globalMult'] != mult
            elif t == 'tumbleBoard':
                gone = {(p['reel'], p['row'] - 1) for p in e['explodingSymbols']}; err += any(B[r][i][0] == 'R' for r, i in gone)
                for r in range(6):
                    keep = [s for i, s in enumerate(B[r]) if (r, i) not in gone]; inc = [(s['name'], s.get('multiplier')) for s in e['newSymbols'][r]]
                    if inc: B[r] = inc[1:] + [pad[r]] + keep; pad[r] = inc[0]
                    else: B[r] = keep
                    err += len(B[r]) != 5
print(rounds, 'rounds,', tot, 'wins,', err, 'wrong'); sys.exit(err > 0)
