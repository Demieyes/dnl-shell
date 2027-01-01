"""How often the main game teases the bonus, without touching what it pays (Dylan, Dec 2026: "teases bonus way too much
on no enhancer"). Moves weight between rounds that pay EXACTLY the same and are both cut or both not cut: from rounds that
show 2 bonus symbols and miss to rounds that show none or one. Payouts, RTP, hit rate, bonus odds and cut odds stay the
same to the last unit. Main game only: the enhancers are bought for the chase. Run after weigh.py:
    python calm_tease.py <library/publish_files>
"""
import csv, io, json, sys
from collections import Counter, defaultdict
from pathlib import Path

import zstandard

SLOW, PLAIN = 0.26, 0.55  # what is kept of the misses with slowed reels / the misses with 2 bonus symbols and no slow reel


def main(folder, mode="base"):
    path = folder / f"lookUpTable_{mode}_0.csv"
    rows = [[int(x) for x in row] for row in csv.reader(open(path))]
    weight, pays = {r[0]: r[1] for r in rows}, {r[0]: r[2] for r in rows}
    before, total = dict(weight), sum(weight.values())
    kind, move, slow = {}, {}, set()
    with open(folder / f"books_{mode}.jsonl.zst", "rb") as f:
        for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f)):
            book = json.loads(line)
            i = book["id"]
            first = next(e for e in book["events"] if e["type"] == "reveal")
            # only the rows on show count, not the row above and below the window
            count = sum(s["name"] == "S" for reel in first["board"] for s in reel[1:-1])
            if max(first["anticipation"]) > 0:
                slow.add(i)
            bonus = any(e["type"] == "freeSpinTrigger" for e in book["events"])
            kind[i] = "bonus" if bonus else "slow" if i in slow else "two" if count >= 2 else "calm"
            move[i] = max((2 if "multis" in e else 1 for e in book["events"] if e["type"] == "slash"), default=0)
    groups = defaultdict(lambda: defaultdict(list))
    for i in weight:
        if kind[i] != "bonus":
            groups[pays[i], move[i]][kind[i]].append(i)
    for parts in groups.values():
        calm = parts["calm"]
        room = sum(weight[i] for i in calm)
        if len(calm) < 8 or not room:
            continue
        freed = 0
        for name, keep in (("slow", SLOW), ("two", PLAIN)):
            for i in parts[name]:
                new = max(1, int(weight[i] * keep)) if weight[i] else 0
                freed += weight[i] - new
                weight[i] = new
        given = 0
        for i in calm:
            more = before[i] * freed // room
            weight[i] += more
            given += more
        weight[max(calm, key=weight.get)] += freed - given
    a, b = Counter(), Counter()
    for i in weight:
        a[pays[i], move[i], kind[i] == "bonus"] += before[i]
        b[pays[i], move[i], kind[i] == "bonus"] += weight[i]
    assert a == b and min(weight.values()) >= 0
    with open(path, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([r[0], weight[r[0]], r[2]] for r in rows)
    odds = lambda w, test: round(total / max(1, sum(w[i] for i in w if test(i))), 1)
    for name, test in {
        "slowed reels that miss": lambda i: kind[i] == "slow",
        "any slowed reels": lambda i: i in slow,
        "2 bonus symbols and a miss": lambda i: kind[i] in ("slow", "two"),
        "bonus": lambda i: kind[i] == "bonus",
    }.items():
        print(f"{mode}: {name}: 1 spin in {odds(before, test)} -> {odds(weight, test)}")
    print("top round share", max(before.values()) / total, "->", max(weight.values()) / total)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
