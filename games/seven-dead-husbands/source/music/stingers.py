"""Seven Dead Husbands: the wins, played by the same band as the songs, in D minor. Nine short cues that grow with the win, plus the bonus calls.
Run after compose.py: env/bin/python scores/seven_dead_husbands_pack/stingers.py"""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from compose import M, N, DEMO, L, S, mixed
notes = lambda ns, **k: dict(type='notes', notes=ns, **k)
def tr(name, inst, mix, sections, role='hook', **k): return dict(name=name, inst=inst, role=role, mix=copy.deepcopy(mix), sections=sections, human_ms=5, **k)
K = dict(legato=True, expression=True); R = dict(release_s=.9)
def cue(name, tempo, bars, chords, trumpet=None, sax=None, tromb=None, clar=None, bass=None, kit=None, piano=None, end=None, tail=1.2, fade=.7, max_s=12, lufs=-15):
    """`end`: [beats in the last bar, trumpet, sax, trombone, clarinet] the band's last held chord, hit together"""
    sec, form = {'H': dict(bars=bars, chords=chords)}, ['H']; t = []; b0 = bars
    if end: sec['E'] = dict(bars=1, chords=['Dm']); form = ['H', 'E'] if bars else ['E']
    if not bars: del sec['H']
    def line(name, inst, mix, text, last, short=None, role='hook'):
        s = {}
        if text and bars: s['H'] = notes(N(text, .88))
        if last: s['E'] = notes([[0, 0, last, end[0], .96]], **R)
        if s: t.append(tr(name, inst, mix, s, role, **K, **({'short': dict(inst=short, max_beats=.4)} if short else {})))
    e = end or [0] + [None] * 4
    line('trumpet', 'trumpet', M['trump'], trumpet, e[1], 'trumpet_stac'); line('sax', 'tenor_sax', mixed(M['sax'], level=-21), sax, e[2], 'tenor_sax_stac', 'counter'); line('trombone', 'trombone', mixed(M['tromb'], level=-20), tromb, e[3], 'trombone_stac', 'counter'); line('clarinet', 'clarinet', mixed(M['clar'], level=-21), clar, e[4], 'clarinet_stac', 'counter')
    s = {}
    if bass and bars: s['H'] = notes(N(bass, .88))
    if end: s['E'] = notes([[0, 0, 'D2', end[0], .95]], **R)
    if s: t.append(tr('bass', 'bass_pizz', M['bass'], s, 'foundation'))
    s = {}
    if kit and bars: s['H'] = dict(type='drums', grid=12, lanes=kit)
    if end: s['E'] = dict(type='drums', grid=12, lanes={'kick': 'X...........', 'snare_off': 'x...........', 'crash' if end[0] > 1.5 else 'ride': 'x...........'})
    if s: t.append(tr('kit', 'rock_kit', mixed(M['kit'], level=-20), s, 'pulse'))
    s = {}
    if piano and bars: s['H'] = dict(type='comp', range=['F3', 'C5'], voices=4, strum=.006, rhythm=piano)
    if end: s['E'] = notes([[0, 0, p, end[0], .85] for p in ('D3', 'A3', 'D4', 'F4', 'A4')], **R)
    if s: t.append(tr('piano', 'grand_piano', mixed(M['piano'], level=-21), s, 'harmony'))
    json.dump(dict(title=f'Seven Dead Husbands - {name}', tempo=tempo, meter=4, key='D minor', loop=False, tail_s=tail, fade_s=fade, max_s=max_s, start_beat=0, sections=sec, form=form, groove=dict(human_ms=5, vel_sd=.04), mix=copy.deepcopy(DEMO['mix']), master=dict(preset='bright', lufs=lufs, ceiling=-1.5), tracks=t), open(f'{HERE}/st_{name}.json', 'w'), indent=1)
