"""Snowball Brawl stingers: big win, bonus in, bonus out, max win. Same key, tempo and band as base.json (G major,
116 BPM, 4/4), built on the motif G B D, E D B. Mixes are taken from base.json's tracks.
Run after compose.py: <env python> scores/snowball_brawl_pack/stingers.py"""
import copy, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = json.load(open(os.path.join(HERE, 'base.json'), encoding='utf-8'))
MIX = {t['name']: t['mix'] for t in BASE['tracks']}
MOTIF = [(0, 0, 'G5', .5, .88), (0, .5, 'B5', .5, .84), (0, 1, 'D6', 1, .92), (0, 2, 'E6', .5, .88), (0, 2.5, 'D6', .5, .84), (0, 3, 'B5', 1, .88)]


def notes(ns, **kw):
    return dict({'type': 'notes', 'notes': [list(n) for n in ns]}, **kw)


def drums(**lanes):
    return {'type': 'drums', 'grid': 16, 'lanes': lanes}


def down(ns):
    """An octave lower: the trumpet sings the hook where a trumpet sings."""
    out = []
    for n in ns:
        p = n[2]; name = p.rstrip('0123456789')
        out.append(tuple(n[:2]) + (f'{name}{int(p[len(name):]) - 1}',) + tuple(n[3:]))
    return out


def hits(*h):
    return {'type': 'hits', 'hits': [list(x) for x in h]}


def tr(name, inst, sections, mixname=None, **kw):
    t = {'name': name, 'inst': inst, 'role': kw.pop('role', 'hook'), 'mix': copy.deepcopy(MIX[mixname or name]), 'sections': sections}
    t.update(kw)
    return t


def score(title, sections, form, tracks, tail=3.5, fade=1.8, max_s=10.0, lufs=-15.0):
    return {'title': title, 'tempo': 116, 'meter': 4, 'key': 'G major', 'loop': False, 'tail_s': tail, 'fade_s': fade,
            'max_s': max_s, 'start_beat': 0, 'sections': sections, 'form': form, 'groove': {'human_ms': 6, 'vel_sd': 0.04},
            'mix': copy.deepcopy(BASE['mix']), 'master': {'preset': 'warm', 'lufs': lufs, 'ceiling': -1.5}, 'tracks': tracks}


KICK = drums(hit='x...x...x...x...')
STOMP = drums(stomp='....x.......x...', clap='....o.......o...')
UP = [(0, 2, 'D5', .5, .72), (0, 2.5, 'E5', .5, .76), (0, 3, 'F#5', .5, .8), (0, 3.5, 'A5', .5, .84)]

# big win: a pickup climb, the motif, then up a step and a held high G with a big drum and a cymbal
bigwin = score('Snowball Brawl - big win', {'P': {'bars': 1, 'chords': ['D']}, 'H': {'bars': 2, 'chords': ['G', 'C D']},
                                            'E': {'bars': 1, 'chords': ['G']}}, ['P', 'H', 'E'], [
    tr('lead', 'trumpet', {'P': notes(down(UP)), 'H': notes(down(MOTIF + [(1, 0, 'C6', .5, .88), (1, .5, 'E6', .5, .9), (1, 1, 'G6', 1, .94), (1, 2, 'F#6', 1, .9), (1, 3, 'A6', 1, .94)])),
                          'E': notes(down([(0, 0, 'G6', 2, 1.0)]))}),
    tr('strings', 'violins', {'H': {'type': 'pad', 'range': ['D4', 'D5'], 'voices': 3, 'v': 0.7, 'overlap': 0.1},
                              'E': {'type': 'pad', 'range': ['D4', 'D5'], 'voices': 3, 'v': 0.8}}, role='harmony', release_s=1.6),
    tr('bass', 'tuba_stac', {'H': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', .9, .9], [2, '5', .9, .8]]},
                             'E': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 3, .95]], 'release_s': 1.5}}, role='foundation'),
    tr('kick', 'kick_acoustic', {'P': dict(KICK, cresc=[.5, 1.0]), 'H': KICK}, role='pulse'),
    tr('stomp', 'body', {'H': STOMP}, role='pulse'),
    tr('timpani', 'timpani', {'P': drums(low='x...x...x.x.x.x.'), 'E': hits([0, 0, 'low', 1.0])}, role='pulse'),
    tr('cymbal', 'cymbal', {'P': hits([0, 0, 'swell2', .6]), 'E': hits([0, 0, 'crash', .85])}, role='colour'),
], tail=4.0, max_s=10.0)

