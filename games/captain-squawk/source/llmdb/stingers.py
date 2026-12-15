"""Captain Squawk stingers: big win, bonus in, bonus out, max win. Same key, tempo and band as base.json (D dorian,
138 BPM, 3/4), built on the motif D F A, G A D'. Mixes are taken from base.json's tracks.

Run after compose.py: <env python> scores/captain_squawk_pack/stingers.py
"""
import copy, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = json.load(open(os.path.join(HERE, 'base.json'), encoding='utf-8'))
MIX = {t['name']: t['mix'] for t in BASE['tracks']}
MOTIF = [(0, 0, 'D5', 1, .9), (0, 1, 'F5', .5, .84), (0, 1.5, 'A5', 1, .92), (0, 2.5, 'G5', .5, .84)]


def at(ns, bar=0, octave=0):
    names = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']
    out = []
    for b, bt, p, d, v in ns:
        m = names.index(p[:-1]) + 12 * (int(p[-1]) + 1) + 12 * octave
        out.append([b + bar, bt, names[m % 12] + str(m // 12 - 1), d, v])
    return out


def notes(ns, **kw):
    return dict({'type': 'notes', 'notes': [list(n) for n in ns]}, **kw)


def drums(**lanes):
    return {'type': 'drums', 'grid': 12, 'lanes': lanes}


def tr(name, inst, sections, mixname=None, **kw):
    t = {'name': name, 'inst': inst, 'role': kw.pop('role', 'hook'), 'mix': copy.deepcopy(MIX[mixname or name]), 'sections': sections}
    t.update(kw)
    return t


def score(title, sections, form, tracks, tail=3.5, fade=1.8, max_s=10.0, lufs=-15.0):
    return {'title': title, 'tempo': 138, 'meter': 3, 'key': 'D dorian', 'loop': False, 'tail_s': tail, 'fade_s': fade,
            'max_s': max_s, 'start_beat': 0, 'sections': sections, 'form': form, 'groove': {'human_ms': 6, 'vel_sd': 0.04},
            'mix': copy.deepcopy(BASE['mix']), 'master': {'preset': 'warm', 'lufs': lufs, 'ceiling': -1.5}, 'tracks': tracks}


PUMP = [[0, .9, .75], [1, .45, .62], [2, .45, .62]]
ROLL = drums(low='x..o..x..o.o')

# big win: a pickup climb, the motif twice (the second an octave up), a held high D with a crash and the anvil
bigwin = score('Captain Squawk - big win', {'P': {'bars': 1, 'chords': ['Am']}, 'H': {'bars': 2, 'chords': ['Dm', 'C']},
                                            'E': {'bars': 1, 'chords': ['Dm']}}, ['P', 'H', 'E'], [
    tr('fiddle', 'violin', {'P': notes([(0, 1, 'A4', .5, .72), (0, 1.5, 'C5', .5, .76), (0, 2, 'E5', .5, .8), (0, 2.5, 'G5', .5, .84)]),
                            'H': notes(at(MOTIF) + [(1, 0, 'G5', 1, .9), (1, 1, 'C6', .5, .9), (1, 1.5, 'E6', 1, .94), (1, 2.5, 'C6', .5, .88)]),
                            'E': notes([(0, 0, 'D6', 3, 1.0)], release_s=1.6)}, legato=True, expression=True),
    tr('accordion', 'synth:accordion', {'H': {'type': 'comp', 'range': ['D4', 'D5'], 'voices': 3, 'rhythm': PUMP},
                                        'E': {'type': 'comp', 'range': ['D4', 'D5'], 'voices': 3, 'rhythm': [[0, 3, .8]]}},
       role='harmony'),
    tr('bass', 'bass_pizz', {'H': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 1.4, .9], [1.5, '5', 1.2, .8]]},
                             'E': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 2.5, .95]], 'release_s': 1.5}}, role='foundation'),
    tr('drum', 'frame_drum', {'P': dict(ROLL, cresc=[.5, 1.0]), 'H': drums(low='x.....x.....'),
                              'E': {'type': 'hits', 'hits': [[0, 0, 'low', 1.0]]}}, role='pulse'),
    tr('stomp', 'body', {'H': drums(stomp='x.....x.....'), 'E': {'type': 'hits', 'hits': [[0, 0, 'stomp', 1.0]]}}, role='pulse'),
    tr('kick', 'kick_acoustic', {'P': drums(hit='X...x...X...'), 'H': drums(hit='x.....x.....'), 'E': {'type': 'hits', 'hits': [[0, 0, 'hit', 1.0]]}},
       role='pulse'),
    tr('chest', 'body', {'P': drums(chest='x...x...x...')}, role='pulse'),
    tr('cymbal', 'cymbal', {'P': {'type': 'hits', 'hits': [[0, 0, 'swell2', .6]]}, 'E': {'type': 'hits', 'hits': [[0, 0, 'crash', .85]]}},
       role='colour'),
    tr('anvil', 'anvil', {'E': {'type': 'hits', 'hits': [[0, 0, 'hit', .75]]}}, role='colour'),
], tail=4.0, max_s=10.0)

