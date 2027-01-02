"""Seven Dead Husbands: a widow in a 1920s parlour. Recorded instruments, original tunes, nothing quoted.
  base_veil.json     main game, option 1: a sultry slow swing. D minor, 104. Tenor sax on the tune, walking bass, piano, vibes, soft kit.
  base_tiptoe.json   main game, option 2: sly and funny. C minor, 118. Short clarinet steps, cheeky rests, trombone answering, plucked bass.
  bonus.json         The Funeral: a hot New Orleans funeral parade. G minor, 152. Trumpet, clarinet over it, trombone, stride piano, parade snare.
Swing is written on triplets.   Run: env/bin/python scores/seven_dead_husbands_pack/compose.py"""
import copy, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); L, S = 2 / 3, 1 / 3
def N(text, v=.82):
    """bar by bar: note and length ('l' = long swung eighth, 's' = the short one, or beats), - for a rest; ! louder, , softer"""
    out = []
    for b, bar in enumerate(text.split('|')):
        t, w = 0.0, bar.split()
        for p, d in zip(w[::2], w[1::2]):
            d = sum({'l': L, 's': S}.get(x) or float(x) for x in d.split('+'))
            if p[0] != '-': out.append([b, round(t, 3), p.strip('!,'), round(d * .96, 3), round(min(1, v + (.08 if '!' in p else 0) - (.1 if ',' in p else 0) + (.03 if t % 2 < .01 else 0)), 3)])
            t += d
        assert abs(t - 4) < 1e-6, (b, bar, t)
    return out
PC = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}; NAME = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
nm = lambda m: f'{NAME[m % 12]}{m // 12 - 1}'
def walk(chords, v=.8, two=False):
    """a walking bass: root, third, fifth, then a half step into the next root (two: root and fifth only)"""
    root = [re.match(r'[A-G][b#]?', c).group() for c in chords]; out = []; low = lambda r: 36 + (PC[r] - 4) % 12 + 4 if False else (28 + (PC[r] - 4) % 12)
    for b, c in enumerate(chords):
        r = low(root[b]); third = 3 if re.match(r'[A-G][b#]?m(?!aj)', c) else 4; fifth = 6 if 'b5' in c else 7; n = low(root[(b + 1) % len(chords)]); r += 12 if r < 33 else 0
        n += 12 if abs(n + 12 - (r + fifth)) < abs(n - (r + fifth)) else 0
        out += [[b, 0, nm(r), .9, v + .08], [b, 2, nm(r + fifth - (12 if r + fifth > 48 else 0)), .9, v]] if two else [[b, 0, nm(r), .9, v + .08], [b, 1, nm(r + third), .9, v - .04], [b, 2, nm(r + fifth), .9, v + .02], [b, 3, nm(n + (1 if n < r + fifth else -1)), .9, v - .05]]
    return out
notes = lambda ns, **k: dict(type='notes', notes=ns, **k)
drums = lambda fill=None, every=8, **l: dict(type='drums', grid=12, lanes=l, **({'fill': fill, 'fill_every': every} if fill else {}))
def track(name, inst, role, mix, sections, **k): return dict(name=name, inst=inst, role=role, mix=copy.deepcopy(mix), sections=sections, human_ms=k.pop('human_ms', 8), **k)
DEMO = json.load(open(f'{HERE}/../styles/jazz_lounge/jazz_lounge.json')); D = {t['name']: t['mix'] for t in DEMO['tracks']}
def mixed(m, **k): m = copy.deepcopy(m); m.update(k); return m
M = {'sax': mixed(D['sax'], level=-18.5), 'clar': {'eq': [['hp', 180, .7], ['peak', 2400, 1, 1]], 'level': -19.5, 'pan': -.12, 'sends': {'plate': .2, 'room': .1}}, 'tromb': mixed(D['trombone'], level=-23), 'piano': mixed(D['piano'], level=-24.5), 'bass': mixed(D['bass'], level=-18), 'kit': mixed(D['kit'], level=-23, eq=[['hp', 40, .7], ['peak', 400, 1, -2.5], ['highshelf', 7000, .7, -5]]),
     'vibes': {'eq': [['hp', 250, .7], ['peak', 3000, 1, -1]], 'level': -26, 'pan': .32, 'sends': {'plate': .25, 'hall': .1}}, 'trump': {'eq': [['hp', 200, .7], ['peak', 1200, 1, -1.5], ['peak', 2800, 1, 1]], 'comp': {'thresh_db': -22, 'ratio': 2.5, 'attack': .01, 'release': .15}, 'level': -19, 'pan': .05, 'sends': {'plate': .2, 'hall': .06}},
     'strings': {'eq': [['hp', 260, .7], ['peak', 900, 1, -1.5]], 'width': 1.3, 'level': -29, 'sends': {'hall': .25}}}