P2 = [[0, .5, .8], [1.67, .3, .74], [3, .5, .8]]; PAR = dict(snare_off='x.go.gx..o.x', kick='x.....x.....', ride='x..x.xx..x.x'); ROLL = dict(snare_off='x.xx.xx.xxxx', kick='x.....x..x.x')
# small wins: a short word from one or two horns
cue('winlow', 150, 1, ['Dm'], sax='F4 l D4 s - 3', bass='D2 1 - 3', max_s=1.1, tail=.5, fade=.3, lufs=-20)
cue('win', 150, 1, ['Dm'], trumpet='A4 l D5! s+1 - 2', sax='F4 l A4 s+1 - 2', bass='A2 l D2 s+1 - 2', max_s=1.5, tail=.6, fade=.4, lufs=-17)
cue('winover', 150, 1, ['Dm'], trumpet='A4 l C5 s D5! 1+l - s+1', sax='F4 l A4 s F4 1+l - s+1', tromb='D3 l F3 s D3 1+l - s+1', bass='D2 1 D2 1+l - s+1', kit=dict(snare_off='x..xx.......', kick='x...........'), max_s=2.0, tail=.8, fade=.5, lufs=-16)
# the ladder
cue('tier1', 152, 1, ['Dm'], 'A4 l C5 s D5 1 F5! l D5 s A5 1', 'F4 l A4 s A4 1 A4 l F4 s D5 1', 'D3 1 A3 1 D3 1 C#3 1', None, 'D2 1 F2 1 A2 1 C#3 1', PAR, P2, [2, 'D5', 'F4', 'D3', None], max_s=3.6)
cue('tier2', 152, 2, ['Dm', 'A7'], 'D5 l F5 s A5! 1+l G5 s F5 1 | E5 l G5 s C#5 1 E5 1 A5! 1', 'A4 2 D5 2 | C#5 2 A4 1 C#5 1', 'D3 1+l E3 s F3 2 | A2 1+l B2 s C#3 2', None, 'D2 1 F2 1 A2 1 F2 1 | A2 1 G2 1 E2 1 C#3 1', PAR, P2, [3, 'D5', 'F4', 'D3', 'A5'], max_s=5.4, tail=1.5)
cue('tier3', 156, 3, ['Dm', 'Gm', 'A7'], 'D5 l F5 s A5! 1+l G5 s F5 1 | G5 l Bb5 s D5 1 Bb5! 1+l A5 s | G5 1 E5 l G5 s C#5 1 E5 1', 'A4 2 D5 2 | Bb4 2 D5 2 | C#5 2 A4 2', 'D3 2 F3 2 | G3 2 Bb2 2 | A2 2 C#3 2', 'D6 1 - 1 A5 l D6 s F5 1 | D6 1 - 1 G5 l Bb5 s D6 1 | C#6 2 A5 1 G5 1', 'D2 1 F2 1 A2 1 F#2 1 | G2 1 Bb2 1 D3 1 Bb2 1 | A2 1 G2 1 E2 1 C#3 1', PAR, P2, [4, 'D5', 'A4', 'D3', 'D6'], max_s=7.2, tail=1.8, fade=1.0, lufs=-14)
cue('tier4', 160, 4, ['Dm', 'Gm', 'Bb', 'A7'], 'D5 l F5 s A5! 1+l G5 s F5 1 | G5 l Bb5 s D5 1 Bb5! 1+l G5 s | F5 l D5 s Bb5 1 A5 1 F5 1 | E5 l G5 s A5! 1 G5 l E5 s C#5 1', 'A4 2 D5 2 | Bb4 2 D5 2 | D5 2 Bb4 2 | C#5 2 A4 1 G4 1', 'D3 1+l E3 s F3 2 | G3 2 Bb2 2 | Bb2 1+l C3 s D3 2 | A2 2 C#3 2', 'D6 1 A5 l D6 s F5 2 | D6 1 Bb5 l D6 s G5 2 | D6 1 F5 l Bb5 s D6 2 | C#6 1 A5 l C#6 s E5 1 A5 1', 'D2 1 F2 1 A2 1 F#2 1 | G2 1 Bb2 1 D3 1 C3 1 | Bb2 1 D3 1 F2 1 G#2 1 | A2 1 G2 1 E2 1 C#3 1', PAR, P2 + [[2.33, .3, .6]], [4, 'A5', 'A4', 'D3', 'D6'], max_s=8.6, tail=2, fade=1.2, lufs=-13.6)
cue('tier5', 164, 6, ['Dm', 'Gm', 'Bb', 'A7', 'Gm', 'A7'], 'D5 l F5 s A5! 1+l G5 s F5 1 | G5 l Bb5 s D5 1 Bb5! 1+l G5 s | F5 l D5 s Bb5 1 A5 1 F5 1 | E5 l G5 s A5! 1 G5 l E5 s C#5 1 | G5 1 Bb5! 1+l A5 s G5 1 | A5 1 C#5 l E5 s G5 1 A5! 1', 'A4 2 D5 2 | Bb4 2 D5 2 | D5 2 Bb4 2 | C#5 2 A4 2 | D5 2 Bb4 2 | C#5 2 E5 2', 'D3 1+l E3 s F3 2 | G3 2 Bb2 2 | Bb2 1+l C3 s D3 2 | A2 2 C#3 2 | G3 1+l F3 s D3 2 | C#3 2 A2 2', 'D6 1 A5 l D6 s F5 2 | D6 1 Bb5 l D6 s G5 2 | D6 1 F5 l Bb5 s D6 2 | C#6 1 A5 l C#6 s E5 2 | D6 1 G5 l Bb5 s D6 2 | C#6 1 E5 l A5 s C#6 1 E6 1', 'D2 1 F2 1 A2 1 F#2 1 | G2 1 Bb2 1 D3 1 C3 1 | Bb2 1 D3 1 F2 1 G#2 1 | A2 1 G2 1 E2 1 F#2 1 | G2 1 D3 1 Bb2 1 G#2 1 | A2 1 E2 1 G2 1 C#3 1', PAR, P2 + [[2.33, .3, .6]], [4, 'A5', 'F5', 'D3', 'F6'], max_s=11.5, tail=2.2, fade=1.4, lufs=-13.4)
cue('max', 168, 8, ['Dm', 'Gm', 'C7', 'F', 'Bb', 'Gm', 'A7', 'A7'], 'D5 l F5 s A5! 1+l G5 s F5 1 | G5 l Bb5 s D5 1 Bb5! 1+l G5 s | E5 l G5 s C6! 1+l Bb5 s G5 1 | A5 1 F5 l A5 s C6 2 | D5 l F5 s Bb5! 1+l A5 s F5 1 | G5 1 Bb5 l A5 s G5 1 Bb5 1 | A5 l G5 s E5 l G5 s A5 l C#5 s E5 1 | A5! 1 G5 l A5 s Bb5 1 C6! 1', 'A4 2 D5 2 | Bb4 2 D5 2 | C5 2 E5 2 | F4 2 A4 2 | D5 2 Bb4 2 | D5 2 G4 2 | C#5 2 A4 2 | C#5 2 E5 2', 'D3 1+l E3 s F3 2 | G3 2 Bb2 2 | C3 1+l D3 s E3 2 | F3 2 C3 2 | Bb2 1+l C3 s D3 2 | G3 2 Bb2 2 | A2 2 C#3 2 | E3 2 G3 2', 'D6 1 A5 l D6 s F5 2 | D6 1 Bb5 l D6 s G5 2 | E6 1 C6 l E6 s G5 2 | F6 1 C6 l A5 s F5 2 | D6 1 F5 l Bb5 s D6 2 | D6 1 G5 l Bb5 s D6 2 | C#6 1 E5 l A5 s C#6 2 | E6 1 C#6 l E6 s E6 2', 'D2 1 F2 1 A2 1 F#2 1 | G2 1 Bb2 1 D3 1 B2 1 | C3 1 G2 1 Bb2 1 E2 1 | F2 1 A2 1 C3 1 A2 1 | Bb2 1 D3 1 F2 1 F#2 1 | G2 1 D3 1 Bb2 1 G#2 1 | A2 1 G2 1 E2 1 G2 1 | A2 1 B2 1 C#3 1 C#3 1', PAR, P2 + [[2.33, .3, .6]], [4, 'A5', 'F5', 'D3', 'F6'], max_s=14.5, tail=2.6, fade=1.6, lufs=-13.2)
# the coffins are in: a low drum and brass call that opens into the parade; all seven: a fast climb; the end of the bonus: a wink
cue('trigger', 132, 2, ['Dm', 'A7'], 'D5! 1 - l A4 s D5 l F5 s A5! 1 | G5 1 E5 l C#5 s E5! 2', 'A4 1 - l F4 s A4 l D5 s F5 1 | C#5 2 A4 2', 'D3 1 - 1 D3 1 F3 1 | A2 2 C#3 2', None, 'D2 1 - 1 D2 1 F2 1 | A2 2 C#3 2', ROLL, P2, None, max_s=4.4, tail=1.0, fade=.6, lufs=-14.5)
cue('family', 176, 1, ['A7'], 'A4 l C#5 s E5 l G5 s A5 l Bb5 s C6! 1', 'C#4 l E4 s G4 l A4 s C#5 1 E5 1', 'A2 2 C#3 2', 'E5 l G5 s A5 l C#6 s E6 2', 'A2 1 B2 1 C#3 2', ROLL, None, [2, 'D5', 'A4', 'D3', 'D6'], max_s=3.4, tail=1.0, fade=.6)
cue('bonusend', 120, 2, ['Gm', 'A7'], 'G4 1 Bb4 l D5 s F5! 1+l E5 s | D5 l C#5 s E5 1 C#5 l A4 s G4 1', 'D4 2 G4 2 | G4 2 E4 2', 'G3 2 Bb2 2 | A2 2 C#3 2', None, 'G2 1 Bb2 1 D3 1 Bb2 1 | A2 1 G2 1 E2 1 C#3 1', dict(ride='x..o.gx..o.g', xstick='...o.....o..'), P2, [3, 'D5', 'F4', 'D3', 'A5'], max_s=7, tail=1.6, fade=1.0)
cue('reply', 150, 1, ['Dm'], trumpet='A4 s D5! l+1 - 2', tromb='F3 s D3 l+1 - 2', max_s=1.3, tail=.4, fade=.3, lufs=-17)
