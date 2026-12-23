"""Measures what each optimiser group pays on its own (its natural average), from the simulated books, into natural.json.
Run after the simulation and before the optimiser; game_optimization.py turns the averages into how often each group comes up."""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from game_optimization import SHARES, SEARCH

LIB = os.path.join(HERE, "library")
out = {}
for mode, shares in SHARES.items():
    wins = {int(r[0]): int(r[2]) / 100 for r in csv.reader(open(f"{LIB}/lookup_tables/lookUpTable_{mode}.csv"))}
    records = json.load(open(f"{LIB}/forces/force_record_{mode}.json"))
    left = {i for i, w in wins.items() if 0 < w < 50000}
    out[mode] = {}
    for group in shares:
        if group == "wincap":
            continue
        search = SEARCH[group]
        if search is None:
            ids = set(left)
        else:
            ids = set()
            for rec in records:
                have = {s["name"]: str(s["value"]) for s in rec["search"]}
                if all(have.get(k) == v for k, v in search.items()):
                    ids.update(rec["bookIds"])
            ids &= left
        assert len(ids) >= 20, f"{mode}/{group}: only {len(ids)} rounds"
        left -= ids
        out[mode][group] = round(sum(wins[i] for i in ids) / len(ids), 3)
        print(f"{mode:8} {group:9} {len(ids):6} rounds, average {out[mode][group]:,.1f}x")
json.dump(out, open(os.path.join(HERE, "natural.json"), "w"), indent=1)