def score(title, tempo, key, mood, sections, form, tracks, motif):
    return dict(title=title, brief=dict(style='jazz_lounge', cue='base_loop', key=key, tempo=tempo, meter=4, length_s=round(sum(sections[f]['bars'] for f in form) * 240 / tempo), mood=mood, no=DEMO['brief']['no'], motif=motif, notes='swing is written on a triplet grid'), tempo=tempo, meter=4, key=key, loop=True, motifs={'main': motif}, sections=sections, form=form,
                groove=dict(swing=0.0, human_ms=8, vel_sd=.05), mix=DEMO['mix'], master=dict(preset='bright', lufs=-16.0, ceiling=-1.0), tracks=tracks)
sec = lambda *c: dict(bars=len(c), chords=list(c))
RIDE = 'x..o.gx..o.g'; COMP = [[0, .55, .6], [1.67, .3, .52], [4.67, .3, .56], [6.0, .55, .58], [7.67, .3, .58]]
comp = lambda k=1, r=('F3', 'A4'), v=4: dict(type='comp', range=list(r), voices=v, bars=2, anticipate=True, strum=.006, rhythm=[[a, b, round(c * k, 3)] for a, b, c in COMP])
# ---- option 1: the veil ----
A, B, A2 = sec('Dm7', 'Dm7', 'Gm7', 'A7', 'Dm7', 'Bb7', 'A7', 'Dm7'), sec('Gm7', 'C7', 'Fmaj7', 'Bbmaj7', 'Em7b5', 'A7', 'Dm7', 'A7'), sec('Dm7', 'Dm7', 'Gm7', 'A7', 'Dm7', 'Bb7', 'A7', 'Dm7')
HA = 'D4 1 F4 l A4! s G#4 l A4 s+1 | - 1 F4 l E4, s D4 2 | G4 1 Bb4 l D5! s C#5 l D5 s+1 | - 1 Bb4 l A4, s G4 1 E4 1 | D4 1 F4 l A4! s G#4 l A4 s+1 | - 1 D5 l C5 s Bb4 1 Ab4 1 | G4 1 E4 l C#4 s E4 2 | D4 1+l - s+2'
HA2 = 'D4 1 F4 l A4! s G#4 l A4 s+1 | - 1 F4 l E4, s D4 2 | G4 1 Bb4 l D5! s C#5 l D5 s+1 | - 1 E5 l D5 s C#5 1 A4 1 | F5! 1+l D5 s A4 1 F4 1 | - 1 F5 l D5 s Bb4 1 Ab4 1 | G4 1 E4 l C#4 s E4 2 | D4 1+l - s+2'
HB = 'D5 1+l C5 s Bb4 1 G4 1 | E5! 1+l D5 s C5 2 | C5 1+l Bb4 s A4 1 F4 1 | D5 2+l - s+1 | G4 1 Bb4 1 D5 1 E5! 1 | C#5 1+l Bb4 s A4 2 | F4 1 A4 1 D5 2 | E5! 1+l C#5 s A4 1 G4 1'
veil = score('Seven Dead Husbands - the veil', 104, 'D minor', 'a glamorous widow at her window, a drink in hand: sultry, unhurried, a little wicked; a small real jazz band', {'A': A, 'B': B, 'A2': A2}, ['A', 'B', 'A2'], [
 track('sax', 'tenor_sax', {'A': 'hook', 'B': 'counter', 'A2': 'hook'}, M['sax'], {'A': notes(N(HA, .8)), 'B': notes([[3, 1.0, 'F4', L, .66], [3, 1.67, 'E4', S, .6], [3, 2, 'D4', 1.8, .68], [7, 2, 'C#4', 1.8, .64]]), 'A2': notes(N(HA2, .86))}, legato=True, expression=True, human_ms=10),
 track('clarinet', 'clarinet', {'B': 'hook', 'A2': 'counter'}, M['clar'], {'B': notes(N(HB, .82)), 'A2': notes([[1, 2, 'A5', L, .6], [1, 2.67, 'G5', S, .56], [1, 3, 'F5', .9, .62], [3, 0, 'G5', .9, .6], [5, 0, 'D5', .9, .6], [7, 2, 'F5', L, .64], [7, 2.67, 'E5', S, .58], [7, 3, 'D5', .9, .64]])}, legato=True, expression=True, human_ms=10),
 track('piano', 'grand_piano', 'harmony', M['piano'], {'A': dict(type='comp', range=['F3', 'A4'], voices=3, strum=.02, rhythm=[[0, 3.4, .42]]), 'B': comp(1.0), 'A2': comp(1.2)}),
 track('trombone', 'trombone', 'counter', M['tromb'], {'A2': notes([[0, 0, 'D3', 3.6, .7], [1, 0, 'F3', 3.6, .72], [2, 0, 'Bb2', 3.6, .72], [3, 0, 'C#3', 3.6, .74], [4, 0, 'D3', 3.6, .78], [5, 0, 'Ab2', 3.6, .8], [6, 0, 'G2', 3.6, .78], [7, 0, 'A2', 3.4, .72]])}, legato=True, expression=True),
 track('strings', 'violins', 'harmony', M['strings'], {'B': dict(type='pad', range=['A4', 'F5'], voices=2, v=.5, overlap=.1), 'A2': dict(type='pad', range=['F4', 'D5'], voices=2, v=.62, overlap=.1)}),
 track('vibes', 'vibes', 'colour', M['vibes'], {'A': notes([[1, 2, 'A4', 1.9, .5], [1, 2, 'C5', 1.9, .48], [3, 3, 'C#5', .9, .5], [7, 2, 'F5', L, .56], [7, 2.67, 'A5', S, .5], [7, 3, 'D6', .9, .54]]), 'A2': notes([[1, 0, 'F5', 1.8, .52], [3, 3, 'G5', .9, .52], [5, 2, 'F5', 1.9, .56], [7, 0, 'A5', 1.8, .56]])}),
 track('bass', 'bass_pizz', 'foundation', M['bass'], {'A': notes(walk(A['chords'], .62, True)), 'B': notes(walk(B['chords'], .84)), 'A2': notes(walk(A2['chords'], .86))}, human_ms=5),
 track('kit', 'rock_kit', 'pulse', M['kit'], {'A': drums({'hh_pedal': '...x.....x..', 'snare_off': '......g..o.x'}, 8, hh_pedal='...o.....o..'), 'B': drums({'ride': 'x..o.gx.....', 'snare_off': '......o.ox.x', 'tom_lo': '..........o.'}, 8, ride=RIDE, hh_pedal='...x.....x..', xstick='.........o..', kick='g...........'), 'A2': drums({'ride': 'x..o.gx.....', 'snare_off': '........o.o.', 'kick': 'x.........g.'}, 8, ride=RIDE, hh_pedal='...x.....x..', xstick='...g.....o..', ghost='.....g......', kick='o.......g...')}, human_ms=6)],
 [[0, 1, 1, .82], [1, 3, L, .8], [1.67, 5, .33, .9], [2, '#4', L, .8], [2.67, 5, 1.33, .85]])
