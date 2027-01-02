"""Two of Engine's checklist lines, checked from the game's own files.

  python3 tools/check-wins.py <game> [<maths library folder>]

1. "Check 5 wins for each game mode against the Game Rules": for five rounds with a ways win in
   every mode's dev books, each win must equal the paytable value the rules page shows
   (games/<game>/math/config_fe.json, the same file the rules page reads) x ways x multiplier.
2. "Mystery Mode chances are accurate": the `chances` in game.js for the mystery mode must match the
   share of each bonus size in the published maths, weighted by its lookup table, to 0.1%.
   Needs the maths library folder (with publish_files/); skipped without it.
Exit code 1 on any mismatch.
"""
import io, json, re, sys, csv, os

game = sys.argv[1]
library = sys.argv[2] if len(sys.argv) > 2 else None
root = os.path.join(os.path.dirname(__file__), "..", "games", game)
fails = []
family = 'seven-dead-husbands' in game

pays = {}
for entry in json.load(open(os.path.join(root, "math", "config_fe.json")))["symbols"]:
    for sym, spec in entry.items():
        for row in spec.get("paytable") or []:
            for kind, value in row.items():
                pays[(sym, int(kind))] = value

fe = json.load(open(os.path.join(root, "math", "config_fe.json")))
cap = max(m["max_win"] for m in fe["betModes"].values()) * 100
for file in sorted(os.listdir(os.path.join(root, "dev-books"))):
    mode = file[:-5]
    checked = 0
    for book in json.load(open(os.path.join(root, "dev-books", file))):
        washed = {}
        seated = {}
        for event in book["events"]:
            # Seven Dead Husbands: the husbands a win runs through add their multipliers together and multiply it. Read off the board the
            # player sees: the reveal, her toast (`move`), and the doubling when all seven are seated.
            if event["type"] == "reveal":
                seated = {(r, c): s["multiplier"] for r, reel in enumerate(event["board"]) for c, s in enumerate(reel) if family and s.get("wild") and s.get("multiplier")}
            if event["type"] == "move":
                seated.update({(w["reel"], w["row"]): w["multiplier"] for w in event.get("wilds", []) if family})
            if event["type"] == "stickyWilds" and event.get("family"):
                seated.update({(w["reel"], w["row"]): w["multiplier"] for w in event["wilds"]})
            # Full Service: the multipliers of the washed reels a win runs through are added together and multiply it. Read from the
            # spin's own pressureWash event (what the player sees), not from the win's own figures.
            if event["type"] == "reveal":
                washed = {}
            if event["type"] == "pressureWash":
                washed = {wash["reel"]: wash["multiplier"] for wash in event["washes"]}
            if event["type"] != "winInfo" or checked >= 5:
                continue
            for win in event["wins"]:
                meta = win.get("meta", {})
                # a scatter-pays win ("8 or more anywhere") has no kind: it is the number of symbols it counts
                scatter = "kind" not in win
                kind = len(win.get("positions", [])) if scatter else win["kind"]
                expected = pays.get((win["symbol"], kind))
                if expected is None:
                    continue
                if scatter:
                    # the paytable value times the cluster's own multiplier and the round's multiplier
                    want = round(expected * max(meta.get("clusterMult", 1), 1) * max(meta.get("globalMult", 1), 1) * 100)
                else:
                    want = round(expected * meta.get("ways", 1) * max(meta.get("globalMult", 1), 1) * 100)  # ways already counts wild multipliers
                    if "lineIndex" in meta:  # a line win: the line's added-up wild multipliers
                        want = round(want * max(meta.get("multiplier", 1), 1))
                want *= sum(mult for reel, mult in washed.items() if not scatter and reel < kind) or 1
                want *= sum(seated.get((p["reel"], p["row"]), 0) for p in win.get("positions", [])) or 1
                want = min(want, cap)  # one win never shows more than the round can pay
                if abs(want - win["win"]) > 1:
                    fails.append(f"{mode} book {book['id']}: {win['symbol']} x{kind} paid {win['win']/100}x, rules say {want/100}x")
            checked += 1
    print(f"{mode:8} {checked} rounds with wins checked against the rules' paytable")

text = open(os.path.join(root, "game.js")).read()
m = re.search(r"mode:\s*'mystery'[\s\S]*?chances:\s*(\[\[[\s\S]*?\]\])", text)
if not m:
    print("mystery: no chances listed in game.js" + ("" if "'mystery'" not in text else " (MISSING: Engine checks the odds shown)"))
    if "'mystery'" in text:
        fails.append("mystery mode has no chances in game.js")
elif not library:
    print("mystery: chances listed; pass the maths library folder to check them")
