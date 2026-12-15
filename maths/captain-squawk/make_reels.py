"""Writes the reel strips. Run once; the CSVs are the source of truth afterwards.

BR0  main game: paying symbols, wilds on reels 2-4, bonus chests on every reel, gold coins on every
     reel, Squawk the parrot on reel 5 only (he grabs the coins showing)
FR0  free spins and feature spins: paying symbols, wilds on reels 2-4, coins and parrots on every reel
HR0  Max Squawk spin: high symbols only (the parrots and coins are placed by the game)
BR1  Squawk's Call plain spins: as BR0 with more coins, and the parrot more often on reel 5
CR0  the max-win route of the free spins: coins and parrots landing often
"""
import csv, random, os

LENGTH = 120
PAY = {"H1": 5, "H2": 6, "H3": 7, "H4": 8, "L1": 11, "L2": 12, "L3": 12, "L4": 13, "L5": 13}
HIGH = {"H1": 3, "H2": 4, "H3": 5, "H4": 6}
# per reel (0-based): how many of each special go on the strip
SPEC = {
    "BR0": {"weights": PAY, "spaced": {"S": 3}, "wild_reels": (1, 2, 3), "W": 3, "loose": lambda r: {"C": 4, **({"P": 3} if r == 4 else {})}},
    "FR0": {"weights": PAY, "spaced": {}, "wild_reels": (1, 2, 3), "W": 2, "loose": lambda r: {"C": 6, "P": 2}},
    "HR0": {"weights": HIGH, "spaced": {}, "wild_reels": (), "W": 0, "loose": lambda r: {}},
    # Squawk's Call (20x): its plain spins carry more of its return, so more coins and parrots land
    "BR1": {"weights": PAY, "spaced": {"S": 3}, "wild_reels": (1, 2, 3), "W": 3, "loose": lambda r: {"C": 10, **({"P": 8} if r == 4 else {})}},
    "CR0": {"weights": PAY, "spaced": {}, "wild_reels": (), "W": 0, "loose": lambda r: {"C": 30, "P": 12}},
}


def strip(weights, spaced, loose, rng):
    pool = [s for s, w in weights.items() for _ in range(w)]
    n_special = sum(spaced.values()) + sum(loose.values())
    out = []
    while len(out) < LENGTH - n_special:
        sym = rng.choice(pool)
        out += [sym] * rng.choices([1, 2, 3], [85, 13, 2])[0]
    out = out[: LENGTH - n_special]
    for sym, count in spaced.items():
        for _ in range(count):
            # never within six positions of the same symbol, so one reel shows at most one
            while True:
                at = rng.randrange(len(out) + 1)
                near = [(at + d) % (len(out) + 1) for d in range(-6, 7)]
                if not any(0 <= i < len(out) and out[i] == sym for i in near):
                    out.insert(at, sym)
                    break
    for sym, count in loose.items():
        for _ in range(count):
            out.insert(rng.randrange(len(out) + 1), sym)
    return out


def reels(name):
    spec = SPEC[name]
    rng = random.Random(f"20261214{name}")
    out = []
    for reel in range(5):
        spaced = dict(spec["spaced"])
        if reel in spec["wild_reels"] and spec["W"]:
            spaced["W"] = spec["W"]
        out.append(strip(spec["weights"], spaced, spec["loose"](reel), rng))
    return out


if __name__ == "__main__":
    os.makedirs("reels", exist_ok=True)
    for name in SPEC:
        with open(f"reels/{name}.csv", "w", newline="") as f:
            csv.writer(f).writerows(zip(*reels(name)))
