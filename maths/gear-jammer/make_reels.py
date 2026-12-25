"""Reel strips, from the weights the fast model (proto2.c) was tuned with: python make_reels.py"""
import csv, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
PAY = {"H1": 5.2, "H2": 6.2, "H3": 7.4, "H4": 8.6, "L1": 11.6, "L2": 12.4, "L3": 13.2, "L4": 14.0, "L5": 14.8}
RICH = {"H1": 16, "H2": 13, "H3": 9, "H4": 7, "L1": 6, "L2": 5}
SETS = {"BR0": (PAY, 6, 8), "FR4": (PAY, 0, 31), "FR5": (PAY, 0, 53), "FR6": (PAY, 0, 22), "WCAP": (RICH, 0, 60), "LOAD": (PAY, 0, 40),
        "HELL": ({"X": 1}, 0, 545)}  # weights, bonus symbols a reel, loaded wilds over all six
N = 270
for name, (w, s, loads) in SETS.items():
    rng = random.Random(f"20261225-{name}")
    strips = []
    for reel in range(6):
        out = rng.choices(list(w), list(w.values()), k=N)
        at = []
        while len(at) < s:
            i = rng.randrange(N)
            if all(min(abs(i - j), N - abs(i - j)) > 8 for j in at):
                at.append(i); out[i] = "S"
        free = [i for i in range(N) if out[i] != "S"]
        for i in rng.sample(free, loads // 6 + (reel in rng.sample(range(6), 6)[: loads % 6])):
            out[i] = "W"
        strips.append(out)
    with open(os.path.join(HERE, "reels", name + ".csv"), "w", newline="") as f:
        csv.writer(f).writerows(zip(*strips))
