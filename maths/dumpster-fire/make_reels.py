"""Write the reel strips for Dumpster Fire (7 reels). Run from this folder: python make_reels.py"""
import csv, os, random
random.seed(20261212)
HERE = os.path.dirname(os.path.abspath(__file__))
N = 240
def strip(weights, scatters, cans, gap=9):
    syms = [s for s, w in weights.items() for _ in range(w)]
    out = [random.choice(syms) for _ in range(N)]
    # short runs of the same symbol make clumps, which pay-anywhere needs
    for i in range(1, N):
        if random.random() < 0.10: out[i] = out[i - 1]
    def place(sym, count):
        placed, tries = 0, 0
        while placed < count and tries < 5000:
            tries += 1
            i = random.randrange(N)
            if all(out[(i + d) % N] not in ("S", "M") for d in range(-gap, gap + 1)):
                out[i] = sym; placed += 1
    place("S", scatters); place("M", cans)
    return out
BASE = {"H1": 5, "H2": 7, "H3": 9, "H4": 11, "L1": 13, "L2": 14, "L3": 15, "L4": 16, "L5": 17}
FREE = {"H1": 6, "H2": 8, "H3": 10, "H4": 12, "L1": 13, "L2": 14, "L3": 15, "L4": 15, "L5": 16}
RICH = {"H1": 14, "H2": 12, "H3": 6, "H4": 4, "L1": 3, "L2": 2}
def write(name, weights, scatters, cans):
    reels = [strip(weights, scatters, cans) for _ in range(7)]
    with open(os.path.join(HERE, "reels", name + ".csv"), "w", newline="") as f:
        csv.writer(f).writerows(zip(*reels))
write("BR0", BASE, 5, 3)
write("FR0", FREE, 3, 7)
write("WCAP", RICH, 2, 12)
print("reels written")
