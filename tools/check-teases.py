"""How often does the main game really slow its reels for the bonus, and how often is it true?  (Dylan, 29 Dec 2026)

    python tools/check-teases.py <game-id> <maths library>        (needs zstandard: the Math SDK's python has it)

Reads every main-game round with its real weight and counts the spins the shell slows down: the rounds the maths marks (anticipation), or, with
game.tease.teaseAt.base, those with that many bonus symbols down and a reel still to come. Wanted: 1 spin in 20 to 1 in 60. Fails outside that, or
when a teased bonus can never happen. Writes games/<id>/math/teases.json, which tools/check-polish.mjs asks for.
"""
import csv, io, json, subprocess, sys
from pathlib import Path

import zstandard

root = Path(__file__).resolve().parent.parent
game_id, library = sys.argv[1], Path(sys.argv[2]) / "publish_files"
game = json.loads(subprocess.run(["node", "--input-type=module", "-e", f"import g from '{root}/games/{game_id}/game.js'; console.log(JSON.stringify({{at: g.tease?.teaseAt?.base ?? null, need: g.bonus.triggerCount}}))"], capture_output=True, text=True, check=True).stdout)
weight = {int(r[0]): int(r[1]) for r in csv.reader(open(library / "lookUpTable_base_0.csv"))}
total, teased, real = sum(weight.values()), 0, 0
with open(library / "books_base.jsonl.zst", "rb") as f:
    for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f, read_across_frames=True)):
        book = json.loads(line)
        first = next(e for e in book["events"] if e["type"] == "reveal")
        # the rows on show, not the one above and the one below
        eggs = [sum(bool(s.get("scatter")) or s["name"] == "S" for s in reel[1:-1]) for reel in first["board"]]
        slow = sum(eggs[:-1]) >= game["at"] if game["at"] else max(first["anticipation"]) > 0
        if slow:
            teased += weight[book["id"]]
            real += weight[book["id"]] * (sum(eggs) >= game["need"])
one_in, real_in = total / teased if teased else 0, teased / real if real else 0
ok = 20 <= one_in <= 60 and real > 0
(root / "games" / game_id / "math" / "teases.json").write_text(json.dumps({"from": game["at"], "oneIn": round(one_in), "realOneIn": round(real_in, 1), "pass": ok}) + "\n")
print(f"slowed reels: 1 spin in {one_in:.0f} (wanted 20 to 60), 1 in {real_in:.1f} of them a bonus")
print("TEASES PASS" if ok else "TEASES FAIL")
sys.exit(0 if ok else 1)
