"""Writes the reel strips. Run once; the CSVs are the source of truth afterwards.

BR0  main game: all symbols, a few wilds on reels 2-5, bonus symbols on every reel
FR0  the bonus and the one-spin features: paying symbols only (her spells make the wilds)
HR0  Max Brew: high symbols only
"""
import csv, random

random.seed(20261224)
REELS, LENGTH = 6, 150
PAY = {"H1": 7, "H2": 8, "H3": 10, "H4": 11, "L1": 13, "L2": 14, "L3": 14, "L4": 15, "L5": 15}
HIGH = {"H1": 3, "H2": 4, "H3": 5, "H4": 6}


def strip(weights, specials):
    pool = [s for s, w in weights.items() for _ in range(w)]
    out = []
    while len(out) < LENGTH - sum(specials.values()):
        sym = random.choice(pool)
        out += [sym] * random.choices([1, 2, 3], [55, 33, 12])[0]  # short stacks
    out = out[: LENGTH - sum(specials.values())]
    for sym, count in specials.items():
        for _ in range(count):
            while True:  # never two of the same special on one reel's window
                at = random.randrange(len(out) + 1)
                near = [(at + d) % (len(out) + 1) for d in range(-6, 7)]
                if not any(0 <= i < len(out) and out[i] == sym for i in near):
                    out.insert(at, sym)
                    break
    return out


def write(name, reels):
    with open(f"reels/{name}.csv", "w", newline="") as f:
        csv.writer(f).writerows(zip(*reels))


write("BR0", [strip(PAY, {"S": 3, **({"W": 2} if reel in (1, 2, 3, 4) else {})}) for reel in range(REELS)])
write("FR0", [strip(PAY, {}) for _ in range(REELS)])
write("HR0", [strip(HIGH, {}) for _ in range(REELS)])
