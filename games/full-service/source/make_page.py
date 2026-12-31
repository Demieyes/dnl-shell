"""Writes the picture list twice from prompts.json: ART-SHEET.md for the studio, and the copy-and-paste page (path given)."""
import html, json, sys
from pathlib import Path
here = Path(__file__).parent
d = json.loads((here / "prompts.json").read_text())
fill = lambda t: t.replace("{style}", d["style"]).replace("{cut}", d["cut"]).replace("{same}", d["same"])
P = [{**p, "text": fill(p["text"])} for p in d["pictures"]]
md = ["# Full Service: art direction and picture list", "", d["style"], "", "Cut-outs: " + d["cut"], "",
      "The mechanic is an adult of about 30, fully clothed, facing the board (right). Water, foam in motion, numbers and glow are the game's, never painted into a picture.", ""]
for p in P: md += [f"## {p['n']}. {p['name']} (stage {p['stage']}, {p['size'].lower()}, attach: {p['attach'].lower()})", "", p["use"], "", "```", p["text"], "```", ""]
(here.parent / "ART-SHEET.md").write_text("\n".join(md))
if len(sys.argv) > 1:
    e = html.escape
    card = lambda p: f'''<li id="p{p['n']}"><header><input type="checkbox" id="done-{p['n']}" aria-label="Picture {p['n']} done"><h3><label for="done-{p['n']}">{p['n']}. {e(p['name'])}</label></h3></header><p>{e(p['use'])}</p><p class="need"><span>{e(p['size'])}</span><span>Attach: {e(p['attach'].lower())}</span></p><button type="button" id="copy-{p['n']}">Copy prompt</button><details><summary>Read it</summary><pre>{e(p['text'])}</pre></details></li>'''
    page = (here / "page.html").read_text()
    for s in (1, 2): page = page.replace(f"<!--S{s}-->", "\n".join(card(p) for p in P if p["stage"] == s))
    Path(sys.argv[1]).write_text(page)
