"""Captain Squawk: a cocky cartoon pirate parrot, a sunny ship deck, a sunset of treasure. D dorian, 138 BPM in 3/4
(a jig-like 6/8 lilt: the bar falls in two halves, beat 0 and beat 1.5). Pirate style: fiddle on the tune, accordion
pumping the off-beats and taking the B tune, pizzicato bass, a strummed guitar, frame drum and boot stomps, tambourine.
Only recorded instruments and LLMdB's own modelled accordion and mandolin. Original tune, no shanty quoted.

The motif is D F A, G A D': a cocky climb that struts back up to the high D (wins run it, bonus symbols climb it).

  base.json   the base loop (A B A2, 48 bars, about 63 s); layer 2 is the bonus (Treasure Spins): a mandolin
              running in 8ths, horns on a descant, cellos underneath, tambourine 8ths and a ratchet into each section.

Run: <env python> scores/captain_squawk_pack/compose.py
"""
import copy, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']
SEMI = {n: i for i, n in enumerate(NAMES)}


def midi(p):
    name, octv = (p[:-1], int(p[-1]))
    return SEMI[name] + 12 * (octv + 1)


def shift(ns, semis=0, bars=0, vel=0.0):
    out = []
    for b, bt, p, d, v in ns:
        m = midi(p) + semis
        out.append([b + bars, bt, NAMES[m % 12] + str(m // 12 - 1), d, round(min(1.0, max(0.1, v + vel)), 3)])
    return out


def notes(ns, **kw):
    return dict({'type': 'notes', 'notes': [list(n) for n in ns]}, **kw)


def drums(**lanes):
    return {'type': 'drums', 'grid': 12, 'lanes': lanes}


def track(name, inst, role, sections, mix, layer=None, **kw):
    t = {'name': name, 'inst': inst, 'role': role, 'mix': copy.deepcopy(mix), 'sections': sections}
    if layer:
        t['layer'] = layer
    t.update(kw)
    return t


# 16-bar sections, each two 8-bar phrases; the second phrase closes differently
A_CH = ['Dm', 'C', 'Dm', 'G', 'Dm', 'C', 'Am', 'Dm', 'Dm', 'C', 'Dm', 'G', 'Dm', 'C', 'G', 'Am']
B_CH = ['F', 'C', 'Dm', 'Am', 'F', 'C', 'G', 'G', 'F', 'C', 'Dm', 'Am', 'F', 'C', 'G', 'Am']
A2_CH = ['Dm', 'C', 'Dm', 'G', 'Dm', 'C', 'Am', 'Dm', 'Dm', 'C', 'Dm', 'G', 'F', 'C', 'G Am', 'Dm']
SECTIONS = {'A': {'bars': 16, 'chords': A_CH}, 'B': {'bars': 16, 'chords': B_CH}, 'A2': {'bars': 16, 'chords': A2_CH}}

# the motif: D F A (quarter, eighth, quarter) then G A D' landing on the next downbeat
MOTIF_NOTES = [(0, 0, 'D5', 1, .88), (0, 1, 'F5', .5, .8), (0, 1.5, 'A5', 1, .9), (0, 2.5, 'G5', .5, .8)]

# the fiddle tune: the jig rhythm (quarter-eighth, quarter-eighth), mostly stepwise, chord tones on the strong beats
J = [(0, 1), (1, .5), (1.5, 1), (2.5, .5)]


def jig(bar, pitches, vel=.82):
    return [(bar, bt, p, d, round(vel + (.06 if i in (0, 2) else 0), 3)) for i, ((bt, d), p) in enumerate(zip(J, pitches))]


PHRASE_A = (MOTIF_NOTES + jig(1, ['E5', 'F5', 'G5', 'E5']) + jig(2, ['F5', 'E5', 'D5', 'E5'])
            + [(3, 0, 'D5', 1.5, .86), (3, 1.5, 'B4', 1, .8), (3, 2.5, 'C5', .5, .76)]
            + jig(4, ['D5', 'E5', 'F5', 'G5']) + jig(5, ['G5', 'F5', 'E5', 'D5']) + jig(6, ['E5', 'D5', 'C5', 'B4'])
            + [(7, 0, 'D5', 2.5, .86)])
SECOND_A = (shift(MOTIF_NOTES, bars=8, vel=.02) + jig(9, ['E5', 'F5', 'G5', 'E5']) + jig(10, ['A5', 'G5', 'F5', 'E5'])
            + [(11, 0, 'D5', 1.5, .86), (11, 1.5, 'G5', 1, .84), (11, 2.5, 'A5', .5, .8)]
            + jig(12, ['A5', 'G5', 'F5', 'A5'], .86) + jig(13, ['G5', 'F5', 'E5', 'D5']))
HOOK_A = PHRASE_A + SECOND_A + jig(14, ['D5', 'C5', 'B4', 'D5']) + [(15, 0, 'E5', 1, .84), (15, 1, 'D5', .5, .78), (15, 1.5, 'C5', 1.5, .8)]
# A2: the second half lifts over F and C and comes home to D at the end of the loop
HOOK_A2 = (PHRASE_A + SECOND_A[:-8] + jig(12, ['A5', 'G5', 'F5', 'E5'], .86) + jig(13, ['G5', 'F5', 'E5', 'D5'])
           + [(14, 0, 'D5', 1, .86), (14, 1, 'C5', .5, .8), (14, 1.5, 'E5', 1, .86), (14, 2.5, 'D5', .5, .8),
              (15, 0, 'D5', 2.5, .9)])

# B: the accordion sings a longer tune; the fiddle answers on the held notes (the counter)
PHRASE_B = [
    (0, 0, 'F5', 2, .84), (0, 2, 'G5', 1, .82),
    (1, 0, 'E5', 2, .82), (1, 2, 'D5', 1, .78),
    (2, 0, 'F5', 1, .82), (2, 1, 'E5', 1, .8), (2, 2, 'D5', 1, .78),
    (3, 0, 'C5', 2, .8), (3, 2, 'E5', 1, .8),
    (4, 0, 'F5', 1, .84), (4, 1, 'G5', 1, .84), (4, 2, 'A5', 1, .88),
    (5, 0, 'G5', 2, .86), (5, 2, 'E5', 1, .82),
    (6, 0, 'G5', 1, .84), (6, 1, 'A5', 1, .86), (6, 2, 'B5', 1, .88)]
HOOK_B = (PHRASE_B + [(7, 0, 'G5', 1.5, .86), (7, 1.5, 'D5', 1.5, .8)]
          + shift(PHRASE_B, bars=8, vel=.02) + [(15, 0, 'A5', 1.5, .88), (15, 1.5, 'E5', 1.5, .82)])
FIDDLE_B = [(0, 2, 'A5', 1, .66), (1, 2, 'G5', 1, .64), (3, 1, 'G5', 1, .64), (5, 1, 'C6', 1, .66),
            (8, 2, 'C6', 1, .7), (9, 2, 'G5', 1, .7), (11, 1, 'A5', 1, .7), (13, 1, 'C6', 1, .74), (15, 1, 'C6', 1, .72)]

# the bonus descant (horns): long notes in the middle, under the tune
HORN_A = [(0, 0, 'F4', 3, .62), (1, 0, 'E4', 3, .6), (2, 0, 'F4', 3, .64), (3, 0, 'G4', 3, .68),
          (4, 0, 'A4', 3, .66), (5, 0, 'G4', 3, .64), (6, 0, 'E4', 3, .64), (7, 0, 'D4', 3, .66),
          (8, 0, 'F4', 3, .64), (9, 0, 'E4', 3, .64), (10, 0, 'A4', 3, .68), (11, 0, 'B4', 3, .7),
          (12, 0, 'A4', 3, .7), (13, 0, 'G4', 3, .68), (14, 0, 'D4', 3, .66), (15, 0, 'E4', 3, .68)]
HORN_A2 = HORN_A[:12] + [(12, 0, 'A4', 3, .72), (13, 0, 'G4', 3, .7), (14, 0, 'D4', 1.5, .68), (14, 1.5, 'E4', 1.5, .7),
                         (15, 0, 'D4', 3, .72)]
HORN_B = [(0, 0, 'A4', 3, .64), (1, 0, 'G4', 3, .62), (2, 0, 'A4', 3, .64), (3, 0, 'E4', 3, .66),
          (4, 0, 'C5', 3, .66), (5, 0, 'C5', 3, .66), (6, 0, 'B4', 3, .7), (7, 0, 'B4', 3, .72),
          (8, 0, 'A4', 3, .68), (9, 0, 'G4', 3, .66), (10, 0, 'A4', 3, .68), (11, 0, 'E4', 3, .7),
          (12, 0, 'C5', 3, .7), (13, 0, 'C5', 3, .7), (14, 0, 'B4', 3, .72), (15, 0, 'A4', 3, .72)]

MIX = {
    'fiddle': {'eq': [['hp', 220, 0.7], ['peak', 2500, 1.0, 1.0], ['highshelf', 8000, 0.7, -1.0]], 'level': -17.5, 'pan': -0.1,
               'sends': {'hall': 0.28, 'room': 0.08}},
    'accordion': {'eq': [['hp', 180, 0.7], ['peak', 450, 1.0, -2.0], ['peak', 2200, 1.0, 0.5], ['highshelf', 4500, 0.7, -6.0]],
                  'comp': {'thresh_db': -22, 'ratio': 2, 'attack': 0.01, 'release': 0.15}, 'level': -26.5, 'pan': 0.25,
                  'sends': {'room': 0.12, 'hall': 0.12}},
    'accordion_tune': {'eq': [['hp', 200, 0.7], ['peak', 450, 1.0, -2.0], ['peak', 2200, 1.0, 1.5], ['highshelf', 5000, 0.7, -5.0]], 'level': -18.5, 'pan': 0.1,
                       'sends': {'hall': 0.22, 'room': 0.08}},
    'guitar': {'eq': [['hp', 140, 0.7], ['peak', 300, 1.0, -2.5], ['highshelf', 6000, 0.7, 1.5]],
               'comp': {'thresh_db': -22, 'ratio': 2.5, 'attack': 0.006, 'release': 0.1}, 'level': -27, 'pan': -0.4,
               'sends': {'room': 0.12, 'hall': 0.05}},
    'bass': {'eq': [['hp', 55, 0.7], ['peak', 110, 1.0, 1.0], ['peak', 700, 1.0, 1.5]],
             'comp': {'thresh_db': -22, 'ratio': 3, 'attack': 0.008, 'release': 0.12}, 'level': -19},
    'drum': {'eq': [['hp', 90, 0.7], ['peak', 160, 1.0, 1.5]], 'level': -25, 'pan': -0.1, 'bus': 'perc', 'sends': {'room': 0.15}},
    'stomp': {'eq': [['hp', 80, 0.7], ['peak', 130, 1.0, 1.5], ['peak', 500, 1.0, -2.0]], 'level': -25, 'bus': 'perc',
              'sends': {'room': 0.2, 'hall': 0.05}},
    'tamb': {'eq': [['hp', 600, 0.7]], 'level': -33, 'pan': 0.45, 'bus': 'perc', 'sends': {'room': 0.15}},
    'cymbal': {'eq': [['hp', 400, 0.7]], 'level': -31, 'pan': 0.25, 'sends': {'hall': 0.25}},
    'anvil': {'eq': [['hp', 500, 0.7]], 'level': -35, 'pan': 0.45, 'sends': {'hall': 0.25}},
    'pizz': {'eq': [['hp', 70, 0.7], ['peak', 200, 1.0, 1.5], ['peak', 900, 1.0, -2.0], ['highshelf', 5000, 0.7, -3.0]],
             'level': -23, 'pan': -0.3, 'sends': {'room': 0.15, 'hall': 0.08}},
    'kick': {'eq': [['hp', 40, 0.7], ['lowshelf', 70, 0.7, 3.0], ['peak', 400, 1.0, -4.0]], 'level': -20, 'bus': 'perc',
             'sends': {'hall': 0.15}},
    'chest': {'eq': [['hp', 60, 0.7], ['peak', 150, 1.0, 2.0], ['highshelf', 5000, 0.7, -3.0]], 'level': -24, 'pan': 0.15,
              'bus': 'perc', 'sends': {'room': 0.2}},
    'gang': {'eq': [['hp', 70, 0.7], ['peak', 130, 1.0, 2.0], ['highshelf', 6000, 0.7, -3.0]], 'level': -22, 'pan': -0.2,
             'width': 1.4, 'bus': 'perc', 'sends': {'room': 0.25, 'hall': 0.1}},
    'tuba': {'eq': [['hp', 35, 0.7], ['peak', 300, 1.0, -2.0]], 'level': -22, 'sends': {'hall': 0.12}},
    'mandolin': {'eq': [['hp', 250, 0.7], ['peak', 2500, 1.0, 1.0]], 'level': -27, 'pan': 0.35, 'sends': {'room': 0.12, 'hall': 0.12}},
    'horn': {'eq': [['hp', 90, 0.7], ['peak', 400, 1.0, -2.0]], 'level': -24.5, 'pan': 0.2, 'sends': {'hall': 0.32}},
    'cellos': {'eq': [['hp', 40, 0.7], ['peak', 300, 1.0, -3.0]], 'level': -27, 'pan': -0.15, 'sends': {'hall': 0.2}},
    'tamb2': {'eq': [['hp', 600, 0.7]], 'level': -31, 'pan': -0.4, 'bus': 'perc', 'sends': {'room': 0.15}},
    'ratchet': {'eq': [['hp', 400, 0.7]], 'level': -33, 'pan': 0.3, 'sends': {'hall': 0.15}},
}

PUMP = [[1, .45, .62], [2, .45, .6]]                       # accordion: oom-pah-pah off-beats
STRUM = [[0, 1.4, .82], [1.5, 1.4, .64]]
BASS = [[0, 'R', 1.4, .92], [1.5, '5', 1.2, .78]]          # the two halves of the bar
BASS_B = [[0, 'R', 1.4, .92], [1.5, '5', .9, .78], [2.5, 'app', .45, .66]]

tracks = [
    track('fiddle', 'violin', 'hook', {'A': notes(HOOK_A), 'A2': notes(HOOK_A2)}, MIX['fiddle'],
          legato=True, human_ms=7, expression=True),
    track('fiddle_answer', 'violin', 'counter', {'B': notes(FIDDLE_B)}, MIX['fiddle'], legato=True, human_ms=7, expression=True),
    track('accordion_tune', 'synth:accordion', 'hook', {'B': notes(HOOK_B)}, MIX['accordion_tune'], legato=True, human_ms=8, expression=True),
    track('accordion', 'synth:accordion', 'harmony',
          {'A': {'type': 'comp', 'range': ['D4', 'D5'], 'voices': 3, 'rhythm': PUMP},
           'A2': {'type': 'comp', 'range': ['D4', 'D5'], 'voices': 3, 'rhythm': PUMP}}, MIX['accordion']),
    track('pizz', 'cellos_pizz', 'harmony',
          {'A': {'type': 'comp', 'range': ['D3', 'D4'], 'voices': 3, 'anticipate': False, 'rhythm': STRUM},
           'B': {'type': 'comp', 'range': ['D3', 'D4'], 'voices': 3, 'anticipate': False, 'rhythm': [[0, 1.4, .7]], 'cresc': [.75, 1.0]},
           'A2': {'type': 'comp', 'range': ['D3', 'D4'], 'voices': 3, 'anticipate': False, 'rhythm': STRUM}}, MIX['pizz']),
    # the heave: a big drum on every downbeat, and three thumps (one, two, three) closing each 4-bar phrase
    track('kick', 'kick_acoustic', 'pulse', {'A': dict(drums(hit='x...........' * 3 + 'X...x...X...'), bars=4),
                                             'B': dict(drums(hit='x...........' * 3 + 'x...........'), bars=4),
                                             'A2': dict(drums(hit='x.....o.....' * 3 + 'X...x...X...'), bars=4)}, MIX['kick']),
    track('chest', 'body', 'pulse', {'A': dict(drums(chest='............' * 3 + 'x...x...x...'), bars=4),
                                      'A2': dict(drums(chest='......o.....' * 3 + 'x...x...x...'), bars=4)}, MIX['chest']),
    track('bass', 'bass_pizz', 'foundation',
          {'A': {'type': 'bass', 'octave': 2, 'lowest': 'D1', 'rhythm': BASS},
           'B': {'type': 'bass', 'octave': 2, 'lowest': 'D1', 'rhythm': BASS_B},
           'A2': {'type': 'bass', 'octave': 2, 'lowest': 'D1', 'rhythm': BASS}}, MIX['bass']),
    track('drum', 'frame_drum', 'pulse',
          {'A': drums(low='x.....o.....'),
           'B': drums(low='x.....o.....', high='...g..g..g..'),
           'A2': drums(low='x.....o.....', high_mute='...g.....g..')}, MIX['drum']),
    track('stomp', 'body', 'pulse', {'A': drums(stomp='x.....x.....'), 'B': dict(drums(stomp='x...........'), cresc=[.7, 1.0]),
                                     'A2': drums(stomp='x.....x.....', clap='...o.....o..')}, MIX['stomp']),
        track('cymbal', 'cymbal', 'colour', {'A': {'type': 'hits', 'hits': [[15, 1.5, 'swell2', 0.6]]},
                                          'B': {'type': 'hits', 'hits': [[0, 0, 'crash', 0.75]]},
                                          'A2': {'type': 'hits', 'hits': [[0, 0, 'crash', 0.75]]}}, MIX['cymbal']),
    track('anvil', 'anvil', 'colour', {'B': {'type': 'hits', 'hits': [[3, 2, 'hit', .6], [11, 2, 'hit', .6]]}}, MIX['anvil']),
    # layer 2: the bonus (Treasure Spins)
    track('gang', 'body', 'motion', {'*': drums(stomp='x.....x.....', clap='...o.....o..', chest='......x.....')}, MIX['gang'], layer=2),
    track('tuba', 'tuba_stac', 'foundation', {'*': {'type': 'bass', 'octave': 2, 'lowest': 'D1',
                                                     'rhythm': [[0, 'R', .9, .92], [1.5, '5', .6, .78]]}}, MIX['tuba'], layer=2),
    track('horn', 'horn', 'counter', {'A': notes(HORN_A), 'A2': notes(HORN_A2), 'B': notes(HORN_B)}, MIX['horn'], layer=2,
          legato=True, expression=True),
    track('cellos', 'cellos', 'foundation', {'*': {'type': 'pad', 'range': ['A2', 'A3'], 'voices': 2, 'v': 0.5, 'overlap': 0.1}},
          MIX['cellos'], layer=2),
    track('ratchet', 'ratchet', 'colour', {'A': {'type': 'hits', 'hits': [[15, 1, 'crank', .6]]},
                                            'B': {'type': 'hits', 'hits': [[15, 1, 'crank', .6]]},
                                            'A2': {'type': 'hits', 'hits': [[15, 1, 'crank', .6]]}}, MIX['ratchet'], layer=2),
]

score = {
    'title': 'Captain Squawk: base loop (layer 2 = Treasure Spins)',
    'brief': json.load(open(os.path.join(HERE, 'brief_base.json'), encoding='utf-8')),
    'tempo': 138, 'meter': 3, 'key': 'D dorian', 'loop': True,
    'motifs': {'main': [[0, 1, 1, .88], [1, 3, .5, .8], [1.5, 5, 1, .9], [2.5, 4, .5, .8], [3, 5, 1, .86], [4, 8, 2, 1.0]]},
    'form': ['A', 'B', 'A2'], 'sections': SECTIONS,
    'groove': {'swing': 0.04, 'human_ms': 7, 'vel_sd': 0.05,
               'accent16': [1, .7, .8, .7, .75, .7, .9, .7, .8, .7, .75, .7, 1, .7, .8, .7]},
    'mix': {'buses': {'perc': {'comp': {'thresh_db': -20, 'ratio': 2.5, 'attack': 0.01, 'release': 0.12, 'knee': 6},
                               'sat': 2.0, 'sat_mix': 0.25}},
            'returns': {'room': {'type': 'room', 'gain': -4}, 'hall': {'type': 'hall', 't60': 2.2, 'gain': -4},
                        'delay': {'type': 'delay', 'beats': 0.75, 'feedback': 0.25, 'lp': 3500, 'hp': 500, 'gain': -10}}},
    'master': {'preset': 'warm', 'lufs': -16.0, 'ceiling': -1.0},
    'tracks': tracks,
    'notes': 'Pirate style in 3/4 with a 6/8 lilt (the bar in two halves). Dorian: G major and the B natural are in key.',
}
json.dump(score, open(os.path.join(HERE, 'base.json'), 'w', encoding='utf-8'), indent=1)
print('base.json:', sum(s['bars'] for s in SECTIONS.values()), 'bars,', round(48 * 3 * 60 / 138, 1), 's')
