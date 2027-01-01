"""Writes the reel strips. Run once; the CSVs are the source of truth afterwards.

BR0  main game: paying symbols, bonus symbols on every reel, a few wilds on reels 2 to 5
FG0  free spins: mostly high symbols and nothing stacked, so a cut into paper animals pays by its cuts and the bonus multiplier
FR0  the one-spin features: paying symbols and a few wilds, no bonus symbols
HR0  Max Frog: high symbols only
"""
import csv, random, os

LENGTH = 120
PAY = {"H1": 5, "H2": 6, "H3": 7, "H4": 8, "L1": 11, "L2": 12, "L3": 12, "L4": 13, "L5": 13}
HIGH = {"H1": 3, "H2": 4, "H3": 5, "H4": 6}
SPEC = {
    "BR0": {"weights": PAY, "scatters": 3, "wilds": 2, "stacks": (85, 13, 2)},
    "FR0": {"weights": PAY, "scatters": 0, "wilds": 2, "stacks": (85, 13, 2)},
    "FG0": {"weights": {"H1": 5, "H2": 8, "H3": 13, "H4": 16, "L1": 7, "L2": 6, "L3": 6, "L4": 6, "L5": 6}, "scatters": 0, "wilds": 1, "stacks": (100, 0, 0)},
    "HR0": {"weights": HIGH, "scatters": 0, "wilds": 0},
}


def strip(weights, specials, rng, stacks=(55, 33, 12)):
    pool = [s for s, w in weights.items() for _ in range(w)]
    out = []
    while len(out) < LENGTH - sum(specials.values()):
        sym = rng.choice(pool)
        out += [sym] * rng.choices([1, 2, 3], stacks)[0]
    out = out[: LENGTH - sum(specials.values())]
    for sym, count in specials.items():
        for _ in range(count):
            # specials are never within six positions of the same special, so one reel shows at most one
            while True:
                at = rng.randrange(len(out) + 1)
                near = [(at + d) % (len(out) + 1) for d in range(-6, 7)]
                if not any(0 <= i < len(out) and out[i] == sym for i in near):
                    out.insert(at, sym)
                    break
    return out


def reels(name, spec=None):
    spec = {**SPEC[name], **(spec or {})}
    rng = random.Random(f"20270101{name}")
    out = []
    for reel in range(6):
        specials = {}
        if spec["scatters"]:
            specials["S"] = spec["scatters"]
        if spec["wilds"] and reel in (1, 2, 3, 4):
            specials["W"] = spec["wilds"]
        out.append(strip(spec["weights"], specials, rng, spec.get("stacks", (55, 33, 12))))
    return out


def write(name, strips):
    os.makedirs("reels", exist_ok=True)
    with open(f"reels/{name}.csv", "w", newline="") as f:
        csv.writer(f).writerows(zip(*strips))


if __name__ == "__main__":
    import sys
    for name in sys.argv[1:] or SPEC:
        write(name, reels(name))
