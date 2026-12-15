"""Reel strips for the DNL scatter template (6 reels). Run from this folder: python make_reels.py

Every set is written from SETS: symbol weights, how many bonus symbols (S) and bombs (M) per strip, and
`clump`, the chance a stop repeats the one above it (pay-anywhere needs clumps: more clumps, more wins and
more tumbles). Super bonus symbols (Z) are never on the strips: the maths turns some bonus symbols into
super ones when a bonus starts."""
import csv, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
N = 240
PAY = {"H1": 6, "H2": 8, "H3": 10, "H4": 12, "L1": 13, "L2": 14, "L3": 15, "L4": 16, "L5": 17}
SETS = {
    "BR0": dict(weights=PAY, scatters=4, bombs=3, clump=0.10),
    "FR0": dict(weights=PAY, scatters=2, bombs=10, clump=0.15),
    "FR1": dict(weights=PAY, scatters=2, bombs=14, clump=0.18),
    "FR2": dict(weights=PAY, scatters=2, bombs=16, clump=0.21),
    "AR0": dict(weights=PAY, scatters=0, bombs=0, clump=0.30),
    "HR0": dict(weights={"H1": 7, "H2": 8, "H3": 9, "H4": 10, "L1": 9, "L2": 9, "L3": 9}, scatters=0, bombs=0, clump=0.10),
    "WCAP": dict(weights={"H1": 14, "H2": 12, "H3": 8, "H4": 6, "L1": 3}, scatters=1, bombs=12, clump=0.12),
}


def strip(weights, scatters, bombs, clump, rng, gap=8):
    syms = [s for s, w in weights.items() for _ in range(w)]
    out = [rng.choice(syms) for _ in range(N)]
    for i in range(1, N):
        if rng.random() < clump:
            out[i] = out[i - 1]

    def place(sym, count):
        placed, tries = 0, 0
        while placed < count and tries < 5000:
            tries += 1
            i = rng.randrange(N)
            if all(out[(i + d) % N] not in ("S", "M") for d in range(-gap, gap + 1)):
                out[i] = sym
                placed += 1
    place("S", scatters)
    place("M", bombs)
    return out


def reels(name, spec=None, seed=20261215):
    spec = spec or SETS[name]
    rng = random.Random(f"{seed}-{name}")
    return [strip(spec["weights"], spec["scatters"], spec["bombs"], spec["clump"], rng) for _ in range(6)]


def write(name, strips):
    with open(os.path.join(HERE, "reels", name + ".csv"), "w", newline="") as f:
        csv.writer(f).writerows(zip(*strips))


if __name__ == "__main__":
    for name in SETS:
        write(name, reels(name))
    print("reels written:", ", ".join(SETS))
