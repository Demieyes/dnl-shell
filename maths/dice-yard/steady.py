"""Weights of the two bought bonuses, set here instead of by the SDK's optimiser (it made them swingier than the reels give:
the super buy's middle win came out far below its price). Keeps 96.70% exactly: most of the weight sits on wins near the price, `RAW` of it on
the rounds as they fall, so the big wins stay. Run after the optimiser, before `run.py publish nosims noopt`.
    python games/dice_yard/steady.py"""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
RTP, CAP, WINCAP = 0.967, 0.004, 1_000_000
WIDTH, RAW, TOTAL = 1.0, 0.25, 10 ** 12

for mode, cost in (("bonus", 100), ("super", 300)):
    path = os.path.join(HERE, "library", "publish_files", f"lookUpTable_{mode}_0.csv")
    rows = [(int(a), int(c)) for a, _, c in csv.reader(open(path))]
    cap = [i for i, p in rows if p >= WINCAP]
    cap_share = CAP * cost * 100 / WINCAP                       # how often the max win comes up
    want = (RTP - CAP) * cost * 100 / (1 - cap_share)           # mean of the other rounds, in hundredths
    rest = [(i, p) for i, p in rows if p < WINCAP]
    ln = {i: math.log(p / (cost * 100)) for i, p in rest}

    def weights(power):
        near = {i: math.exp(-ln[i] ** 2 / (2 * WIDTH ** 2) + power * ln[i]) for i, _ in rest}
        s = sum(near.values())
        return {i: (1 - RAW) * near[i] / s + RAW / len(rest) for i, _ in rest}
    mean = lambda w: sum(w[i] * p for i, p in rest)
    lo, hi = -4, 4
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mean(weights(mid)) < want else (lo, mid)
    w = weights(lo)
    out = {i: max(1, round(w[i] * (1 - cap_share) * TOTAL)) for i, _ in rest} | {i: max(1, round(cap_share * TOTAL / len(cap))) for i in cap}
    with open(path, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows((i, out[i], p) for i, p in rows)
    print(mode, f"rtp {sum(out[i] * p for i, p in rows) / sum(out.values()) / cost:.5f}")

# Max or Nothing: the max win or nothing, 1 in 5 (2,070x at 96.70%)
path = os.path.join(HERE, "library", "publish_files", "lookUpTable_max_0.csv")
rows = [(int(a), int(c)) for a, _, c in csv.reader(open(path))]
wins = sum(p > 0 for _, p in rows)
share = RTP * 2070 * 100 / WINCAP
with open(path, "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows((i, round(TOTAL * (share / wins if p else (1 - share) / (len(rows) - wins))), p) for i, p in rows)
print("max", f"1 in {1 / share:.3f}")
