"""What each bonus size pays on average straight off the reels, from the simulated books: prints the numbers for AVG in
game_optimization.py. Run from the math-sdk folder after the simulation:  python games/dnl_bad_ink/measure.py"""
import csv, json, os
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library")
for mode in ("base", "boost", "blood", "crown", "attack", "spins", "maxh", "swarm", "super", "mystery"):
    f = f"{LIB}/lookup_tables/lookUpTable_{mode}.csv"
    if not os.path.exists(f): continue
    wins = {int(r[0]): int(r[2]) / 100 for r in csv.reader(open(f))}
    tiers = {}
    for rec in json.load(open(f"{LIB}/forces/force_record_{mode}.json")):
        have = {s["name"]: str(s["value"]) for s in rec["search"]}
        if have.get("symbol") == "scatter": tiers.setdefault(have.get("kind"), set()).update(rec["bookIds"])
    allw = sorted(wins.values()); n = len(allw)
    line = f"{mode:8} {n:6} rounds, mean {sum(allw)/n:9.2f}x, median {allw[n//2]:8.2f}x, zero {sum(w == 0 for w in allw)/n:5.1%}, >=5000x {sum(w >= 5000 for w in allw)/n:6.2%}, max-win {sum(w >= 50000 for w in allw)/n:6.2%}"
    for kind, ids in sorted(tiers.items()):
        w = sorted(wins[i] for i in ids if wins[i] < 50000)
        if w: line += f" | {kind} bonus symbols: {len(w)} rounds, mean {sum(w)/len(w):8.1f}x, median {w[len(w)//2]:7.1f}x"
    print(line)
