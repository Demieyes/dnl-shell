"""Reel strips for Dumpster Fire (7 reels). Run from this folder: python make_reels.py

Every set is written from SETS below: symbol weights, how many bonus symbols (S) and petrol cans (M) per
strip, and `clump`, the chance a stop repeats the one above it (pay-anywhere needs clumps; more clumps,
more wins and more tumbles)."""
import csv, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
N = 240
FLAT = {"H1": 5, "H2": 7, "H3": 9, "H4": 11, "L1": 13, "L2": 14, "L3": 15, "L4": 16, "L5": 17}
SETS = {
    "BR0": dict(weights={"H1": 8, "H2": 9, "H3": 10, "H4": 11, "L1": 12, "L2": 12, "L3": 12, "L4": 12, "L5": 12}, scatters=5, cans=3, clump=0.06),
    "FR0": dict(weights={"H1": 6, "H2": 8, "H3": 10, "H4": 12, "L1": 13, "L2": 14, "L3": 15, "L4": 15, "L5": 16}, scatters=3, cans=8, clump=0.13),
    "FR1": dict(weights={"H1": 6, "H2": 8, "H3": 10, "H4": 12, "L1": 13, "L2": 14, "L3": 15, "L4": 15, "L5": 16}, scatters=3, cans=10, clump=0.24),
    "FR2": dict(weights={"H1": 6, "H2": 8, "H3": 10, "H4": 12, "L1": 13, "L2": 14, "L3": 15, "L4": 15, "L5": 16}, scatters=3, cans=12, clump=0.22),
    "WCAP": dict(weights={"H1": 14, "H2": 12, "H3": 6, "H4": 4, "L1": 3, "L2": 2}, scatters=2, cans=12, clump=0.10),
}

def strip(weights, scatters, cans, clump, rng, gap=9):
    syms = [s for s, w in weights.items() for _ in range(w)]
    out = [rng.choice(syms) for _ in range(N)]
    for i in range(1, N):
        if rng.random() < clump: out[i] = out[i - 1]
    def place(sym, count):
        placed, tries = 0, 0
        while placed < count and tries < 5000:
            tries += 1
            i = rng.randrange(N)
            if all(out[(i + d) % N] not in ("S", "M") for d in range(-gap, gap + 1)):
                out[i] = sym; placed += 1
    place("S", scatters); place("M", cans)
    return out

def reels(name, spec=None, seed=20261212):
    spec = spec or SETS[name]
    rng = random.Random(f"{seed}-{name}")
    return [strip(spec["weights"], spec["scatters"], spec["cans"], spec["clump"], rng) for _ in range(7)]

def write(name, strips):
    with open(os.path.join(HERE, "reels", name + ".csv"), "w", newline="") as f:
        csv.writer(f).writerows(zip(*strips))

if __name__ == "__main__":
    for name in SETS: write(name, reels(name))
    print("reels written:", ", ".join(SETS))