else:
    import zstandard
    pub = os.path.join(library, "publish_files") if os.path.isdir(os.path.join(library, "publish_files")) else library
    shown = [float(v) for v in re.findall(r"\[\s*(?:'[^']*'|\"[^\"]*\")\s*,\s*([\d.]+)\s*\]", m.group(1))]
    weights = {int(r[0]): int(r[1]) for r in csv.reader(open(os.path.join(pub, "lookUpTable_mystery_0.csv")))}
    whole = os.path.join(pub, "books_mystery.jsonl.zst")
    parts = sorted(f for f in os.listdir(pub) if f.startswith("books_mystery.jsonl.zst.part"))
    raw = open(whole, "rb").read() if os.path.exists(whole) else b"".join(open(os.path.join(pub, f), "rb").read() for f in parts)
    lines = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(io.BytesIO(raw)), encoding="utf-8")
    # the bonus sizes by how many bonus symbols trigger them: game.js bonus.tiers (scatter games: 4/5/6), else 3/4/5
    tiers = re.search(r"tiers:\s*\{([^}]*)\}", text)
    sizes = sorted(int(k) for k in re.findall(r"(\d+)\s*:", tiers.group(1))) if tiers else [3, 4, 5]
    share, total = {k: 0 for k in sizes}, 0
    for line in lines:
        book = json.loads(line)
        weight = weights.get(book["id"], 0)
        total += weight
        trigger = next((e for e in book["events"] if e["type"] == "freeSpinTrigger"), None)
        count = len(trigger["positions"]) if trigger else 0
        share[min(max(count, sizes[0]), sizes[-1])] += weight
    # sizes that start the same bonus (Trash Alley: 6 and 7 both start Inferno) count as one
    names = dict((int(k), v) for k, v in re.findall(r"(\d+)\s*:\s*'([^']*)'", tiers.group(1))) if tiers else {}
    merged = {}
    for k in sizes:
        merged[names.get(k, k)] = merged.get(names.get(k, k), 0) + share[k]
    actual = [round(100 * v / total, 1) for v in merged.values()]
    print(f"mystery: shown {shown}, maths {actual}")
    if [round(v, 1) for v in shown] != actual:
        fails.append(f"mystery chances shown {shown} but the maths gives {actual}")

# 3. a max-win chance shown on a feature card (Max Husband, Dec 2026: "max win" in a chances row) must match the maths
if library:
    pub = os.path.join(library, "publish_files") if os.path.isdir(os.path.join(library, "publish_files")) else library
    for mode, block in re.findall(r"mode:\s*'(\w+)'([\s\S]*?)(?=slot:|\]\s*,\s*\n\s*\w+:|$)", text):
        c = re.search(r"chances:\s*\[\[\s*'([^']*max win[^']*)'\s*,\s*([\d.]+)", block, re.I)
        if not c:
            continue
        rows = [(int(r[1]), int(r[2])) for r in csv.reader(open(os.path.join(pub, f"lookUpTable_{mode}_0.csv")))]
        cap = max(p for _, p in rows)
        actual = round(100 * sum(w for w, p in rows if p == cap) / sum(w for w, _ in rows), 1)
        print(f"{mode}: max-win chance shown {float(c.group(2))}%, maths {actual}%")
        if round(float(c.group(2)), 1) != actual:
            fails.append(f"{mode} shows a {c.group(2)}% max-win chance but the maths gives {actual}%")

# 4. "lands about five times as often" on a chance feature must be what the maths does (Wicker Husband said five, the maths
# gives three: found while submitting, Dec 2026). The first bonus size is the one the line names.
WORDS = {"twice": 2, "two times": 2, "three times": 3, "four times": 4, "five times": 5, "five and a half times": 5.5, "six times": 6, "ten times": 10}
if library:
    import zstandard
    def first_bonus(mode):
        weights = {int(r[0]): int(r[1]) for r in csv.reader(open(os.path.join(pub, f"lookUpTable_{mode}_0.csv")))}
        got, least = {}, None
        with open(os.path.join(pub, f"books_{mode}.jsonl.zst"), "rb") as f:
            for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f)):
                if "freeSpinTrigger" not in line:
                    continue
                book = json.loads(line)
                n = len(next(e for e in book["events"] if e["type"] == "freeSpinTrigger")["positions"])
                got[n] = got.get(n, 0) + weights.get(book["id"], 0)
        return got[min(got)] / sum(weights.values())
    for mode, line in re.findall(r"mode:\s*'(\w+)'[^\n]*?line:\s*[\"']([^\n]*?as often)", text):
        said = next((v for k, v in WORDS.items() if k in line), None)
        if said:
            real = first_bonus(mode) / first_bonus("base")
            print(f"{mode}: says {said} times as often, maths {real:.1f} times")
            if abs(real - said) > 0.5:
                fails.append(f'{mode} says "{line}" but the maths gives {real:.1f} times')

print("\n".join(fails) if fails else "PASS")
sys.exit(1 if fails else 0)
