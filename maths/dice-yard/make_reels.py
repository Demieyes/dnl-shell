"""Reel strips for Dice Yard: python make_reels.py. No eggs on them (the round places its eggs); wilds on reels 2-4."""
import csv, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
N = 200
PAY = {"H1": 9, "H2": 11, "H3": 13, "H4": 15, "L1": 18, "L2": 20, "L3": 21, "L4": 23, "L5": 24}


def strip(reel, rng, wilds=7, clump=0.16):
    out = rng.choices(list(PAY), PAY.values(), k=N)
    for i in range(1, N):
        if rng.random() < clump:
            out[i] = out[i - 1]
    if reel in (1, 2, 3):
        for i in range(wilds):
            out[(i * N // wilds + rng.randrange(12)) % N] = "W"
    return out


if __name__ == "__main__":
    rng = random.Random(20261228)
    with open(os.path.join(HERE, "reels", "BR0.csv"), "w", newline="") as f:
        csv.writer(f).writerows(zip(*[strip(r, rng) for r in range(5)]))
