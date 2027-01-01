"""What each group of rounds pays straight off the reels: python games/dnl_ribbit_ronin/measure.py (after the simulation)."""
import csv, os
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library")
for mode in ("base", "boost", "blood", "crown", "attack", "spins", "maxh", "swarm", "super", "mystery"):
    f = f"{LIB}/lookup_tables/lookUpTable_{mode}.csv"
    if not os.path.exists(f): continue
    crit = {r[0]: r[1] for r in csv.reader(open(f"{LIB}/lookup_tables/lookUpTableSegmented_{mode}.csv"))}
    g = {}
    for r in csv.reader(open(f)): g.setdefault(crit[r[0]], []).append(int(r[2]) / 100)
    for name, w in g.items():
        w.sort(); n = len(w); q = lambda p: w[int(p * (n - 1))]
        print(f"{mode:8}{name:9}{n:7} mean {sum(w)/n:9.2f}  10% {q(.1):8.1f}  mid {q(.5):8.1f}  90% {q(.9):8.1f}  99% {q(.99):9.1f}  top {w[-1]:9.1f}  zero {sum(x == 0 for x in w)/n:5.1%}  >=1000 {sum(x >= 1000 for x in w)/n:6.2%} >=5000 {sum(x >= 5000 for x in w)/n:6.2%}")
