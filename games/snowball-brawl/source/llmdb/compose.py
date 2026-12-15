"""Snowball Brawl: a grumpy snowman's cheeky snowball fight in a cosy village on Christmas Eve; the bonus is a howling
blizzard brawl. G major, 116 BPM in 4/4 with a light swing: a stomping Christmas brass band. Trumpet on the hook,
solo violin on the B tune, trombone oom-pah on the off-beats, tuba bass, a concert bass drum and stomps for the
snowball thumps, strings underneath.

Dylan, 15 Dec 2026: no twang and no chimes, ever; solid sounds like Goat and Captain Squawk. So no glockenspiel,
chimes, harp, pizzicato, sleigh bells, triangle, woodblock, vibes, xylophone, mandolin or guitar.
Original tune, never a carol. Real instruments only.

The motif is G B D, E D B: a snowball lobbed up and landing (wins run it, presents climb it).

  base.json   the base loop (A B A2, 24 bars, about 50 s); layer 2 is the bonus (Snowball Fight): horns on a counter
              line, timpani and a snare.

Run: <env python> scores/snowball_brawl_pack/compose.py
"""
import copy, json, os

HERE = os.path.dirname(os.path.abspath(__file__))


def notes(ns, **kw):
    return dict({'type': 'notes', 'notes': [list(n) for n in ns]}, **kw)


def drums(**lanes):
    return {'type': 'drums', 'grid': 16, 'lanes': lanes}


def track(name, inst, role, sections, mix, layer=None, **kw):
    t = {'name': name, 'inst': inst, 'role': role, 'mix': copy.deepcopy(mix), 'sections': sections}
    if layer:
        t['layer'] = layer
    t.update(kw)
    return t


A_CH = ['G', 'Em7', 'Cadd9', 'D', 'G', 'Em7', 'Am7 D7', 'G']
B_CH = ['C', 'D', 'Bm7', 'Em', 'C', 'D', 'Am7', 'D7']
A2_CH = ['G', 'Em7', 'Cadd9', 'D', 'G', 'Em7', 'Am7 D7', 'G']
SECTIONS = {'A': {'bars': 8, 'chords': A_CH}, 'B': {'bars': 8, 'chords': B_CH}, 'A2': {'bars': 8, 'chords': A2_CH}}

MOTIF = [(0, 0, 'G5', .5, .84), (0, .5, 'B5', .5, .8), (0, 1, 'D6', 1, .9), (0, 2, 'E6', .5, .84), (0, 2.5, 'D6', .5, .8), (0, 3, 'B5', 1, .86)]
CELL_1 = [(1, 0, 'C6', .5, .8), (1, .5, 'B5', .5, .78), (1, 1, 'A5', 1, .82), (1, 2, 'G5', 1, .8), (1, 3, 'E5', 1, .76)]
CELL_2 = [(2, 0, 'E5', .5, .82), (2, .5, 'G5', .5, .8), (2, 1, 'C6', 1, .88), (2, 2, 'D6', .5, .82), (2, 2.5, 'C6', .5, .8), (2, 3, 'G5', 1, .84)]
CELL_3 = [(3, 0, 'A5', 1, .82), (3, 1, 'G5', .5, .78), (3, 1.5, 'F#5', .5, .78), (3, 2, 'E5', 1, .8), (3, 3, 'F#5', 1, .78)]


def down(ns, k=1):
    """An octave (or k octaves) lower: the trumpet sings the hook where a trumpet sings."""
    out = []
    for n in ns:
        p = n[2]; name = p.rstrip('0123456789'); octv = int(p[len(name):])
        out.append(tuple(n[:2]) + (f'{name}{octv - k}',) + tuple(n[3:]))
    return out


def bars(ns, n):
    return [(b + n, bt, p, d, v) for b, bt, p, d, v in ns]


HOOK_A = (MOTIF + CELL_1 + CELL_2 + CELL_3 + bars(MOTIF, 4) + bars(CELL_1, 4)
          + [(6, 0, 'C6', .5, .84), (6, .5, 'D6', .5, .86), (6, 1, 'E6', 1, .92), (6, 2, 'D6', .5, .84), (6, 2.5, 'C6', .5, .8), (6, 3, 'A5', 1, .82)]
          + [(7, 0, 'B5', 1, .84), (7, 1, 'A5', .5, .78), (7, 1.5, 'B5', .5, .8), (7, 2, 'G5', 2, .84)])
# A2: the last phrase climbs a step higher before it comes home
HOOK_A2 = (HOOK_A[:len(HOOK_A) - 10]
           + [(6, 0, 'C6', .5, .86), (6, .5, 'D6', .5, .88), (6, 1, 'E6', .5, .92), (6, 1.5, 'F#6', .5, .94), (6, 2, 'G6', 1, .96), (6, 3, 'F#6', 1, .86)]
           + [(7, 0, 'E6', .5, .84), (7, .5, 'D6', .5, .82), (7, 1, 'B5', 1, .84), (7, 2, 'G5', 2, .86)])
