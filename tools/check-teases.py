"""How often does the main game really hold its reels for the bonus, and how often is it true?  (Dylan, 29 Dec 2026)

    <math-sdk>/env/bin/python tools/check-teases.py <game-id> <maths library>        (needs zstandard)

Reads every main-game round with its real weight and counts the spins the shell holds up, by the shell's own rules:
  reels     the rounds the maths marks (anticipation) or, with game.tease.teaseAt.base, those with that many bonus symbols down and a reel to come
  tumbling  (board.kind 'tumble', board.tease) one bonus symbol short with a column still to come, on the first drop; with
            board.teaseEarly also two short, while the columns to come outnumber the symbols still needed by that many
Wanted: 1 spin in 20 to 1 in 60. Fails outside that, when a teased bonus can never happen, or when there is no tease.
Writes games/<id>/math/teases.json, which tools/check-polish.mjs asks for: run it after every maths build, once mode_stats.json is written.
"""
import csv, io, json, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
if len(sys.argv) < 3:
    sys.exit(__doc__)
import zstandard

game_id, library = sys.argv[1], Path(sys.argv[2]) / "publish_files"
script = f"""import g from {json.dumps((root / 'games' / game_id / 'game.js').as_uri())};
console.log(JSON.stringify({{ at: g.tease?.teaseAt?.base ?? null, need: g.bonus.triggerCount, tumble: g.board?.kind === 'tumble', on: Boolean(g.board?.tease), early: g.board?.teaseEarly ?? null, rare: Boolean(g.tease?.rare),
symbols: [g.bonus.triggerSymbol ?? 'S', g.board?.bombs?.superSymbol].filter(Boolean) }}))"""
game = json.loads(subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=True).stdout)


def held(first, bonus):
    if game["tumble"]:
        so_far = 0
        for index, n in enumerate(bonus[:-1]):
            so_far += n
            gap, left = game["need"] - so_far, len(bonus) - 1 - index
            if gap <= 0:
                return False
            # the shell's own rule (stateTumble heldFor): one short, or with board.teaseEarly two short while columns to spare
            if gap == 1 or (game["early"] is not None and gap == 2 and left >= 2 + game["early"]):
                return game["on"]
        return False
    return sum(bonus[:-1]) >= game["at"] if game["at"] else max(first["anticipation"]) > 0


weight = {int(r[0]): int(r[1]) for r in csv.reader(open(library / "lookUpTable_base_0.csv"))}
total, teased, real, read = sum(weight.values()), 0, 0, 0
with open(library / "books_base.jsonl.zst", "rb") as f:
    for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f, read_across_frames=True)):
        book = json.loads(line)
        read += 1
        first = next(e for e in book["events"] if e["type"] == "reveal")
        # the rows on show, not the one above and the one below
        bonus = [sum(s["name"] in game["symbols"] for s in reel[1:-1]) for reel in first["board"]]
        if held(first, bonus):
            teased += weight[book["id"]]
            real += weight[book["id"]] * (sum(bonus) >= game["need"])
if read != len(weight):
    sys.exit(f"{read} rounds in the books but {len(weight)} in the lookup table: not the same build")
one_in, real_in = total / teased if teased else 0, teased / real if real else 0
ok = 20 <= one_in <= (400 if game["rare"] else 60) and real > 0  # (game.tease.rare: the owner asked for the strict rule alone)
stats = root / "games" / game_id / "math" / "mode_stats.json"
maths = json.loads(stats.read_text()).get("base", {}).get("profitChance") if stats.exists() else None
(stats.parent / "teases.json").write_text(json.dumps({"from": game["at"], "oneIn": round(one_in), "realOneIn": round(real_in, 1), "maths": maths, "pass": ok}) + "\n")
print(f"held reels: 1 spin in {one_in:.0f} (wanted 20 to 60), 1 in {real_in:.1f} of them a bonus" if teased else "the main game never teases the bonus")
print("TEASES PASS" if ok else "TEASES FAIL")
sys.exit(0 if ok else 1)
