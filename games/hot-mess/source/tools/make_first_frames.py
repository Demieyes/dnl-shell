"""First (and last) frame of every win clip -> source/live2/<id>_first.png, 1024 x 1024 on a flat colour. key_clips.py and
game.js use the same table: size of the symbol's 512 canvas in the frame, height of its middle, background."""
import json
from PIL import Image
G = 'games/hot-mess/'; BLUE, MAGENTA, RED = (0, 60, 255), (255, 0, 255), (240, 10, 10)
SHOTS = {'L1': (540, 570, BLUE), 'L2': (520, 540, MAGENTA), 'L3': (520, 540, BLUE), 'L4': (500, 640, RED), 'L5': (500, 530, BLUE),
         'H1': (460, 690, BLUE), 'H2': (500, 550, BLUE), 'H3': (540, 560, BLUE), 'H4': (480, 560, BLUE), 'M': (460, 540, BLUE), 'S': (480, 680, BLUE)}
if __name__ == '__main__':
    for k, (s, y, bg) in SHOTS.items():
        if k == 'L1': continue
        i = Image.open(f'{G}assets/symbols/{k}.png').resize((s, s), Image.LANCZOS); b = Image.new('RGBA', (1024, 1024), (*bg, 255)); b.alpha_composite(i, (512 - s // 2, y - s // 2)); b.convert('RGB').save(f'{G}source/live2/{k}_first.png')