# B: the solo violin sings a longer tune
HOOK_B = [(0, 0, 'E5', 1.5, .82), (0, 1.5, 'G5', .5, .78), (0, 2, 'C6', 1, .86), (0, 3, 'B5', 1, .82),
          (1, 0, 'A5', 1.5, .84), (1, 1.5, 'F#5', .5, .78), (1, 2, 'D5', 2, .8),
          (2, 0, 'D5', 1, .8), (2, 1, 'F#5', 1, .82), (2, 2, 'A5', 1, .84), (2, 3, 'B5', 1, .86),
          (3, 0, 'G5', 3, .84), (3, 3, 'E5', 1, .78),
          (4, 0, 'E5', 1.5, .84), (4, 1.5, 'G5', .5, .8), (4, 2, 'C6', 1, .88), (4, 3, 'D6', 1, .9),
          (5, 0, 'E6', 1.5, .94), (5, 1.5, 'D6', .5, .86), (5, 2, 'C6', 1, .84), (5, 3, 'B5', 1, .82),
          (6, 0, 'C6', 1, .84), (6, 1, 'B5', 1, .82), (6, 2, 'A5', 1, .8), (6, 3, 'G5', 1, .8),
          (7, 0, 'F#5', 2, .82), (7, 2, 'A5', 1, .84), (7, 3, 'C6', 1, .86)]
# bonus counter (horns): long notes under the tune
HORN_A = [(0, 0, 'D4', 4, .62), (1, 0, 'E4', 4, .62), (2, 0, 'E4', 4, .64), (3, 0, 'F#4', 4, .66),
          (4, 0, 'G4', 4, .66), (5, 0, 'G4', 4, .64), (6, 0, 'A4', 2, .66), (6, 2, 'F#4', 2, .66), (7, 0, 'G4', 4, .68)]
HORN_B = [(0, 0, 'G4', 4, .64), (1, 0, 'F#4', 4, .64), (2, 0, 'F#4', 4, .66), (3, 0, 'G4', 4, .66),
          (4, 0, 'G4', 4, .68), (5, 0, 'A4', 4, .7), (6, 0, 'C5', 4, .7), (7, 0, 'C5', 2, .72), (7, 2, 'A4', 2, .7)]

MIX = {
    'lead': {'eq': [['hp', 200, 0.7], ['peak', 1500, 1.0, 1.0], ['highshelf', 7000, 0.7, -2.5]], 'level': -20, 'pan': 0.05,
             'sends': {'hall': 0.25}},
    'violin': {'eq': [['hp', 250, 0.7], ['peak', 2500, 1.0, 0.5], ['highshelf', 8000, 0.7, -2.5]], 'level': -20.5, 'pan': -0.05,
               'sends': {'hall': 0.28}},
    'oompah': {'eq': [['hp', 100, 0.7], ['peak', 500, 1.0, -1.5]], 'level': -25, 'pan': 0.25, 'sends': {'room': 0.15, 'hall': 0.1}},
    'kick': {'eq': [['hp', 40, 0.7], ['lowshelf', 70, 0.7, 3.0], ['peak', 400, 1.0, -4.0]], 'level': -21, 'bus': 'perc',
             'sends': {'hall': 0.12}},
    'stomp': {'eq': [['hp', 80, 0.7], ['peak', 130, 1.0, 1.5], ['peak', 500, 1.0, -2.0]], 'level': -25, 'bus': 'perc',
              'sends': {'room': 0.2, 'hall': 0.05}},
    'strings': {'eq': [['hp', 120, 0.7], ['peak', 400, 1.0, -2.0], ['highshelf', 7000, 0.7, -2.0]], 'level': -27, 'pan': -0.2,
                'sends': {'hall': 0.3}},
    'bass': {'eq': [['hp', 35, 0.7], ['peak', 300, 1.0, -2.0]], 'level': -21, 'sends': {'hall': 0.1}},
    'horn': {'eq': [['hp', 90, 0.7], ['peak', 400, 1.0, -2.0]], 'level': -24, 'pan': 0.2, 'sends': {'hall': 0.32}},
    'cellos': {'eq': [['hp', 45, 0.7], ['peak', 300, 1.0, -3.0]], 'level': -26, 'pan': -0.15, 'sends': {'hall': 0.2}},
    'timpani': {'eq': [['hp', 40, 0.7], ['peak', 300, 1.0, -2.0]], 'level': -23, 'bus': 'perc', 'sends': {'hall': 0.15}},
    'snare': {'eq': [['hp', 150, 0.7], ['peak', 5000, 1.0, -1.0]], 'level': -30, 'pan': 0.1, 'bus': 'perc', 'sends': {'room': 0.2}},
    'cymbal': {'eq': [['hp', 400, 0.7]], 'level': -31, 'pan': 0.25, 'sends': {'hall': 0.25}},
}

