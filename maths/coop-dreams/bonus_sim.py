"""Coop Dreams: first-pass simulation of the egg bonus (client idea, 28 Dec 2026). Not the Math SDK game yet.

Every egg that lands on a tile doubles the multiplier behind it: x2, x4, x8 ... up to CAP. A wheel egg spins the wheel.
When the spins run out, every marked tile flips a coin, one by one, and the coin pays its value times its tile.
  python3 maths/coop-dreams/bonus_sim.py [rounds]
"""
import sys
import numpy as np
N = int(sys.argv[1]) if len(sys.argv) > 1 else 400_000
CELLS, SPINS, MAXWIN = 20, 6, 25_000
rng = np.random.default_rng(28)
COINS = np.array([.2, .5, 1, 2, 5, 10, 25, 100, 500])                 # x bet; the last four are the four "jackpot" coins

def play(n, start_tiles, start_step, p, wheel, cap, odds, extra_at=3, extra=1):
    """step 0 = no egg yet, 1 = x2, 2 = x4 ...; returns win, steps, spins played, wheel spins"""
    step = np.zeros((n, CELLS), np.int8)
    order = rng.random((n, CELLS)).argsort(1)
    step[order < start_tiles] = start_step
    left = np.full(n, SPINS); played = np.zeros(n, int); wheels = np.zeros(n, int)
    while (left > 0).any():
        on = left > 0
        eggs = (rng.random((n, CELLS)) < p) & on[:, None]
        step += eggs
        left -= on; played += on
        left += on & (eggs.sum(1) >= extra_at) * extra
        w = on & (rng.random(n) < wheel); wheels += w
        r = rng.random(n)
        left += np.where(w & (r < .40), 2, 0)                                   # +2 spins
        shower = w & (r >= .40) & (r < .75)                                      # egg shower: 5 eggs on random tiles
        step += ((rng.random((n, CELLS)).argsort(1) < 5) & shower[:, None])
        allup = w & (r >= .75)                                                   # every marked tile doubles
        step += (step > 0) & allup[:, None]
        np.minimum(step, cap, out=step)
    coin = rng.choice(COINS, size=(n, CELLS), p=odds)
    win = (coin * np.where(step > 0, 2.0 ** step, 0)).sum(1)
    return np.minimum(win, MAXWIN), step, played, wheels

def odds_for(tilt):
    """coin odds: small coins common; tilt moves the average"""
    o = np.array([46, 28, 15, 7.5, 2.6, .7, .17, .025, .0025]) * COINS ** tilt
    return o / o.sum()

def tune(target, **k):
    lo, hi = -1.5, 1.2
    for _ in range(18):
        mid = (lo + hi) / 2
        m = play(60_000, odds=odds_for(mid), **k)[0].mean()
        lo, hi = (mid, hi) if m < target else (lo, mid)
    return mid

if __name__ == '__main__':
    for cap in (12, 7, 5):
        print(f'\n=== tile cap x{2 ** cap}')
        for name, cost, k in [('Bonus, 6 eggs', 100, dict(start_tiles=6, start_step=1, p=.09, wheel=.10)),
                              ('Super, tiles start x8', 250, dict(start_tiles=7, start_step=3, p=.09, wheel=.12)),
                              ('Top, whole board x4', 500, dict(start_tiles=20, start_step=2, p=.10, wheel=.15))]:
            t = tune(cost * .967, cap=cap, **k)
            w, s, pl, wh = play(N, odds=odds_for(t), cap=cap, **k)
            q = np.quantile(w, [.1, .5, .9])
            tail = lambda x: (w >= x).mean() * 100
            print(f'{name:24s} cost {cost:4d} rtp {w.mean()/cost*100:5.1f}% median {q[1]:6.1f}x 10%..90% {q[0]:.0f}-{q[2]:.0f}x beat cost {(w > cost).mean()*100:4.1f}% '
                  f'spins {pl.mean():.1f} wheel in {(wh>0).mean()*100:.0f}% best tile x{2.0**np.median(s.max(1)):.0f} (x128+ {(s.max(1)>=7).mean()*100:.1f}%) '
                  f'>=1000 1in {1/max(1e-9,tail(1000)/100):.0f} >=5000 {tail(5000):.3f}% >=10000 {tail(10000):.4f}% max {tail(MAXWIN):.4f}% sd/cost {w.std()/cost:.2f} '
                  f'from40x {w[w>=40*cost].sum()/w.sum()*100:.0f}% avgcoin {(odds_for(t)*COINS).sum():.2f}')
