"""Sets how often each simulated round comes up, so that every mode returns exactly 96.70%. Used in place of the SDK's optimiser (as in
Full Service): inside a group of rounds one smooth lean is applied, weight = (win + c) ^ -a, with `a` solved so that the group's average is
the one asked for.

Run from the math-sdk folder after the simulation:  python games/dnl_ribbit_ronin/weigh.py
then                                                python games/dnl_ribbit_ronin/run.py finish
"""
import csv, os

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library")
RTP, TOTAL, CAP = 0.967, 2**50, 50000.0

# per mode: its cost, and per group of rounds (criteria): share of the return, average win. How often = share x cost / average.
# The last item is either the chance that a plain spin pays ("basegame" takes what is left of the return; "0" is the rest of the spins),
# or the name of the group that takes everything left.
MODES = {
    "base": (1, {"wincap": (0.003, CAP), "royal": (0.04, 1900), "super": (0.07, 350), "freegame": (0.34, 112), "cut": (0.12, 3.0), "gold": (0.18, 19)}, 0.24),
    "boost": (3, {"wincap": (0.003, CAP), "royal": (0.08, 1900), "super": (0.16, 360), "freegame": (0.45, 112), "cut": (0.06, 3.0), "gold": (0.11, 20)}, 0.24),
    "blood": (6, {"wincap": (0.004, CAP), "royal": (0.30, 1900), "super": (0.54, 370), "cut": (0.03, 3.1), "gold": (0.05, 20)}, 0.26),
    "crown": (20, {"wincap": (0.007, CAP), "royal": (0.865, 1850), "cut": (0.04, 5), "gold": (0.025, 24)}, 0.40),
    "attack": (250, {"wincap": (0.010, CAP)}, "special"),
    "spins": (1000, {"wincap": (0.005, CAP)}, "special"),
    "maxh": (2000, {"wincap": (0.004, CAP)}, "special"),
    "swarm": (100, {"wincap": (0.010, CAP)}, "freegame"),
    "super": (300, {"wincap": (0.010, CAP)}, "super"),
    "mystery": (500, {"wincap": (0.010, CAP), "royal": (0.544, 1700), "super": (0.304, 380)}, "freegame"),
}
# How often a bonus pays 1,000x or more, and how often a golden cut pays 500x or more in one main-game spin, and how often a one-spin feature pays 5,000x or more (Engine's risk check allows 5%): (chance, from).
HUGE = {"gold": (1 / 180, 500), "freegame": (1 / 85, 1000), "super": (1 / 30, 1000), "royal": (1 / 22, 5000),
        ("attack", "special"): (1 / 110, 2500), ("spins", "special"): (0.022, 5000), ("maxh", "special"): (0.040, 5000)}


def lean(wins, average):
    c = 0.3 * average

    def mean(a):
        w = [(x + c) ** -a for x in wins]
        return sum(v * x for v, x in zip(w, wins)) / sum(w)

    lo, hi = -2.0, 8.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mean(mid) > average else (lo, mid)
    w = [(x + c) ** -lo for x in wins]
    s = sum(w)
    return [v / s for v in w], lo


def shape(wins, average, huge):
    """`huge` is (chance, from): rounds of `from` or more come up that often, among themselves as the reels give them; the rest lean to fill the average."""
    if not huge:
        return lean(wins, average)
    huge, edge = huge
    big = [x for x in wins if x >= edge]
    top = [(x + 1500) ** -1.4 for x in big]  # (a mild lean, or a handful of 10,000x rounds would eat it all)
    s = sum(top)
    mean = sum(v * x for v, x in zip(top, big)) / s
    low, a = lean([x for x in wins if x < edge], (average - huge * mean) / (1 - huge))
    b, l = iter(top), iter(low)
    return [next(b) / s * huge if x >= edge else next(l) * (1 - huge) for x in wins], a


for mode, (cost, groups, rest) in MODES.items():
    rows = [(int(r[0]), int(r[2])) for r in csv.reader(open(f"{LIB}/lookup_tables/lookUpTable_{mode}.csv"))]
    crit = {int(r[0]): r[1] for r in csv.reader(open(f"{LIB}/lookup_tables/lookUpTableSegmented_{mode}.csv"))}
    win = {i: cents / 100 for i, cents in rows}
    left = RTP - sum(share for share, _ in groups.values())
    plan = {name: (share * cost / avg, avg) for name, (share, avg) in groups.items()}
    if isinstance(rest, str):  # a bought bonus: all other rounds are that bonus
        chance = 1 - sum(p for p, _ in plan.values())
        plan[rest] = (chance, left * cost / chance)
    else:
        paying = rest
        plan["basegame"] = (paying, left * cost / paying)
        plan["0"] = (1 - sum(p for p, _ in plan.values()), 0)
    group = lambda i: "0" if crit[i] == "basegame" and win[i] == 0 else crit[i]  # a plain spin that paid nothing is a zero round
    weight = {i: 0 for i, _ in rows}
    for name, (chance, avg) in plan.items():
        ids = [i for i, _ in rows if (group(i) == name)]
        w, a = shape([win[i] for i in ids], avg, HUGE.get((mode, name), HUGE.get(name))) if name not in ("wincap", "0") else ([1 / len(ids)] * len(ids), 0)
        for i, v in zip(ids, w):
            weight[i] = max(1, round(v * chance * TOTAL))
        print(f"{mode:6} {name:9} {len(ids):6} rounds  1 in {1 / chance:>12,.1f}  average {avg:8.2f}x  lean {a:.3f}")
    total = sum(weight.values())
    print(f"{mode:6} return {sum(weight[i] * win[i] for i in win) / total / cost:.6%}")
    with open(f"{LIB}/publish_files/lookUpTable_{mode}_0.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([i, weight[i], cents] for i, cents in rows)