BASS = [[0, 'R', .9, .92], [2, '5', .9, .8]]
BASS_B = [[0, 'R', .9, .92], [2, '5', .6, .8], [3, 'app', .45, .66]]
OFF = [[1, .45, .7], [3, .45, .7]]

tracks = [
    track('lead', 'trumpet', 'hook', {'A': notes(down(HOOK_A)), 'A2': notes(down(HOOK_A2))}, MIX['lead'], legato=True, human_ms=6,
          expression=True),
    track('violin', 'violin', 'hook', {'B': notes(HOOK_B)}, MIX['violin'], legato=True, human_ms=7, expression=True),
    track('strings', 'violins', 'harmony', {k: {'type': 'pad', 'range': ['D4', 'D5'], 'voices': 3, 'v': v, 'overlap': 0.1} for k, v in (('A', 0.3), ('B', 0.55), ('A2', 0.5))},
          MIX['strings']),
    track('oompah', 'trombone_stac', 'harmony', {k: {'type': 'comp', 'range': ['G3', 'G4'], 'voices': 3, 'rhythm': OFF} for k in ('A', 'B', 'A2')},
          MIX['oompah']),
    track('bass', 'tuba_stac', 'foundation', {'A': {'type': 'bass', 'octave': 2, 'lowest': 'E1', 'rhythm': BASS},
                                              'B': {'type': 'bass', 'octave': 2, 'lowest': 'E1', 'rhythm': BASS_B},
                                              'A2': {'type': 'bass', 'octave': 2, 'lowest': 'E1', 'rhythm': BASS}}, MIX['bass']),
    track('kick', 'kick_acoustic', 'pulse', {'A': dict(drums(hit='x.......x.......'), vel=0.7), 'B': drums(hit='x.......x.....o.'),
                                             'A2': drums(hit='x...x...x...x.o.')}, MIX['kick']),
    track('stomp', 'body', 'pulse', {'A': dict(drums(stomp='....x.......x...'), vel=0.65), 'B': drums(stomp='....x.......x...', clap='....o.......o...'),
                                     'A2': drums(stomp='....x.......x...', clap='....o.......o...')}, MIX['stomp']),
    track('cymbal', 'cymbal', 'colour', {'A': {'type': 'hits', 'hits': [[7, 2, 'swell2', 0.55]]},
                                          'B': {'type': 'hits', 'hits': [[7, 2, 'swell2', 0.6]]}}, MIX['cymbal']),
    # layer 2: the bonus (Snowball Fight)
    track('horn', 'horn', 'counter', {'A': notes(HORN_A), 'A2': notes(HORN_A), 'B': notes(HORN_B)}, MIX['horn'], layer=2,
          legato=True, expression=True),
    track('timpani', 'timpani', 'pulse', {'*': drums(low='x.......o.......')}, MIX['timpani'], layer=2),
    track('snare', 'snare_acoustic', 'pulse', {'*': drums(hit='....x.......x...', off='..g.......g.....')}, MIX['snare'], layer=2),
]

score = {
    'title': 'Snowball Brawl: base loop (layer 2 = Snowball Fight)',
    'brief': json.load(open(os.path.join(HERE, 'brief_base.json'), encoding='utf-8')),
    'tempo': 116, 'meter': 4, 'key': 'G major', 'loop': True,
    'motifs': {'main': [[0, 1, .5, .85], [.5, 3, .5, .8], [1, 5, 1, .9], [2, 6, .5, .82], [2.5, 5, .5, .8], [3, 8, 1, 1.0]]},
    'form': ['A', 'B', 'A2'], 'sections': SECTIONS,
    'groove': {'swing': 0.08, 'human_ms': 7, 'vel_sd': 0.05,
               'accent16': [1, .7, .8, .7, .9, .7, .8, .7, .95, .7, .8, .7, .9, .7, .8, .7]},
    'mix': {'buses': {'perc': {'comp': {'thresh_db': -20, 'ratio': 2.5, 'attack': 0.01, 'release': 0.12, 'knee': 6}}},
            'returns': {'room': {'type': 'room', 'gain': -4}, 'hall': {'type': 'hall', 't60': 2.4, 'gain': -4},
                        'delay': {'type': 'delay', 'beats': 0.75, 'feedback': 0.25, 'lp': 4000, 'hp': 600, 'gain': -12}}},
    'master': {'preset': 'warm', 'lufs': -16.0, 'ceiling': -1.0},
    'tracks': tracks,
    'notes': 'The A2 climb to the high G is the loop\'s one peak (the hook spans wider there on purpose). Winter style in G major, 4/4 with a light swing. A2 lifts its last phrase to the high G before coming home; the loop ends on G and starts on G.',
}
json.dump(score, open(os.path.join(HERE, 'base.json'), 'w', encoding='utf-8'), indent=1)
print('base.json: 24 bars,', round(24 * 4 * 60 / 116, 1), 's')
