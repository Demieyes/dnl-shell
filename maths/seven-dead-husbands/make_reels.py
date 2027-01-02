"""The reel strips, with exact counts. Run once; the CSVs are what the game uses.
BR0 main game: symbols, a husband (W) on reels 2 to 6, coffins (S) on every reel, never two specials in one view
FR0 the free spins: symbols only (husbands are seated by the game)      SR0 the one-spin options: symbols only      CR0 max-win rounds: more rings"""
import csv, random
COUNT = {"H1": 7, "H2": 9, "H3": 11, "H4": 13, "L1": 16, "L2": 17, "L3": 18, "L4": 18}
def strip(rnd, specials, extra=0):
    left, stacks = {**COUNT, "H1": COUNT["H1"] + extra}, []
    while any(left.values()):
        sym = rnd.choice([s for s, n in left.items() if n]); k = min(left[sym], rnd.choices([1, 2, 3], [62, 30, 8])[0]); left[sym] -= k; stacks.append([sym] * k)
    for _ in range(500):
        rnd.shuffle(stacks)
        if all(stacks[i][0] != stacks[i - 1][0] for i in range(len(stacks))): break
    out = [s for st in stacks for s in st]; want = [s for s, n in specials.items() for _ in range(n)]; rnd.shuffle(want)
    if want:
        gap = (len(out) + len(want)) / len(want); assert gap > 5
        for i, sym in enumerate(want): out.insert(int(i * gap) + rnd.randrange(max(1, int(gap) - 5)), sym)
    return out
def write(name, reels):
    n = min(map(len, reels))
    with open(f"reels/{name}.csv", "w", newline="") as f: csv.writer(f).writerows(zip(*[r[:n] for r in reels]))
rnd = random.Random(1926)
write("BR0", [strip(rnd, {"S": 3, "W": 1} if r else {"S": 3}) for r in range(6)])
write("FR0", [strip(rnd, {}) for r in range(6)])
write("SR0", [strip(rnd, {}) for r in range(6)])
write("CR0", [strip(rnd, {}, 30) for r in range(6)])
