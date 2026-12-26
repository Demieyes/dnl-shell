"""Make the tile pictures Stake Engine's Media Editor asks for, from a game's own art.

usage: python3 tools/make-media.py <game-id>

Engine's editor has two shapes, Tile 3:4 and Wide 16:9, and for each takes a background (the
world of the game, no words, no character) and a foreground (the character, see-through
background). Nothing here carries words: the name goes on the 3:4 tile as text in the editor's Game Title
(2 lines, the widest font that stays inside the title guides); Engine's wide 16:9 tiles carry no text.
It measures the background's brightness and refuses one under 40 %; these are lifted to 52 %
or more, measured the way Engine's own figure came out for Vampire Husband (average luma).

Reads   games/<id>/assets/backgrounds/base.jpg, base.portrait.jpg and character/poster.png
        (a larger release/<id>/media-source/background.jpg, background-portrait.jpg or
        character.png is used instead when present)
Writes  release/<id>/media/<Name>-Tile-BG.jpg   1200 x 1600
        release/<id>/media/<Name>-Tile-FG.png   1200 x 1600, head and chest in the key focus area
        release/<id>/media/<Name>-Wide-BG.jpg   1920 x 1080
        release/<id>/media/<Name>-Wide-FG.png   1920 x 1080, inside the foreground focus box
        release/<id>/media/preview-only.jpg     the two put together, to look at; not for upload
"""
import json, subprocess, sys
from pathlib import Path

import cv2, numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
game_id = sys.argv[1]
title = json.loads(subprocess.run(["node", "-e", "import(process.argv[1]).then(g=>console.log(JSON.stringify(g.default.title)))",
                                   str(root / "games" / game_id / "game.js")], capture_output=True, text=True, check=True).stdout)
name = "".join(ch for ch in title if ch.isalnum())
assets = root / "games" / game_id / "assets"
source = root / "release" / game_id / "media-source"
out = root / "release" / game_id / "media"
out.mkdir(parents=True, exist_ok=True)
first = lambda *paths: next(p for p in paths if p.exists())
TARGET = 0.52

def luma(a):
    f = a.astype(np.float32) / 255
    return float((0.114 * f[..., 0] + 0.587 * f[..., 1] + 0.299 * f[..., 2]).mean())

def lift(a):
    """Brightens in steps until the picture reaches the target, keeping the colours strong."""
    gamma = 1.0
    result = a
    while luma(result) < TARGET and gamma > 0.4:
        gamma -= 0.04
        lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32)
        lab[..., 0] = np.clip((lab[..., 0] / 255) ** gamma * 0.97 + 0.03, 0, 1) * 255
        lab[..., 1:] = np.clip((lab[..., 1:] - 128) * 1.2 + 128, 0, 255)
        result = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)
    return result

def cover(a, width, height, cy=0.5):
    h, w = a.shape[:2]
    scale = max(width / w, height / h)
    b = cv2.resize(a, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LANCZOS4)
    x, y = (b.shape[1] - width) // 2, int((b.shape[0] - height) * cy)
    return b[y:y + height, x:x + width]

wide_bg = lift(cover(cv2.imread(str(first(source / "background.jpg", assets / "backgrounds" / "base.jpg"))), 1920, 1080))
tile_bg = lift(cover(cv2.imread(str(first(source / "background-portrait.jpg", assets / "backgrounds" / "base.portrait.jpg"))), 1200, 1600, 0.3))
cv2.imwrite(str(out / f"{name}-Wide-BG.jpg"), wide_bg, [cv2.IMWRITE_JPEG_QUALITY, 93])
cv2.imwrite(str(out / f"{name}-Tile-BG.jpg"), tile_bg, [cv2.IMWRITE_JPEG_QUALITY, 93])

figure = Image.open(first(source / "character.png", assets / "character" / "poster.png")).convert("RGBA")
figure = figure.crop(figure.getbbox())

def place(width, height, figure_height, centre, top, file, background):
    w = round(figure.width * figure_height / figure.height)
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.alpha_composite(figure.resize((w, figure_height), Image.LANCZOS), (round(width * centre - w / 2), round(height * top)))
    canvas.save(out / file)
    both = Image.fromarray(cv2.cvtColor(background, cv2.COLOR_BGR2RGB)).convert("RGBA")
    both.alpha_composite(canvas)
    return both.convert("RGB")

# Positions read off Engine's editor: the wide focus box runs 27 to 67 % across (centre 47 %) and
# 9 to 80 % down; the tile's key focus area is the top 3 to 57 %, above where Engine puts the name.
# The editor shows the wide figure at about 80 %, so one cut by the picture's bottom edge stood on cut-off shins: the whole
# figure goes in, feet and all (Cauldron Queen, Dec 2026).
wide = place(1920, 1080, 972, 0.474, 0.095, f"{name}-Wide-FG.png", wide_bg)
# a figure wider than tall (Gear Jammer's truck) fills the tile's width instead, whole, above where the name goes
wide_figure = figure.width > figure.height
tile = place(1200, 1600, round(1190 * figure.height / figure.width) if wide_figure else 1850, 0.5, 0.14 if wide_figure else 0.05, f"{name}-Tile-FG.png", tile_bg)
sheet = Image.new("RGB", (1280 + 540 + 20, 720), "black")
sheet.paste(wide.resize((1280, 720)), (0, 0))
sheet.paste(tile.resize((540, 720)), (1300, 0))
sheet.save(out / "preview-only.jpg", quality=85)
print(f"release/{game_id}/media  brightness: wide {100 * luma(wide_bg):.0f} %, tile {100 * luma(tile_bg):.0f} % (Engine needs 40 %)")
if figure.height < 1200:
    print(f"Note: the character picture is only {figure.height} px tall, so he is soft at tile size. Put a larger cut-out at release/{game_id}/media-source/character.png.")