# ---- option 2: tiptoe ----
A, B, A2 = sec('Cm7', 'Cm7', 'Fm7', 'G7', 'Cm7', 'Ab7', 'G7', 'Cm7'), sec('Fm7', 'Bb7', 'Ebmaj7', 'Abmaj7', 'Dm7b5', 'G7', 'Cm7', 'G7'), sec('Cm7', 'Cm7', 'Fm7', 'G7', 'Cm7', 'Ab7', 'G7', 'Cm7')
TA = 'C5 l Eb5 s G5! 1 - 1 F#5 l G5 s | - 1 Eb5 l D5 s C5 1 - 1 | F5 l Ab5 s C6! 1 - 1 B5 l C6 s | - 1 Ab5 l G5 s F5 1 D5 1 | C5 l Eb5 s G5! 1 - 1 F#5 l G5 s | - 1 Eb5 l C5 s Ab4 1 Gb4 1 | F4 1 D4 l F4 s B4 1 D5 1 | C5! 1 - 3'
TA2 = 'C5 l Eb5 s G5! 1 - 1 F#5 l G5 s | - 1 Eb5 l D5 s C5 1 G5 1 | F5 l Ab5 s C6! 1 - 1 B5 l C6 s | - 1 Ab5 l G5 s F5 1 B5 1 | C6! l G5 s Eb5 1 - 1 D5 l Eb5 s | - 1 Eb5 l C5 s Ab4 1 C5 1 | B4 1 D5 l F5 s G5 1 B4 1 | C5! 1 - 3'
TB = 'C4 1 F4 l Ab4 s C5! 2 | D5 1+l C5 s Bb4 2 | Bb4 1 G4 l Bb4 s Eb5! 2 | C5 1+l - s+2 | F4 1 Ab4 1 C5 1 D5 1 | B4! 1+l Ab4 s G4 2 | Eb4 1 G4 1 C5 2 | D5! 1+l B4 s G4 2'
tip = score('Seven Dead Husbands - tiptoe', 118, 'C minor', 'sneaking past the coffins in heels: sly, playful, dry humour with cheeky silences; a small real jazz band', {'A': A, 'B': B, 'A2': A2}, ['A', 'B', 'A2'], [
 track('clarinet', 'clarinet', {'A': 'hook', 'B': 'counter', 'A2': 'hook'}, M['clar'], {'A': notes(N(TA, .82)), 'B': notes([[3, 2, 'Eb5', L, .66], [3, 2.67, 'D5', S, .6], [3, 3, 'C5', .9, .68], [7, 2, 'F5', L, .68], [7, 2.67, 'D5', S, .62], [7, 3, 'B4', .9, .68]]), 'A2': notes(N(TA2, .87))}, short={'inst': 'clarinet_stac', 'max_beats': .7}, legato=False, expression='winds', human_ms=7),
 track('trumpet', 'trumpet', {'B': 'hook'}, M['trump'], {'B': notes(N(TB, .78))}, legato=True, expression=True, short={'inst': 'trumpet_stac', 'max_beats': .36}),
 track('trombone', 'trombone', 'counter', M['tromb'], {'A': notes([[1, 3, 'G3', .9, .7], [3, 0, 'F3', .6, .7], [5, 0, 'C3', .6, .7], [7, 2, 'G3', L, .72], [7, 2.67, 'F#3', S, .66], [7, 3, 'F3', .9, .72]]), 'A2': notes([[1, 0, 'Eb3', .6, .72], [3, 0, 'F3', .6, .74], [5, 0, 'C3', .6, .74], [7, 2, 'G3', L, .76], [7, 2.67, 'B3', S, .7], [7, 3, 'C4', .9, .78]])}, legato=True, expression=True, short={'inst': 'trombone_stac', 'max_beats': .62}),
 track('piano', 'grand_piano', 'harmony', M['piano'], {'A': comp(.84, ('Eb3', 'G4'), 3), 'B': comp(1.0, ('F3', 'Bb4')), 'A2': comp(1.12, ('F3', 'Bb4'))}),
 track('bass', 'bass_pizz', 'foundation', M['bass'], {'A': notes(walk(A['chords'], .78, True)), 'B': notes(walk(B['chords'], .84)), 'A2': notes(walk(A2['chords'], .88))}, human_ms=5),
 track('kit', 'rock_kit', 'pulse', M['kit'], {'A': drums({'xstick': 'x..o.ox..o.o', 'kick': 'x...........'}, 8, hh_pedal='...x.....x..', xstick='.........x.g', kick='o.....g.....'), 'B': drums({'ride': 'x..o.gx.....', 'snare_off': '......o.ox.x', 'tom_lo': '..........o.'}, 8, ride=RIDE, hh_pedal='...x.....x..', xstick='.........o..', kick='g...........'), 'A2': drums({'ride': 'x..o.gx.....', 'snare_off': '......x..x.x', 'kick': 'x.........g.'}, 8, ride=RIDE, hh_pedal='...x.....x..', xstick='...o.....x.g', kick='x.....o.....')}, human_ms=6)],
 [[0, 1, L, .82], [.67, 3, .33, .8], [1, 5, 1, .9], [3, '#4', L, .8], [3.67, 5, .33, .85]])
