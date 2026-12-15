"""Captain Squawk: the count-up and the small wins as clear, punchy hits, nothing that rings (Dylan, 15 Dec 2026: "clear,
impactful sounds, no lingering chime or twang"). LLMdB's own count-up strikes coins and sparkles on every 16th; this one
is drums and short brass only: a muted frame-drum tick on the 8ths, a kick and chest thump on the beat, and a short
trombone stab climbing the D minor chord. The end, the small win and the bigger small win are kicks, stomps and brass
stabs that stop dead.

    env/bin/python scores/captain_squawk_pack/sfx_count.py out/packs/captain_squawk
writes audio/countup_loop_1.wav, countup_end_1.wav, win_tier_1_1.wav, win_tier_2_1.wav into the pack (and judges each).
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
from llmdb.pack import profile as profile_mod  # noqa: E402
from llmdb.pack.build import _judge, _write, ceiling  # noqa: E402
from llmdb import dsp, fxchain  # noqa: E402
from llmdb.dsp import SR  # noqa: E402
from llmdb.pack.layers import place, finish, lv, circular, finish_loop, clip_len, decay  # noqa: E402

p = profile_mod.load(os.path.join(HERE, 'profile.json'))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'out', 'squawk_count')


def stab(m, vel, secs=0.2):
    """A trombone stab cut short (no ring)."""
    return clip_len(decay(p.note('brass', m, vel), 0.25), secs, fade=0.05)


def low(m, vel, secs=0.3):
    return clip_len(decay(p.note('low_brass', m, vel), 0.3), secs, fade=0.06)


def hit(role, vel, secs=0.35):
    return clip_len(decay(p.hit(role, vel), 0.3), secs, fade=0.05)


def cannon(dur=1.1, seed=0, size=1.0):
    """A ship's cannon: a sharp powder crack, a deep boom diving from 110 to 32 Hz, and a short smoky rumble. Pure
    synthesis (llmdb dsp only), short enough to sit under a win; size scales the boom."""
    t = np.arange(int(dur * SR)) / SR
    g = np.random.default_rng(seed)
    f = 32 + 78 * np.exp(-t / 0.07)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.22 * size))
    rumble = fxchain.svf(g.uniform(-1, 1, len(t)), 'lp', 180, 0.7) * np.exp(-t / (0.35 * size))
    rumble /= np.max(np.abs(rumble)) + 1e-9
    crack = fxchain.svf(g.uniform(-1, 1, len(t)), 'bp', 1800, 0.8) * np.exp(-t / 0.012)
    crack /= np.max(np.abs(crack)) + 1e-9
    body = fxchain.svf(g.uniform(-1, 1, len(t)), 'bp', 600, 0.6) * np.exp(-t / 0.09)
    body /= np.max(np.abs(body)) + 1e-9
    x = np.tanh(3.0 * (boom + 0.6 * rumble + 0.9 * body)) / np.tanh(3.0) + 0.7 * crack
    n = int(0.01 * SR)
    x[:n] *= np.linspace(0, 1, n) ** 0.5
    x[-int(0.15 * SR):] *= np.linspace(1, 0, int(0.15 * SR)) ** 2
    return dsp.to_stereo(x * 0.9)


def countup_loop():
    """One bar (3 beats at 138 BPM), seamless: tick on the 8ths, thump on the beats, a stab climbing D F A."""
    e8 = p.beat / 2
    climb = [p.deg(1, 3), p.deg(3, 3), p.deg(5, 3)]
    parts = []
    for k in range(4 * p.meter):  # a muted frame-drum tick on every 16th: the count running
        parts.append((k * e8 / 2, hit('roll', 0.8 if k % 2 == 0 else 0.6, 0.3), -12 if k % 2 == 0 else -15, 0.3 * (-1) ** k))
    for k in range(2 * p.meter):
        at = k * e8
        on = k % 2 == 0
        if on:
            b = k // 2
            parts.append((at, hit('skin_low', 0.7 if b == 0 else 0.55, 0.25), -10 if b == 0 else -14, 0))
            parts.append((at, hit('wood', 0.6, 0.18), -16, 0.15))
            parts.append((at, stab(climb[b], 0.62 + 0.06 * b, 0.2), -8, -0.1))
            parts.append((at, low(climb[0] - 12, 0.6, 0.25), -10, 0))
    # a soft pickup tick on the last 16th that rings into the downbeat, so the loop never sits in dead silence
    parts.append((p.bar - p.beat / 4, clip_len(decay(p.hit('roll', 0.5), 0.7), 0.5, fade=0.1), -22, 0.2))
    x = circular(p.bar, parts)
    return finish_loop(x, -8.0, eq=[('hp', 60, 0.7), ('highshelf', 5000, 0.7, -3.0)], verb='room', verb_mix=0.06)


def countup_end():
    """The landing: kick, stomp and chest together, a tuba root and a trombone D minor stab, gone in a second."""
    parts = [(0, cannon(1.0, 1, 0.9), -6, 0), (0, hit('skin_low', 0.95, 0.5), -5, 0), (0, hit('skin_slap', 0.85, 0.4), -9, -0.2),
             (0, hit('wood', 0.8, 0.3), -10, 0.2), (0, low(p.deg(1, 2), 0.85, 0.45), -4, 0)]
    for k, m in enumerate(p.triad(3)):
        parts.append((0, stab(m, 0.85, 0.32), -5, (k - 1) * 0.3))
    parts.append((0, stab(p.deg(8, 3), 0.85, 0.32), -6, 0))
    return finish(place(1.0, parts, fade=0.25), -12.5, 0.15, 'room', 0.08, eq=[('highshelf', 5000, 0.7, -3.0)])


def win_small(big=False):
    """A small win: a thump and one stab (under the bet), or a kick-stomp and a two-stab heave up to the high D."""
    if not big:
        parts = [(0, hit('skin_low', 0.7, 0.35), -6, 0), (0, hit('wood', 0.65, 0.25), -12, 0.2),
                 (0, stab(p.deg(5, 3), 0.7, 0.24), -6, -0.1)]
        return finish(place(0.7, parts, fade=0.25), -14.0, 0.12, 'room', 0.06, eq=[('highshelf', 5000, 0.7, -3.0)])
    b = p.beat / 2
    parts = [(0, hit('skin_low', 0.85, 0.4), -4, 0), (0, hit('skin_slap', 0.75, 0.3), -10, -0.2),
             (0, stab(p.deg(5, 3), 0.75, 0.2), -6, -0.1), (0, low(p.deg(1, 2), 0.75, 0.25), -6, 0),
             (b, cannon(0.9, 2, 0.7), -8, 0), (b, hit('skin_low', 0.9, 0.45), -5, 0), (b, hit('wood', 0.8, 0.3), -9, 0.2),
             (b, stab(p.deg(8, 3), 0.85, 0.3), -5, 0.1), (b, stab(p.deg(5, 3), 0.8, 0.3), -7, -0.2)]
    return finish(place(1.0, parts, fade=0.25), -12.5, 0.15, 'room', 0.08, eq=[('highshelf', 5000, 0.7, -3.0)])


def broadside(n=3):
    """Cannons firing one after another (bonus trigger: three; wild: one), each a little different, with a stomp."""
    parts = []
    for k in range(n):
        at = k * p.beat * 0.75
        parts += [(at, cannon(1.2, 10 + k, 1.0 + 0.15 * k), -4 + k, (k - (n - 1) / 2) * 0.4), (at, hit('skin_slap', 0.8, 0.3), -12, 0)]
    if n > 1:  # the crew answers: the motif's climb as brass stabs on the last shot
        end = (n - 1) * p.beat * 0.75
        parts += [(end + 0.05, stab(p.deg(1, 3), 0.85, 0.28), -6, -0.2), (end + 0.05, stab(p.deg(5, 3), 0.85, 0.28), -7, 0.2),
                  (end + 0.05, low(p.deg(1, 2), 0.85, 0.4), -5, 0)]
    return finish(place(0.6 + n * p.beat * 0.75 + 0.6, parts, fade=0.3), -11.0 if n > 1 else -12.5, 0.2, 'room', 0.1)


JOBS = [('bonus_trigger_1', lambda: broadside(3), 'win', False), ('wild_land_1', lambda: broadside(1), 'sfx', False),
        ('countup_loop_1', countup_loop, 'sfx', True), ('countup_end_1', countup_end, 'win', False),
        ('win_tier_1_1', lambda: win_small(False), 'win', False), ('win_tier_2_1', lambda: win_small(True), 'win', False)]
os.makedirs(os.path.join(OUT, 'audio'), exist_ok=True)
os.makedirs(os.path.join(OUT, 'mp3'), exist_ok=True)
bad = 0
for name, fn, kind, loop in JOBS:
    x = ceiling(fn(), loop)
    _write(os.path.join(OUT, 'audio', name + '.wav'), x, os.path.join(OUT, 'mp3'))
    r, fails, warns = _judge(x, kind, loop, (p.tonic_pc, p.mode))
    bad += bool(fails)
    print(f"{name:16s} {'FAIL' if fails else 'look' if warns else 'ok'}  {len(x) / 48000:.2f}s  {'; '.join(fails + warns)[:200]}")
sys.exit(1 if bad else 0)
