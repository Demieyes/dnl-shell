"""Check a Math SDK run against the DNL maths rules, from the final lookup tables.

usage: python3 tools/check-maths.py <math-sdk game library dir> [target rtp, default 0.967]

For every mode it reads publish_files/lookUpTable_<mode>_0.csv (book id, weight, payout in
hundredths of the bet) and reports: RTP, share of rounds paying nothing, share paying more
than the mode costs, whether 1,000x and the max win can be reached, and the largest payout.
Fails if any mode is more than 0.05 points off target, cannot reach the max win, is a buy
that pays nothing on half its rounds or more, has a payout that is not a multiple of 0.1x,
or pays 5,000x or more too often for Stake's risk checks. The Math SDK's own upload checks
(run.py publish) are the full test; this one is quick and needs no SDK.
"""
import csv, json, sys
from pathlib import Path

lib = Path(sys.argv[1])
target = float(sys.argv[2]) if len(sys.argv) > 2 else 0.967
index = json.loads((lib / "publish_files" / "index.json").read_text())
fe = json.loads(next((lib / "configs").glob("config_fe_*.json")).read_text())
ok = True
print(f"{'mode':9}{'cost':>6}{'rtp %':>9}{'zero %':>8}{'profit %':>10}{'hit 1 in':>10}{'1000x 1 in':>12}{'max win 1 in':>14}{'top x':>8}{'books':>8}")
for mode in index["modes"]:
    name, cost = mode["name"], mode["cost"]
    with open(lib / "publish_files" / mode["weights"]) as f:
        rows = [(int(w), int(p) / 100) for _, w, p in csv.reader(f)]
    total = sum(w for w, _ in rows)
    share = lambda test: sum(w for w, p in rows if test(p)) / total
    rtp = sum(w * p for w, p in rows) / total / cost
    cap = fe["betModes"][name]["max_win"]
    zero, profit, big, top = share(lambda p: p == 0), share(lambda p: p > cost), share(lambda p: p >= 1000), share(lambda p: p >= cap)
    one_in = lambda s: f"{1 / s:,.0f}" if s else "never"
    problems = []
    if any(round(p * 100) % 10 for _, p in rows): problems.append("payouts not in steps of 0.1x (Stake rejects the upload)")
    if abs(rtp - target) > 0.0005: problems.append("RTP off target")
    # a max-or-nothing spin (two outcomes, at most 1 in 50 rare, Engine's limit) trips two of the six risk checks by its nature: Engine then
    # allows a smaller top bet, it does not refuse the game (docs/MATHS-RULES.md)
    flip = len({p for _, p in rows}) == 2 and zero > 0 and top == profit and top >= 0.02
    if flip: print(f"          {name}: max or nothing, 1 in {1 / top:.2f}")
    if not flip and (share(lambda p: p >= 5000) > 0.05 or share(lambda p: p >= 10000) > 0.01): problems.append("pays 5,000x+ on over 5% or 10,000x+ on over 1% of rounds (Stake risk check)")
    if not top: problems.append("cannot reach max win")
    if not big: problems.append("cannot reach 1,000x")
    if cost >= 50 and zero >= 0.5 and not flip: problems.append("buy pays nothing half the time")
    ok = ok and not problems
    print(f"{name:9}{cost:>6g}{rtp * 100:>9.3f}{zero * 100:>8.1f}{profit * 100:>10.1f}{1 / (1 - zero):>10.2f}{one_in(big):>12}{one_in(top):>14}{max(p for _, p in rows):>8g}{len(rows):>8}  {'; '.join(problems)}")
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
