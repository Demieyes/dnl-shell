"""What each group of rounds pays straight off the reels: python games/dnl_ribbit_ronin/measure.py (after the simulation),
or as the players get it, by weight:                   python games/dnl_ribbit_ronin/measure.py weighed (after weigh.py)."""
import csv, os, sys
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
if "weighed" in sys.argv:
    print()
    for mode in ("base", "boost", "blood", "crown", "attack", "spins", "maxh", "swarm", "super", "mystery"):
        crit = {r[0]: r[1] for r in csv.reader(open(f"{LIB}/lookup_tables/lookUpTableSegmented_{mode}.csv"))}
        rows = [(int(r[2]) / 100, int(r[1]), crit[r[0]]) for r in csv.reader(open(f"{LIB}/publish_files/lookUpTable_{mode}_0.csv"))]
        for name in [None, *dict.fromkeys(c for _, _, c in rows)]:
            g = sorted((x, w) for x, w, c in rows if name in (None, c)); all_ = sum(w for _, w in g); at, q = 0, {}
            for x, w in g:
                at += w
                for p in (.1, .5, .9, .99):
                    if p not in q and at >= p * all_: q[p] = x
            odds = lambda edge: (lambda s: f"1 in {all_ / s:,.0f}" if s else "never")(sum(w for x, w in g if x >= edge))
            print(f"{mode:8}{name or 'ALL':9} 10% {q[.1]:7.1f}  mid {q[.5]:7.1f}  90% {q[.9]:7.1f}  99% {q[.99]:8.1f}   500x {odds(500)}   1,000x {odds(1000)}   5,000x {odds(5000)}   10,000x {odds(10000)}   25,000x {odds(25000)}   max {odds(50000)}")
