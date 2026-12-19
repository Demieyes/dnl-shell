"""Writes the reel strips. Run once; the CSVs are the source of truth afterwards.

BR0  main game: paying symbols, potions (W) on reels 2-5, bonus symbols (S) on every reel, the Cauldron (C) on reels 2-5
FR0  Pouring spins and feature spins: paying symbols only (potions are placed by the game)
HR0  the Max feature: high symbols only
"""
import csv, random

random.seed(20261219)
LENGTH = 120
PAY = {"H1": 5, "H2": 6, "H3": 7, "H4": 8, "L1": 11, "L2": 12, "L3": 12, "L4": 13, "L5": 13}
HIGH = {"H1": 3, "H2": 4, "H3": 5, "H4": 6}


def strip(weights, specials):
    pool = [s for s, w in weights.items() for _ in range(w)]
    out = []
    while len(out) < LENGTH - sum(specials.values()):
        sym = random.choice(pool)
        out += [sym] * random.choices([1, 2, 3, 4], [30, 35, 25, 10])[0]  # stacks so lines connect often
    out = out[: LENGTH - sum(specials.values())]
    for sym, count in specials.items():
        for _ in range(count):
            # a special is never within five positions of the same special, so one reel shows at most one
            while True:
                at = random.randrange(len(out) + 1)
                near = [(at + d) % (len(out) + 1) for d in range(-5, 6)]
                if not any(0 <= i < len(out) and out[i] == sym for i in near):
                    out.insert(at, sym)
                    break
    return out


def write(name, reels):
    with open(f"reels/{name}.csv", "w", newline="") as f:
        csv.writer(f).writerows(zip(*reels))


write("BR0", [strip(PAY, {"S": 3, **({"W": 4, "C": 1} if reel >= 1 else {})}) for reel in range(5)])
write("FR0", [strip(PAY, {}) for _ in range(5)])
write("HR0", [strip(HIGH, {}) for _ in range(5)])