# ---- the free spins: the parade home from the grave ----
A, B, A2 = sec('Gm', 'Gm', 'Cm', 'Cm', 'Gm', 'Eb7', 'D7', 'Gm'), sec('Bb', 'F7', 'Gm', 'D7', 'Eb', 'Cm7', 'D7', 'D7'), sec('Gm', 'Gm', 'Cm', 'Cm', 'Gm', 'Eb7', 'D7', 'Gm')
PA = 'G4 l Bb4 s D5! 1+l C5 s Bb4 1 | G4 1 D4 l F4 s G4 2 | C5 l Eb5 s G5! 1+l F5 s Eb5 1 | C5 1 G4 l Bb4 s C5 2 | D5 1 Bb4 l G4 s Bb4 1 D5 1 | Eb5! 1+l Db5 s Bb4 1 G4 1 | A4 1 C5 l D5 s F#5 2 | G5! 1+l - s+2'
PA2 = 'G4 l Bb4 s D5! 1+l C5 s Bb4 1 | G4 1 D4 l F4 s G4 1 D5 1 | C5 l Eb5 s G5! 1+l F5 s Eb5 1 | C5 1 G4 l C5 s Eb5 1 G5 1 | Bb5! 1+l G5 s D5 1 Bb4 1 | G5 1+l Eb5 s Bb4 1 Db5 1 | D5 1 F#5 l A5 s C5 1 A4 1 | G4! 1+l - s+2'
PB = 'D5 1 F5 1 Bb5! 2 | A5 1+l G5 s F5 1 C5 1 | D5 1 G5 1 Bb5 2 | A5! 1+l F#5 s D5 2 | Eb5 1 G5 1 Bb5 1 G5 1 | C6! 1+l Bb5 s G5 1 Eb5 1 | D5 1 F#5 1 A5 1 C6! 1 | A5 1+l F#5 s D5 2'
par = score('Seven Dead Husbands - the parade home', 152, 'G minor', 'a New Orleans funeral band marching home from the grave: brash, grinning, unstoppable; real horns and a parade snare', {'A': A, 'B': B, 'A2': A2}, ['A', 'B', 'A2'], [
 track('trumpet', 'trumpet', {'A': 'hook', 'B': 'counter', 'A2': 'hook'}, M['trump'], {'A': notes(N(PA, .84)), 'B': notes([[1, 2, 'A4', L, .7], [1, 2.67, 'C5', S, .66], [1, 3, 'F4', .9, .7], [3, 2, 'A4', L, .72], [3, 2.67, 'F#4', S, .66], [3, 3, 'D4', .9, .72], [7, 2, 'F#4', L, .76], [7, 2.67, 'A4', S, .7], [7, 3, 'C5', .9, .8]]), 'A2': notes(N(PA2, .9))}, legato=True, expression=True, short={'inst': 'trumpet_stac', 'max_beats': .36}),
 track('clarinet', 'clarinet', {'B': 'hook', 'A2': 'counter', 'A': 'counter'}, mixed(M['clar'], level=-20), {'A': notes([[1, 2, 'D5', L, .62], [1, 2.67, 'F5', S, .58], [1, 3, 'G5', .9, .66], [3, 2, 'G5', L, .64], [3, 2.67, 'Bb5', S, .6], [3, 3, 'C6', .9, .68], [7, 2, 'Bb5', L, .7], [7, 2.67, 'A5', S, .64], [7, 3, 'G5', .9, .7]]), 'B': notes(N(PB, .84)), 'A2': notes([[1, 0, 'Bb5', .9, .68], [1, 1, 'G5', 1.8, .66], [3, 0, 'G5', .9, .68], [3, 1, 'Eb5', .9, .66], [5, 0, 'Bb5', 1.8, .7], [7, 2, 'D6', L, .78], [7, 2.67, 'Bb5', S, .7], [7, 3, 'G5', .9, .78]])}, legato=True, expression=True),
 track('trombone', 'trombone', 'counter', mixed(M['tromb'], level=-21.5), {'A': notes([[3, 3, 'A3', .9, .7], [5, 0, 'Eb3', 2.6, .78, {'bend': -2}], [6, 0, 'D3', 2.6, .78], [7, 2, 'F3', L, .78], [7, 2.67, 'F#3', S, .76], [7, 3, 'A3', .9, .82]]), 'B': notes([[0, 0, 'Bb2', 1.8, .76], [1, 0, 'A2', 1.8, .76], [2, 0, 'G2', 1.8, .78], [3, 0, 'F#3', 1.8, .78], [4, 0, 'Eb3', 1.8, .78], [5, 0, 'C3', 1.8, .78], [6, 0, 'D3', 1.8, .82], [7, 0, 'D3', 1.8, .84]]), 'A2': notes([[0, 0, 'G3', 1.6, .84], [1, 3, 'B3', .9, .8], [2, 0, 'C4', 1.6, .86], [3, 3, 'A3', .9, .8], [4, 0, 'G3', 1.6, .84], [5, 0, 'Eb3', 2.6, .88, {'bend': -2}], [6, 0, 'D3', 2.6, .88], [7, 2, 'G3', 1.6, .88]])}, legato=True, expression=True),
 track('piano', 'grand_piano', 'harmony', mixed(M['piano'], level=-23.5), {x: dict(type='comp', range=['G3', 'Bb4'], voices=3 if x == 'A' else 4, strum=.006, rhythm=[[1, .4, .66 * k], [3, .4, .7 * k]] + ([[3.67, .25, .55 * k]] if x != 'A' else [])) for x, k in (('A', .6), ('B', .95), ('A2', 1.25))}),
 track('bass', 'bass_pizz', 'foundation', M['bass'], {'A': notes(walk(A['chords'], .7, True)), 'B': notes(walk(B['chords'], .86)), 'A2': notes(walk(A2['chords'], .95))}, human_ms=5),
 track('tuba', 'tuba', 'foundation', {'eq': [['hp', 40, .7]], 'level': -25, 'sends': {'room': .12}}, {'B': notes(walk(B['chords'], .8, True)), 'A2': notes(walk(A2['chords'], .9, True))}),
 track('kit', 'rock_kit', 'pulse', mixed(M['kit'], level=-20.5), {'A': drums({'snare_off': 'x.xx.xx.xxxx', 'kick': 'x.....x.....'}, 8, snare_off='g.og.go..o.g', kick='o.....o.....'), 'B': drums({'snare_off': 'x.xx.xx.xxxx', 'tom_lo': '......x..x.x', 'kick': 'x.....x.....'}, 8, ride=RIDE, snare_off='g.go.go..x.g', kick='x.....x.....', hh_pedal='...x.....x..'), 'A2': drums({'snare_off': 'x.xx.xx.xxxx', 'kick': 'x.....x..x.x'}, 8, ride='x..x.ox..x.o', snare_off='o.gx.gx..x.o', kick='x....ox....x', hh_pedal='...x.....x..')}, human_ms=6)],
 [[0, 1, L, .84], [.67, 3, .33, .82], [1, 5, 1.67, .92], [2.67, 4, .33, .78], [3, 3, 1, .8]])
for n, s in (('base_veil', veil), ('base_tiptoe', tip), ('bonus', par)): json.dump(s, open(f'{HERE}/{n}.json', 'w'), indent=1)
