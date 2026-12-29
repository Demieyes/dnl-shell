"""Weights of the bought bonuses and the Hen Stampede, set here instead of by the SDK's optimiser (it made them swingier than the reels give:
the super buy's middle win came out far below its price). Keeps 96.70% exactly: most of the weight sits on wins near the price, `RAW` of it on
the rounds as they fall, so the big wins stay. Run after the optimiser, before `run.py publish nosims noopt`.
    python games/dice_yard/steady.py"""
import csv, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
RTP, CAP, WINCAP = 0.967, 0.004, 1_000_000
WIDTH, RAW, TOTAL = 1.0, 0.25, 10 ** 12
RAW_OF, CAP_OF = {"crop": 0.95}, {"crop": 0.05}                  # (Bumper Crop is a swingy spin on purpose: its boards as they fall, and a max win 1 in 400)

ONLY = sys.argv[1:]                                              # python steady.py crop: just that one
for mode, cost in (("stampede", 50), ("bonus", 100), ("super", 300), ("crop", 500)):
    if ONLY and mode not in ONLY: continue
    raw = RAW_OF.get(mode, RAW)
    path = os.path.join(HERE, "library", "publish_files", f"lookUpTable_{mode}_0.csv")
    rows = [(int(a), int(c)) for a, _, c in csv.reader(open(path))]
    cap = [i for i, p in rows if p >= WINCAP]
    top = CAP_OF.get(mode, CAP)
    cap_share = top * cost * 100 / WINCAP                       # how often the max win comes up
    want = (RTP - top) * cost * 100 / (1 - cap_share)           # mean of the other rounds, in hundredths
    rest = [(i, p) for i, p in rows if p < WINCAP]
    ln = {i: math.log(p / (cost * 100)) for i, p in rest}

    def weights(power):
        near = {i: math.exp(-ln[i] ** 2 / (2 * WIDTH ** 2) + power * ln[i]) for i, _ in rest}
        s = sum(near.values())
        return {i: (1 - raw) * near[i] / s + raw / len(rest) for i, _ in rest}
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
