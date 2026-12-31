"""Sets how often each simulated round comes up, so that every mode returns exactly 96.70%. Used in place of the SDK's
optimiser for this game (31 Dec 2026): that one met the return by cutting the bonuses off at about 370x, so a regular bonus paid
1,000x once in 5,000. Here one smooth lean is applied inside a group, weight = (win + c) ^ -a, with `a` solved so the group's average is the
one asked for, and the bonuses are told how often to pay 1,000x or more (HUGE).

Run from the math-sdk folder after the simulation:  python games/dnl_full_service/weigh.py
then                                                python games/dnl_full_service/run.py publish nosims noopt
"""
import csv, math, os

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library")
RTP, TOTAL, CAP = 0.967, 2**50, 25000.0

# per mode: its cost, and per group of rounds (criteria): share of the return, average win. How often = share x cost / average.
# "basegame" is every plain spin that pays, its average set by the hit rate; "0" is what is left.
MODES = {
    "base": (1, {"wincap": (0.012, CAP), "royal": (0.07, 1900), "super": (0.09, 370), "freegame": (0.40, 125)}, 0.285),
    "boost": (3, {"wincap": (0.012, CAP), "royal": (0.09, 1900), "super": (0.14, 370), "freegame": (0.535, 125)}, 0.30),
    "swarm": (100, {"wincap": (0.020, CAP)}, "freegame"),
    "super": (300, {"wincap": (0.028, CAP)}, "super"),
    "double": (250, {"wincap": (0.020, CAP)}, "special"),
    "triple": (1000, {"wincap": (0.030, CAP)}, "special"),
}
# How often a bonus (or special spin) pays 1,000x or more. (Dylan, 31 Dec 2026: "massive wins for players". The return is Engine's
# ceiling either way, so every one of these is paid for by the smaller rounds of the same group.)
HUGE = {"freegame": 1 / 45, ("base", "freegame"): 1 / 25, ("boost", "freegame"): 1 / 25, "super": 1 / 9.5, ("double", "special"): 1 / 22}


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
    """Rounds of 1,000x or more come up `huge` of the time, among themselves as the reels give them; the rest lean to fill the average."""
    if not huge:
        return lean(wins, average)
    big = [x for x in wins if x >= 1000]
    top = [(x + 1500) ** -1 for x in big]  # (a mild lean, or a handful of 10,000x rounds would eat it all)
    s = sum(top)
    mean = sum(v * x for v, x in zip(top, big)) / s
    low, a = lean([x for x in wins if x < 1000], (average - huge * mean) / (1 - huge))
    b, l = iter(top), iter(low)
    return [next(b) / s * huge if x >= 1000 else next(l) * (1 - huge) for x in wins], a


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
