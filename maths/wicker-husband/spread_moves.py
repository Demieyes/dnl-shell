"""How often his moves show, without touching what the game pays (Dylan, Dec 2026: "a fair amount, not a lot").

The optimiser only cares what a round pays, so it left his moves at 1 spin in 20. This moves weight between rounds that
pay EXACTLY the same: from rounds without a move to rounds with one. Every payout keeps its total weight to the last
unit, so RTP, hit rate, every "1 in" and every risk figure stay the same. It also evens out which of the five moves is
seen, prefers moves that win, and gives more bonuses at least one move. Run after the optimiser, on the final tables:
    python spread_moves.py <library/publish_files>
"""
import csv, io, json, sys
from collections import Counter, defaultdict
from pathlib import Path

import zstandard

MIX = {"M1": 22, "M2": 24, "M3": 14, "M4": 16, "M5": 24}  # which move, out of 100
WIN, BLANK = 0.27, 0.046  # share of the winning / blank spins that have a move
BONUS = 0.87  # share of bonuses with at least one move
MOST = 4  # no round gets more than this many times its kind's average weight ...
OFTEN = 1.5e-4  # ... and on average a round with a move is not seen more than once in about 7,000 spins, so boards don't repeat


def split(total, ids, weights, each):
    """`total` (a whole number) shared over ids: by move kind, then by the optimiser's own weights inside a kind"""
    kinds = defaultdict(list)
    for i in ids:
        kinds[each[i]].append(i)
    share = {k: min(MIX.get(k, 1) / 100 * len(ids), 3 * len(v)) for k, v in kinds.items()}
    whole, out = sum(share.values()), {}
    for k, members in kinds.items():
        base = sum(weights[i] for i in members) or 1
        average = base / len(members)
        soft = {i: min(MOST * average, 0.5 * average + 0.5 * weights[i]) for i in members}
        s = sum(soft.values())
        for i in members:
            out[i] = max(1, int(total * share[k] / whole * soft[i] / s))
    out[max(out, key=out.get)] += total - sum(out.values())
    return out


def read(folder, mode):
    rows = [[int(x) for x in row] for row in csv.reader(open(folder / f"lookUpTable_{mode}_0.csv"))]
    first, count, bonus = {}, Counter(), {}  # bonus: which of the three it is, by its number of bonus symbols
    with open(folder / f"books_{mode}.jsonl.zst", "rb") as f:
        for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f)):
            if '"move"' not in line and "freeSpinTrigger" not in line:
                continue
            book = json.loads(line)
            i, started = book["id"], False
            for event in book["events"]:
                if event["type"] == "freeSpinTrigger":
                    started = True
                    bonus[i] = len(event["positions"])
                elif event["type"] == "move" and not started:
                    first.setdefault(i, event["move"])
                elif event["type"] == "move":
                    count[i] += 1
    return rows, first, count, bonus


def main(folder):
    for mode in [m["name"] for m in json.load(open(folder / "index.json"))["modes"]]:
        rows, first, count, bonus = read(folder, mode)
        weight, pays = {r[0]: r[1] for r in rows}, {r[0]: r[2] for r in rows}
        before, all_ = dict(weight), sum(weight.values())
        groups = defaultdict(lambda: ([], []))
        for i in weight:
            if i in bonus:
                if not first.get(i):  # a bonus keeps its own spin; only what happens inside it is weighed
                    groups["bonus", pays[i], bonus[i]][1 if count[i] else 0].append(i)
            else:
                groups["spin", pays[i], 0][1 if i in first else 0].append(i)
        for (kind, pay, _), (plain, moved) in groups.items():
            if len(plain) < 8 or len(moved) < 8:
                continue
            total = sum(weight[i] for i in plain + moved)
            now = sum(weight[i] for i in moved) / total if total else 0
            goal = max(now, BONUS) if kind == "bonus" else WIN if pay else BLANK
            if total < 1000 * (len(plain) + len(moved)):
                continue
            up = int(min(total * goal, max(total * now, OFTEN * all_ * len(moved))))
            each = first if kind == "spin" else {i: "any" for i in moved}
            weight.update(split(up, moved, weight, each))
            weight.update(split(total - up, plain, weight, {i: "none" for i in plain}))
        # nothing about what the game pays may have changed
        a, b = Counter(), Counter()
        for i in weight:
            a[pays[i]] += before[i]
            b[pays[i]] += weight[i]
        assert a == b and min(weight.values()) >= 0, mode
        with open(folder / f"lookUpTable_{mode}_0.csv", "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([r[0], weight[r[0]], r[2]] for r in rows)
        spins = lambda w: sum(w[i] for i in first if i not in bonus)
        chance = [round(all_ / s, 1) if (s := spins(w)) else "-" for w in (before, weight)]
        won = sum(weight[i] for i in first if i not in bonus and pays[i]) / max(1, spins(weight))
        kinds = Counter()
        for i, k in first.items():
            if i not in bonus:
                kinds[k] += weight[i]
        b0 = [round(sum(w[i] for i in bonus if count[i]) / max(1, sum(w[i] for i in bonus)), 2) for w in (before, weight)]
        print(f"{mode:8} a move 1 spin in {chance[0]} -> {chance[1]}  ({won:.0%} of them win)  bonuses with a move {b0[0]:.0%} -> {b0[1]:.0%} ", {k: round(all_ / v) for k, v in sorted(kinds.items())}, "top round share", f"{max(weight.values()) / all_:.2e} (was {max(before.values()) / all_:.2e})")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
