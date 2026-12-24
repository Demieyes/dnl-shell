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

stats = {}
index = json.loads((lib / "publish_files" / "index.json").read_text())
fe = next((lib / "configs").glob("config_fe_*.json"))
max_wins = {k: v["max_win"] for k, v in json.loads(fe.read_text())["betModes"].items()}
(game / "dev-books").mkdir(parents=True, exist_ok=True)
(game / "math").mkdir(parents=True, exist_ok=True)

def iter_books(path):
    """Yields books one at a time. A full run's books are too large to load whole. Reads the
    readable books file if the run wrote one, otherwise the compressed upload file."""
    packed = lib / "publish_files" / (path.stem + ".jsonl.zst")
    # the upload files first: a readable file can be left over from an earlier trial with other pays (Cauldron Queen, Dec 2026)
    if packed.exists():
        import io, zstandard  # pip install zstandard (the Math SDK already needs it)

        with open(packed, "rb") as f:
            for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f), encoding="utf-8"):
                if line.strip():
                    yield json.loads(line)
        return
    decoder, buffer = json.JSONDecoder(), ""
    with open(path) as f:
        while True:
            chunk = f.read(1 << 22)
            buffer += chunk
            while True:
                buffer = buffer.lstrip("[, \n")
                if not buffer or buffer[0] == "]":
                    break
                try:
                    book, end = decoder.raw_decode(buffer)
                except json.JSONDecodeError:
                    break  # the book runs past this chunk
                buffer = buffer[end:]
                yield book
            if not chunk:
                return


for mode in index["modes"]:
    name = mode["name"]
    # The final, optimised weights.
    with open(lib / "publish_files" / mode["weights"]) as f:
        rows = [(int(r[0]), int(r[1])) for r in csv.reader(f)]
    has_bonus = lambda b: any(e["type"] == "freeSpinTrigger" for e in b["events"])
    wanted, by_id, bonus_ids, payout, shortest = set(), {}, set(), {}, []
    for book in iter_books(lib / "books" / f"books_{name}.json"):
        payout[book["id"]] = book["payoutMultiplier"]
        if has_bonus(book):
            bonus_ids.add(book["id"])
            # the forced-in bonuses are ordinary ones (20x to 300x), the shortest of those
            if 2000 <= book["payoutMultiplier"] <= 30000:
                shortest.append(book)
            shortest = sorted(shortest, key=lambda b: len(b["events"]))[:4]
        if book["id"] in wanted:
            by_id[book["id"]] = book
    # A dev run made before the optimiser can list an id with no book: leave those rows out.
    rows = [r for r in rows if r[0] in payout]
    ids = random.choices([r[0] for r in rows], weights=[r[1] for r in rows], k=count)
    wanted = set(ids)
    for book in iter_books(lib / "books" / f"books_{name}.json"):
        if book["id"] in wanted:
            by_id[book["id"]] = book
    # Odds shown on the bonus menu cards, from the whole lookup table (payouts are in hundredths of the bet).
    total = sum(w for _, w in rows)
    cost = mode["cost"]
    max_win = max_wins.get(name, 0)
    one_in = lambda weight: round(total / weight, 1) if weight else None
    stats[name] = {
        "profitChance": sum(w for i, w in rows if payout[i] > cost * 100) / total,
        "anyBonusOneIn": None if mode.get("buy") else one_in(sum(w for i, w in rows if i in bonus_ids)),
        "maxWinOneIn": one_in(sum(w for i, w in rows if max_win and payout[i] >= max_win * 100)),
        "rounds": len(rows),
    }
    picked = [by_id[i] for i in ids]
    if not mode.get("buy") and sum(map(has_bonus, picked)) < 4:
        picked[: len(shortest)] = shortest
        random.shuffle(picked)
    out = [{"id": b["id"], "payoutMultiplier": b["payoutMultiplier"], "events": b["events"]} for b in picked]
    (game / "dev-books" / f"{name}.json").write_text(json.dumps(out, separators=(",", ":")))
    print(name, len(out), "books,", sum(map(has_bonus, picked)), "with a bonus")

shutil.copy(fe, game / "math" / "config_fe.json")
shutil.copy(lib / "publish_files" / "index.json", game / "math" / "index.json")
(game / "math" / "mode_stats.json").write_text(json.dumps(stats, indent=1))
print(json.dumps(stats))
