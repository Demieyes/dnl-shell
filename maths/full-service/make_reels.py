"""Writes the reel strips. Run once; the CSVs are the source of truth afterwards. Every strip has EXACT symbol counts.

BR0  main game: paying symbols, the washer (W) on reels 2-5, tickets (S) on every reel; never a washer and a ticket in one view
FR0  Midnight Wash: paying symbols and the washer on reels 2-5, no tickets
SR0  the special spins: paying symbols only; the washers are placed on it (game_executables.place_washers)
SC0  their max-win rounds: SR0 with more sports cars
CR0  the max-win bonus: FR0 with more washers
"""
import csv, random

COUNT = {"H1": 6, "H2": 8, "H3": 10, "H4": 12, "L1": 15, "L2": 16, "L3": 16, "L4": 17, "L5": 17}
VIEW = 5  # specials stand at least this far apart


def strip(rnd, specials):
    left, stacks = dict(COUNT), []
    while any(left.values()):
        sym = rnd.choice([s for s, n in left.items() if n])
        k = min(left[sym], rnd.choices([1, 2, 3], [55, 33, 12])[0])
        left[sym] -= k
        stacks.append([sym] * k)
    for _ in range(500):  # no two stacks of the same symbol side by side
        rnd.shuffle(stacks)
        if all(stacks[i][0] != stacks[i - 1][0] for i in range(len(stacks))):
            break
    out = [s for st in stacks for s in st]
    want = [s for s, n in specials.items() for _ in range(n)]
    rnd.shuffle(want)
    if want:
        gap = (len(out) + len(want)) / len(want)
        assert gap > VIEW, "too many specials on one reel"
        for i, sym in enumerate(want):
            out.insert(int(i * gap) + rnd.randrange(max(1, int(gap) - VIEW)), sym)
    return out


def write(name, reels):
    n = min(map(len, reels))
    with open(f"reels/{name}.csv", "w", newline="") as f:
        csv.writer(f).writerows(zip(*[r[:n] for r in reels]))


if __name__ == "__main__":
    rnd = random.Random(20261231)
    write("BR0", [strip(rnd, {"S": 3, "W": 1} if reel else {"S": 3}) for reel in range(5)])
    write("FR0", [strip(rnd, {"W": (0, 6, 6, 1, 1)[reel]} if reel else {"H4": 2}) for reel in range(5)])
    write("CR0", [strip(rnd, {"W": 14} if reel else {"H1": 14}) for reel in range(5)])
    write("SR0", [strip(random.Random(77 + reel), {}) for reel in range(5)])
    write("SC0", [strip(random.Random(177 + reel), {"H1": 14}) for reel in range(5)])
