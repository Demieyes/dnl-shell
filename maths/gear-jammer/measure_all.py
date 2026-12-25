"""What each optimiser group pays on its own, from the simulated books, into natural.json. Run between simulating and optimising."""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, "library"); out = {}
for mode in ("base", "boost"):
    win = {int(r[0]): int(r[2]) / 100 for r in csv.reader(open(f"{LIB}/lookup_tables/lookUpTable_{mode}.csv"))}
    left = {i for i, w in win.items() if 0 < w < 10000}; out[mode] = {}
    rec = json.load(open(f"{LIB}/forces/force_record_{mode}.json"))
    for name, key in (("huge", ("huge", "1")), ("big", ("big", "1")), ("freegame", ("symbol", "scatter")), ("profit", ("profit", "1")), ("basegame", None)):
        ids = set(left) if key is None else {i for r in rec if any(s["name"] == key[0] and str(s["value"]) == key[1] for s in r["search"]) for i in r["bookIds"]} & left
        left -= ids; out[mode][name] = round(sum(win[i] for i in ids) / len(ids), 3); print(mode, name, len(ids), out[mode][name])
json.dump(out, open(os.path.join(HERE, "natural.json"), "w"), indent=1)
