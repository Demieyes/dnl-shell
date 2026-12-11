"""Cut a small set of books out of a Math SDK run for local play.

usage: python3 tools/export-dev-books.py <math-sdk game library dir> <games/<id>> [books per mode]

Books are drawn by their lookup-table weight, so the small set plays roughly
like the full game. Base-style modes get a few bonus triggers forced in so the
bonus flow can be seen without hundreds of spins. These files are for the dev
server only and are never part of a build.
"""
import csv, json, random, shutil, sys
from pathlib import Path

lib, game = Path(sys.argv[1]), Path(sys.argv[2])
count = int(sys.argv[3]) if len(sys.argv) > 3 else 150
random.seed(7)

index = json.loads((lib / "publish_files" / "index.json").read_text())
(game / "dev-books").mkdir(parents=True, exist_ok=True)
(game / "math").mkdir(parents=True, exist_ok=True)

for mode in index["modes"]:
    name = mode["name"]
    books = json.loads((lib / "books" / f"books_{name}.json").read_text())
    by_id = {b["id"]: b for b in books}
    with open(lib / "lookup_tables" / f"lookUpTable_{name}.csv") as f:
        rows = [(int(r[0]), int(r[1])) for r in csv.reader(f)]
    ids = random.choices([r[0] for r in rows], weights=[r[1] for r in rows], k=count)
    has_bonus = lambda b: any(e["type"] == "freeSpinTrigger" for e in b["events"])
    picked = [by_id[i] for i in ids]
    if not mode.get("buy") and sum(map(has_bonus, picked)) < 4:
        extra = [b for b in books if has_bonus(b)]
        extra.sort(key=lambda b: len(b["events"]))
        picked[: min(4, len(extra))] = extra[:4]
        random.shuffle(picked)
    out = [{"id": b["id"], "payoutMultiplier": b["payoutMultiplier"], "events": b["events"]} for b in picked]
    (game / "dev-books" / f"{name}.json").write_text(json.dumps(out, separators=(",", ":")))
    print(name, len(out), "books,", sum(map(has_bonus, picked)), "with a bonus")

fe = next((lib / "configs").glob("config_fe_*.json"))
shutil.copy(fe, game / "math" / "config_fe.json")
shutil.copy(lib / "publish_files" / "index.json", game / "math" / "index.json")