# bonus in: the motif on the accordion, a ratchet and a climb that stops on the A chord (the base goes to the bonus layer)
intro = score('Captain Squawk - bonus intro: ends open, into the bonus layer',
              {'A': {'bars': 2, 'chords': ['Dm', 'C']}, 'B': {'bars': 1, 'chords': ['Am']}}, ['A', 'B'], [
    tr('fiddle', 'violin', {'A': notes(at(MOTIF) + [(1, 0, 'G5', .5, .82), (1, .5, 'A5', .5, .84), (1, 1, 'B5', .5, .86), (1, 1.5, 'C6', 1.5, .9)]),
                            'B': notes([(0, 0, 'E6', 2.5, .96)], release_s=1.2)}, legato=True, expression=True),
    tr('accordion', 'synth:accordion', {'A': {'type': 'comp', 'range': ['D4', 'D5'], 'voices': 3, 'rhythm': PUMP},
                                        'B': {'type': 'comp', 'range': ['C4', 'C5'], 'voices': 3, 'rhythm': [[0, 2.5, .82]]}}, role='harmony'),
    tr('bass', 'bass_pizz', {'A': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 1.4, .88], [1.5, '5', 1.2, .78]]},
                             'B': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 2.5, .92]], 'release_s': 1.0}}, role='foundation'),
    tr('drum', 'frame_drum', {'A': drums(low='x.....o..o.o'), 'B': {'type': 'hits', 'hits': [[0, 0, 'low', .95]]}}, role='pulse'),
    tr('ratchet', 'ratchet', {'A': {'type': 'hits', 'hits': [[1, 1, 'crank', .7]]}}, role='colour'),
    tr('kick', 'kick_acoustic', {'A': drums(hit='x...........'), 'B': {'type': 'hits', 'hits': [[0, 0, 'hit', 1.0]]}}, role='pulse'),
    tr('cymbal', 'cymbal', {'B': {'type': 'hits', 'hits': [[0, 0, 'crash', .7]]}}, role='colour'),
], tail=3.0, max_s=8.0, lufs=-12.5)

# bonus out: the tune comes home: F C, Dm C, G Am, then the motif lands on D with a soft crash
outro = score('Captain Squawk - bonus outro',
              {'A': {'bars': 1, 'chords': ['F C']}, 'B': {'bars': 2, 'chords': ['Dm C', 'G Am']}, 'E': {'bars': 1, 'chords': ['Dm']}},
              ['A', 'B', 'E'], [
    tr('accordion_tune', 'synth:accordion', {'A': notes([(0, 0, 'A5', 1.5, .8), (0, 1.5, 'G5', 1.5, .78)]),
                                             'B': notes([(0, 0, 'F5', 1, .8), (0, 1, 'E5', .5, .76), (0, 1.5, 'E5', 1.5, .78),
                                                         (1, 0, 'D5', 1.5, .78), (1, 1.5, 'C5', 1.5, .78)]),
                                             'E': notes([(0, 0, 'D5', 3, .84)], release_s=1.8)}, legato=True),
    tr('fiddle', 'violin', {'E': notes([(0, 0, 'A5', 3, .66)], release_s=1.8)}, role='counter', legato=True, expression=True),
    tr('pizz', 'cellos_pizz', {'*': {'type': 'comp', 'range': ['D3', 'D4'], 'voices': 3, 'rhythm': [[0, 1.4, .72], [1.5, 1.4, .6]]}},
       role='harmony'),
    tr('kick', 'kick_acoustic', {'A': drums(hit='x...........'), 'B': drums(hit='x...........'), 'E': {'type': 'hits', 'hits': [[0, 0, 'hit', .95]]}},
       role='pulse'),
    tr('bass', 'bass_pizz', {'A': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 1.4, .8], [1.5, 'R', 1.4, .76]]},
                             'B': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 1.4, .82], [1.5, 'R', 1.4, .78]]},
                             'E': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 2.8, .88]], 'release_s': 1.6}}, role='foundation'),
    tr('stomp', 'body', {'A': drums(stomp='x.....x.....'), 'B': drums(stomp='x.....x.....'), 'E': {'type': 'hits', 'hits': [[0, 0, 'stomp', .9]]}},
       role='pulse'),
    tr('cymbal', 'cymbal', {'E': {'type': 'hits', 'hits': [[0, 0, 'soft', .7]]}}, role='colour'),
], tail=3.5, fade=2.0, max_s=11.0, lufs=-15.0)

