"""Reel strips for God of Dice (6 reels). Run from this folder: python make_reels.py

Every set is written from SETS: symbol weights, how many bonus symbols (S) per strip, how many S on all six in the bonuses (`dice`: each is a die to grab), and
`clump`, the chance a stop repeats the one above it (pay-anywhere needs clumps: more clumps, more wins and
more tumbles)."""
import csv, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
N = 240
PAY = {"H1": 6, "H2": 8, "H3": 10, "H4": 12, "L1": 13, "L2": 14, "L3": 15, "L4": 16, "L5": 17}
HOT = {"H1": 7, "H2": 8, "H3": 9, "H4": 9, "L1": 8, "L2": 5}
SETS = {
    "BR0": dict(weights=PAY, scatters=4, dice=0, clump=0.24),
    "FR0": dict(weights=PAY, scatters=0, dice=8, clump=0.20),
    "FR1": dict(weights=PAY, scatters=0, dice=11, clump=0.34),
    "HR0": dict(weights=PAY, scatters=0, dice=0, clump=0.30),
    "HOT": dict(weights=HOT, scatters=0, dice=12, clump=0.52),
    "HOTH": dict(weights=HOT, scatters=0, dice=0, clump=0.52),
    # (at least 6 symbols, or something always has 8 on the board and a spin never ends)
    "WCAP": dict(weights={"H1": 20, "H2": 6, "H3": 6, "H4": 6, "L1": 6, "L2": 6, "L3": 5}, scatters=0, dice=8, clump=0.5),
    "HCAP": dict(weights={"H1": 75, "H2": 12, "H3": 9, "H4": 8, "L1": 6, "L2": 6, "L3": 6}, scatters=0, dice=0, clump=0.6),
}


def strip(weights, scatters, clump, rng, dice=0, gap=8):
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
            if out[i] not in ("S", "D") and all(out[(i + d) % N] != sym for d in range(-gap, gap + 1)):
                out[i] = sym
                placed += 1
    place("S", scatters)
    place("S", dice)
    return out


def reels(name, spec=None, seed=20261226):
    spec = spec or SETS[name]
    rng = random.Random(f"{seed}-{name}")
    share = [spec["dice"] // 6 + (i % 6 < spec["dice"] % 6) for i in (0, 3, 1, 4, 2, 5)]
    return [strip(spec["weights"], spec["scatters"], spec["clump"], rng, share[r]) for r in range(6)]


def write(name, strips):
    with open(os.path.join(HERE, "reels", name + ".csv"), "w", newline="") as f:
        csv.writer(f).writerows(zip(*strips))


if __name__ == "__main__":
    for name in SETS:
        write(name, reels(name))
    print("reels written:", ", ".join(SETS))