# bonus in: the motif with the bass drum, a climb that stops open on D (the base goes to the bonus layer)
intro = score('Snowball Brawl - bonus intro: ends open, into the bonus layer',
              {'A': {'bars': 2, 'chords': ['G', 'C']}, 'B': {'bars': 1, 'chords': ['D']}}, ['A', 'B'], [
    tr('lead', 'trumpet', {'A': notes(down(MOTIF + [(1, 0, 'C6', .5, .86), (1, .5, 'D6', .5, .88), (1, 1, 'E6', .5, .9), (1, 1.5, 'F#6', 1.5, .92)])),
                          'B': notes(down([(0, 0, 'A6', 3, .96)]))}),
    tr('horn', 'horn', {'A': notes([(0, 0, 'D4', 4, .7), (1, 0, 'E4', 4, .74)]), 'B': notes([(0, 0, 'F#4', 3, .8)], release_s=1.2)},
       role='counter', legato=True, expression=True),
    tr('bass', 'tuba_stac', {'A': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', .9, .88], [2, '5', .9, .78]]},
                             'B': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 3, .92]], 'release_s': 1.0}}, role='foundation'),
    tr('kick', 'kick_acoustic', {'A': KICK, 'B': hits([0, 0, 'hit', .95])}, role='pulse'),
    tr('stomp', 'body', {'A': STOMP}, role='pulse'),
    tr('timpani', 'timpani', {'A': drums(low='x.......x...x.x.'), 'B': hits([0, 0, 'low', .95])}, role='pulse'),
    tr('cymbal', 'cymbal', {'A': hits([1, 0, 'swell2', .6]), 'B': hits([0, 0, 'crash', .7])}, role='colour'),
], tail=3.0, max_s=8.0, lufs=-12.5)

# bonus out: the solo violin brings the tune home: C D, Bm Em, Am D, then G held
outro = score('Snowball Brawl - bonus outro',
              {'A': {'bars': 1, 'chords': ['C D']}, 'B': {'bars': 2, 'chords': ['Bm7 Em', 'Am7 D7']}, 'E': {'bars': 1, 'chords': ['G']}},
              ['A', 'B', 'E'], [
    tr('violin', 'violin', {'A': notes([(0, 0, 'E5', 2, .8), (0, 2, 'F#5', 2, .8)]),
                          'B': notes([(0, 0, 'D5', 1, .8), (0, 1, 'F#5', 1, .8), (0, 2, 'G5', 2, .82), (1, 0, 'C6', 1, .82), (1, 1, 'B5', 1, .8), (1, 2, 'A5', 2, .8)]),
                          'E': notes([(0, 0, 'G5', 4, .84)], release_s=1.8)}, legato=True, expression=True),
    tr('oompah', 'trombone_stac', {'*': {'type': 'comp', 'range': ['G3', 'G4'], 'voices': 3, 'rhythm': [[1, .45, .66], [3, .45, .66]]}}, role='harmony'),
    tr('bass', 'tuba_stac', {'A': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', .9, .8], [2, 'R', .9, .76]]},
                             'B': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', .9, .82], [2, 'R', .9, .78]]},
                             'E': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 3.5, .88]], 'release_s': 1.6}}, role='foundation'),
    tr('kick', 'kick_acoustic', {'A': dict(drums(hit='x.......x.......'), vel=0.7), 'B': dict(drums(hit='x.......x.......'), vel=0.7)}, role='pulse'),
    tr('cymbal', 'cymbal', {'E': hits([0, 0, 'soft', .7])}, role='colour'),
], tail=3.5, fade=2.0, max_s=11.0, lufs=-15.0)

