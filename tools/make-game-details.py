"""Write the "game details" text for a Stake Engine submission, in the layout used for Vampire Bride.

usage: python3 tools/make-game-details.py <game-id> <math-sdk game library dir>

Writes release/<id>/<Name>-game-details.md: grid, RTP, max win, the rules, every mode with its
price, and a table of replay event IDs (a loss, a normal win, a big win, the max win and one
round for each bonus) picked from the final weight tables, so every ID is a round the RGS can draw.
The text is Markdown: paste it as it is into Engine's description box.

Convention it relies on: in the maths, a round's criteria is "freegame", "super" or "royal" for
the bonus started by 3, 4 or 5 bonus symbols (the names in game.js bonus.tiers).
"""
import csv, json, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
game_id, lib = sys.argv[1], Path(sys.argv[2])
dump = "Promise.all([import(process.argv[1]),import(process.argv[2])]).then(([g,l])=>console.log(JSON.stringify({game:g.default,ladder:l.LADDER})))"
data = json.loads(subprocess.run(["node", "-e", dump, str(root / "games" / game_id / "game.js"), str(root / "manifest" / "ladder.js")],
                                 capture_output=True, text=True, check=True).stdout)
game, ladder = data["game"], {entry["slot"]: entry for entry in data["ladder"]}
fe = json.loads((root / "games" / game_id / "math" / "config_fe.json").read_text())
index = json.loads((lib / "publish_files" / "index.json").read_text())["modes"]
features = {feature["mode"]: feature for feature in game["features"]}
tiers = game["bonus"].get("tiers") or {"3": game["bonus"]["name"]}
# the maths' criteria names, in order, for the game's bonus tiers by number of bonus symbols (3/4/5 on
# Husband, 4/5/6 on Dumpster Fire)
TIER_OF = dict(zip(("freegame", "super", "royal"), sorted({k for k in tiers}, key=int)))
max_win = game["questionnaire"]["maxWin"]
reels, rows = fe["numReels"], fe["numRows"][0]

def x(value):
    text = f"{value:,.2f}"
    return (text[:-3] if text.endswith(".00") else text) + "x"

mode_rows, replay_rows, rtps = [], [], []
for mode in index:
    name, cost = mode["name"], mode["cost"]
    table = [(int(a), int(b), int(c) / 100) for a, b, c in csv.reader(open(lib / "publish_files" / mode["weights"]))]
    criteria = {int(r[0]): r[1] for r in csv.reader(open(lib / "lookup_tables" / f"lookUpTableSegmented_{name}.csv"))}
    weight = sum(w for _, w, _ in table)
    rtps.append(sum(w * p for _, w, p in table) / weight / cost)
    dead = round(100 * sum(w for _, w, p in table if p == 0) / weight)
    live = [row for row in table if row[1] > 0]
    feature = features.get(name)
    kind = ladder[feature["slot"]]["kind"] if feature else "base"
    cost_text = f"{cost:,.0f}x"
    if kind == "base":
        what = f"base game - {dead} % of rounds without a win"
    elif kind == "chance":
        what = f"{feature['name'].upper()}: {feature['line'].rstrip('.')} (activated in the menu, played every round until switched off) - {dead} % of rounds without a win"
    elif kind == "buy":
        what = f"buy {feature['name'].upper()}"
    else:
        what = f"{feature['name'].upper()}: {feature['line'].rstrip('.')}"
    mode_rows.append(f"| {name} | {cost_text} | {what} |")

    def pick(low, high):
        found = [row for row in live if low * cost <= row[2] <= high * cost]
        return min(found, key=lambda row: row[0]) if found else None
    lowest = min(live, key=lambda row: (row[2], row[0]))
    normal = pick(1.2, 3) or pick(0.5, 5)
    big = pick(25, 200)
    if not big or big[2] >= max_win:
        big = max((row for row in live if row[2] < max_win), key=lambda row: row[2])
    top = next((row for row in live if row[2] >= max_win), None)
    if kind in ("base", "chance", "mystery"):
        found = []
        for key, count in TIER_OF.items():
            rounds = [row for row in live if criteria[row[0]] == key and row[2] < max_win]
            if rounds and count in tiers:
                found.append(f"{tiers[count].upper()} {min(rounds, key=lambda row: row[0])[0]}")
        outcome = " / ".join(found) or "-"
        if kind != "base" and all(criteria[row[0]] in TIER_OF for row in live if row[2] < max_win): outcome = "every round is the bonus"
    else:
        outcome = "every round is the bonus" if kind == "buy" else "every round is the spin"
    cell = lambda row: f"{row[0]} ({x(row[2])})" if row else "-"
    replay_rows.append(f"| {name} ({cost:.0f}x) | {cell(lowest)} | {cell(normal)} | {cell(big)} | {top[0] if top else '-'} | {outcome} |")

same = max(rtps) - min(rtps) < 0.0005
rtp = f"{100 * rtps[0]:.2f} % in every mode" if same else " / ".join(f"{100 * r:.2f} %" for r in rtps)
tumble = (game.get("board") or {}).get("kind") == "tumble"
ways = f"{rows ** reels:,} ways" if "ways" in game["questionnaire"]["mathsModel"] else game["questionnaire"]["mathsModel"]
grid_rule = ("8 or more of a symbol anywhere on the board, winning symbols tumble away and new ones fall in"
             if tumble else "3 or more of a kind from the leftmost reel, any row")
text = f"""## {game['title'].upper()} - game details (front {game['version']})

**Grid:** {reels} reels x {rows} rows, {(f"pay anywhere: {grid_rule}") if tumble else f"{ways} ({grid_rule})"}. **RTP:** {rtp}. **Max win:** {max_win:,}x the bet (the round ends as soon as it is reached). **Modes:** {len(index)}.

**Features**

""" + "\n".join(f"- {rule}" for rule in game["rules"]) + """

**Modes and prices**

| Mode | Cost | What it is |
|---|---|---|
""" + "\n".join(mode_rows) + f"""

**Replay event IDs (every ID is a round the RGS can draw, weight > 0; figure = win x base bet)**

| Mode (cost) | Loss / lowest | Normal win | Big win | Max win {max_win:,}x | Bonus triggers / mode outcomes |
|---|---|---|---|---|---|
""" + "\n".join(replay_rows) + """

Normal win = 1.2x to 3x the mode's cost (0.5x to 5x where none lies there); big win = 25x to 200x the mode's cost, or the highest win under the max win where the mode cannot reach that.

**Notes for testing**

- The BONUS menu (button left of the bar) holds every mode. A mode is chosen, confirmed, then started with the spin button; nothing starts until spin is pressed. A bought bonus is one round: when it ends the game is back on the normal bet (a special spin too, unless game.polish.keepSpins). A chance booster stays on until it is switched off.
- A press on the screen, the spin button or the space bar during a round """ + ("hurries the current drop or tumble only; the next tumble plays at normal speed" if tumble else "stops the reels and shortens the current animation") + """ (it never changes the outcome).
- SKIP BONUS during free spins asks first, and warns when a big win is still to come.
- Turbo switches off on the way into every bonus; autoplay stops when a bonus is spun in.
- The INFO page (menu -> INFO) has the rules, the paytable at the current bet, every mode with its price and RTP, and the controls.
"""
out = root / "release" / game_id
out.mkdir(parents=True, exist_ok=True)
name = "".join(ch for ch in game["title"] if ch.isalnum())
(out / f"{name}-game-details.md").write_text(text)
print(f"release/{game_id}/{name}-game-details.md")
