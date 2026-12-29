"""Writes the reel strips. Run once; the CSVs are the source of truth afterwards.

BR0  main game: all symbols, wilds on reels 2-4, bonus symbols on every reel (unchanged from the template)
FR0  Cover-Up free spins: paying symbols, and ONE wild on reel 3 (the needle: it covers up the next colour)
FS0  feature spins: paying symbols only (the colours are covered by the game)
CR0  the max-win bonus: as FR0 with the needle on most stops of reel 3
"""
import csv, random

random.seed(20261211)
LENGTH = 120
PAY = {"H1": 5, "H2": 6, "H3": 7, "H4": 8, "L1": 11, "L2": 12, "L3": 12, "L4": 13, "L5": 13}
HIGH = {"H1": 3, "H2": 4, "H3": 5, "H4": 6}


def strip(weights, specials):
    pool = [s for s, w in weights.items() for _ in range(w)]
    out = []
    while len(out) < LENGTH - sum(specials.values()):
        # short stacks of the same symbol, as on the original game
        sym = random.choice(pool)
        out += [sym] * random.choices([1, 2, 3], [55, 33, 12])[0]
    out = out[: LENGTH - sum(specials.values())]
    for sym, count in specials.items():
        for _ in range(count):
            # specials are never within five positions of the same special, so one reel shows at most one
            while True:
                at = random.randrange(len(out) + 1)
                near = [(at + d) % (len(out) + 1) for d in range(-5, 6)]
                if not any(0 <= i < len(out) and out[i] == sym for i in near):
                    out.insert(at, sym)
                    break
    return out


def write(name, reels):
    with open(f"reels/{name}.csv", "w", newline="") as f:
        csv.writer(f).writerows(zip(*reels))


write("BR0", [strip(PAY, {"S": 3, **({"W": 3} if reel in (1, 2, 3) else {})}) for reel in range(5)])
# the feature-spin strip: paying symbols only, sampled as the main game's (the unused draw keeps it as first made)
BONUS = {"H1": 5, "H2": 6, "H3": 7, "H4": 8, "L1": 10, "L2": 10, "L3": 10, "L4": 10, "L5": 10}
_ = [strip(BONUS, {"W": 1} if reel == 2 else {}) for reel in range(5)]
write("FS0", [strip(BONUS, {}) for _ in range(5)])


# The bonus strips have EXACT symbol counts on every reel: 15 of each bottle colour, so every covered colour is one eighth
# of a reel. (A sampled strip drifted to 20% of one colour and the bonus paid 40% too much.) One wild on reel 3: the needle.
EXACT = {"H1": 8, "H2": 10, "H3": 12, "H4": 14, "L1": 15, "L2": 15, "L3": 15, "L4": 15, "L5": 15}


def exact_strip(rnd, needles):
    left = dict(EXACT)
    stacks = []
    while any(left.values()):
        sym = rnd.choice([s for s, n in left.items() if n])
        k = min(left[sym], rnd.choices([1, 2, 3], [55, 33, 12])[0])
        left[sym] -= k
        stacks.append([sym] * k)
    for _ in range(200):  # no two stacks of the same symbol side by side
        rnd.shuffle(stacks)
        if all(stacks[i][0] != stacks[i - 1][0] for i in range(len(stacks))):
            break
    out = [s for st in stacks for s in st]
    for i in range(needles):  # evenly spread, never two in view
        out[(7 + i * (len(out) // needles)) % len(out)] = "W"
    return out


rnd = random.Random(3)
write("FR0", [exact_strip(rnd, 1 if reel == 2 else 0) for reel in range(5)])
# the max-win bonus: the needle on two stops in three of reel 3
write("CR0", [exact_strip(rnd, 20 if reel == 2 else 0) for reel in range(5)])