# max win: a drum roll pickup, the tune with the motif in the fiddle and the horns underneath, then the high D, a crash and anvil
maxwin = score('Captain Squawk - max win',
               {'P': {'bars': 1, 'chords': ['Am']}, 'H': {'bars': 4, 'chords': ['Dm', 'C', 'Dm', 'G']}, 'C': {'bars': 1, 'chords': ['Am']},
                'E': {'bars': 1, 'chords': ['Dm']}}, ['P', 'H', 'C', 'E'], [
    tr('fiddle', 'violin', {'P': notes([(0, 1, 'A4', .5, .72), (0, 1.5, 'C5', .5, .76), (0, 2, 'E5', .5, .8), (0, 2.5, 'G5', .5, .84)]),
                            'H': notes(at(MOTIF) + [(1, 0, 'E5', 1, .86), (1, 1, 'F5', .5, .84), (1, 1.5, 'G5', 1, .88), (1, 2.5, 'E5', .5, .82)]
                                       + at(MOTIF, 2) + [(3, 0, 'B5', 1.5, .94), (3, 1.5, 'G5', 1, .88), (3, 2.5, 'A5', .5, .88)]),
                            'C': notes([(0, 0, 'C6', 1, .94), (0, 1, 'B5', .5, .9), (0, 1.5, 'C6', 1, .94), (0, 2.5, 'E6', .5, .96)]),
                            'E': notes([(0, 0, 'D6', 3, 1.0)], release_s=2.0)}, legato=True, expression=True),
    tr('horn', 'horn', {'H': notes([(0, 0, 'F4', 3, .7), (1, 0, 'E4', 3, .7), (2, 0, 'A4', 3, .76), (3, 0, 'B4', 3, .8)]),
                        'C': notes([(0, 0, 'C5', 3, .84)]), 'E': notes([(0, 0, 'D5', 3, .9)], release_s=2.0)},
       role='counter', legato=True, expression=True),
    tr('accordion', 'synth:accordion', {'H': {'type': 'comp', 'range': ['D4', 'D5'], 'voices': 3, 'rhythm': PUMP},
                                        'C': {'type': 'comp', 'range': ['C4', 'C5'], 'voices': 3, 'rhythm': PUMP},
                                        'E': {'type': 'comp', 'range': ['D4', 'D5'], 'voices': 3, 'rhythm': [[0, 3, .85]]}}, role='harmony'),
    tr('gang', 'body', {'H': drums(stomp='x.....x.....', clap='...o.....o..', chest='......x.....'),
                        'C': drums(stomp='x...x...x...', chest='x...x...x...')}, role='motion'),
    tr('tuba', 'tuba_stac', {'H': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', .9, .9], [1.5, '5', .6, .78]]},
                             'C': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', .6, .92], [1, 'R', .6, .9], [2, 'R', .6, .95]]}}, role='foundation'),
    tr('kick', 'kick_acoustic', {'P': drums(hit='x.....x...x.'), 'H': drums(hit='x...........'), 'C': drums(hit='X...x...X...'),
                                 'E': {'type': 'hits', 'hits': [[0, 0, 'hit', 1.0]]}}, role='pulse'),
    tr('bass', 'bass_pizz', {'H': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 1.4, .9], [1.5, '5', 1.2, .8]]},
                             'C': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 1.4, .92], [1.5, 'R', 1.4, .9]]},
                             'E': {'type': 'bass', 'octave': 2, 'rhythm': [[0, 'R', 2.8, .96]], 'release_s': 2.0}}, role='foundation'),
    tr('drum', 'frame_drum', {'P': dict(ROLL, cresc=[.4, 1.0]), 'H': drums(low='x.....x.....', high='...g.....g..'),
                              'C': drums(low='x..o..x..o.o'), 'E': {'type': 'hits', 'hits': [[0, 0, 'low', 1.0]]}}, role='pulse'),
    tr('stomp', 'body', {'H': drums(stomp='x.....x.....'), 'C': drums(stomp='x.....x.....'), 'E': {'type': 'hits', 'hits': [[0, 0, 'stomp', 1.0]]}},
       role='pulse'),
    tr('cymbal', 'cymbal', {'P': {'type': 'hits', 'hits': [[0, 0, 'swell2', .6]]}, 'H': {'type': 'hits', 'hits': [[0, 0, 'crash', .7]]},
                            'E': {'type': 'hits', 'hits': [[0, 0, 'crash', .9]]}}, role='colour'),
    tr('anvil', 'anvil', {'E': {'type': 'hits', 'hits': [[0, 0, 'hit', .8], [0, 1.5, 'hit', .7]]}}, role='colour'),
], tail=4.5, fade=2.2, max_s=16.0, lufs=-14.5)

for name, s in [('stinger_bigwin', bigwin), ('stinger_bonus_intro', intro), ('stinger_bonus_outro', outro), ('stinger_maxwin', maxwin)]:
    json.dump(s, open(os.path.join(HERE, name + '.json'), 'w', encoding='utf-8'), indent=1)
    print(name, sum(v['bars'] for v in s['sections'].values()), 'bars')
