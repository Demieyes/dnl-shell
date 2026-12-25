"""Reel strips, from the weights the fast model (proto.c) was tuned with: python make_reels.py"""
import csv, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
PAY = {"H1": 5.2, "H2": 6.2, "H3": 7.4, "H4": 8.6, "L1": 11.6, "L2": 12.4, "L3": 13.2, "L4": 14.0, "L5": 14.8}
RICH = {"H1": 16, "H2": 13, "H3": 9, "H4": 7, "L1": 6, "L2": 5}
SETS = {"BR0": (PAY, 7), "FR0": (PAY, 0), "WCAP": (RICH, 0)}
N = 270
for name, (w, s) in SETS.items():
    rng = random.Random(f"20261225-{name}")
    strips = []
    for _ in range(6):
        out = rng.choices(list(w), list(w.values()), k=N)
        at = []
        while len(at) < s:
            i = rng.randrange(N)
            if all(min(abs(i - j), N - abs(i - j)) > 8 for j in at):
                at.append(i); out[i] = "S"
        strips.append(out)
    with open(os.path.join(HERE, "reels", name + ".csv"), "w", newline="") as f:
        csv.writer(f).writerows(zip(*strips))