# max win: a timpani roll pickup, the motif twice with horns underneath, a climb to the high G with a crash
maxwin = score('Snowball Brawl - max win',
               {'P': {'bars': 1, 'chords': ['D']}, 'H': {'bars': 4, 'chords': ['G', 'Em7', 'Cadd9', 'D']}, 'C': {'bars': 1, 'chords': ['Am7 D7']},
                'E': {'bars': 1, 'chords': ['G']}}, ['P', 'H', 'C', 'E'], [
    tr('lead', 'trumpet', {'P': notes(down(UP)), 'H': notes(down(MOTIF + [(1, 0, 'C6', .5, .84), (1, .5, 'B5', .5, .82), (1, 1, 'A5', 1, .86), (1, 2, 'G5', 1, .84), (1, 3, 'B5', 1, .86)]
                                                     + [(b + 2, bt, p, d, v) for b, bt, p, d, v in MOTIF] + [(3, 0, 'A5', 1, .88), (3, 1, 'D6', 1, .9), (3, 2, 'F#6', 2, .94)])),
                          'C': notes(down([(0, 0, 'E6', .5, .92), (0, .5, 'F#6', .5, .94), (0, 1, 'G6', 1, .96), (0, 2, 'A6', 2, .98)])),
                          'E': notes(down([(0, 0, 'G6', 3, 1.0)]))}),
    tr('horn', 'horn', {'H': notes([(0, 0, 'D4', 4, .72), (1, 0, 'E4', 4, .72), (2, 0, 'G4', 4, .76), (3, 0, 'F#4', 4, .8)]),
                        'C': notes([(0, 0, 'A4', 4, .84)]), 'E': notes([(0, 0, 'B4', 4, .9)], release_s=2.0)}, role='counter', legato=True, expression=True),
    tr('strings', 'violins', {'H': {'type': 'pad', 'range': ['D4', 'D5'], 'voices': 3, 'v': 0.7, 'overlap': 0.1},
                              'C': {'type': 'pad', 'range': ['D4', 'D5'], 'voices': 3, 'v': 0.8},
                              'E': {'type': 'pad', 'range': ['D4', 'D5'], 'voices': 3, 'v': 0.85}}, role='harmony', release_s=2.0),
    tr('bass', 'tuba_stac', {'H': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', .9, .9], [2, '5', .9, .8]]},
                             'C': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', .9, .92], [2, 'R', .9, .9]]},
                             'E': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 3.5, .96]], 'release_s': 2.0}}, role='foundation'),
    tr('kick', 'kick_acoustic', {'H': KICK, 'C': KICK}, role='pulse'),
    tr('stomp', 'body', {'H': STOMP, 'C': STOMP}, role='pulse'),
    tr('timpani', 'timpani', {'P': dict(drums(low='x...x...x.x.xxxx'), cresc=[.4, 1.0]), 'H': drums(low='x.......o.......'),
                              'C': drums(low='x...x...x.x.x.x.'), 'E': hits([0, 0, 'low', 1.0])}, role='pulse'),
    tr('cymbal', 'cymbal', {'P': hits([0, 0, 'swell2', .6]), 'H': hits([0, 0, 'crash', .7]), 'E': hits([0, 0, 'crash', .9])}, role='colour'),
], tail=4.5, fade=2.2, max_s=16.0, lufs=-14.5)

for name, s in [('stinger_bigwin', bigwin), ('stinger_bonus_intro', intro), ('stinger_bonus_outro', outro), ('stinger_maxwin', maxwin)]:
    json.dump(s, open(os.path.join(HERE, name + '.json'), 'w', encoding='utf-8'), indent=1)
    print(name, sum(v['bars'] for v in s['sections'].values()), 'bars')
