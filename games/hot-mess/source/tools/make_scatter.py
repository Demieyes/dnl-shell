"""The boiling pot with a raised FS across its front (S.png), and the gator riding that pot (decor/rider.png) for the sauce wave between
the game and the bonus (Dylan, 28 Dec 2026: the Captain Squawk standard for every game). Run from the repo root; then tools/make-mobile.mjs."""
import os, subprocess, sys, cv2, numpy as np
from PIL import Image
sys.path.insert(0, 'tools'); from letters import letters, GOLD
G = 'games/hot-mess/'; SRC = G + 'source/S-clean.png'; INK = (38, 12, 10)
if not os.path.exists(SRC): Image.open(G + 'assets/symbols/S.png').save(SRC)
s = np.array(Image.open(SRC).convert('RGBA'))
# the old sign comes off: the pot's own dark iron goes on over it, in its three flat tones, with its outline
Q = 3; yy, xx = np.mgrid[:512 * Q, :512 * Q] / Q
belly = ((xx - 254) / 178) ** 2 + ((yy - 322) / 158) ** 2
def flat(pairs):
    o = np.zeros((512 * Q, 512 * Q, 4), np.uint8)
    for m, c in pairs: o[m] = (*c, 255)
    return np.array(Image.fromarray(o).resize((512, 512), Image.LANCZOS))
low = yy > 232
iron = flat([((belly < 1.1) & low, INK), ((belly < .985) & low, (72, 66, 74)), ((((xx - 226) / 150) ** 2 + ((yy - 306) / 142) ** 2 < 1) & (belly < .985) & low, (98, 90, 100)), ((((xx - 150) / 16) ** 2 + ((yy - 300) / 60) ** 2 < 1) & low, (140, 132, 142))])
top = s.copy(); top[250:] = 0
sides = (xx < 82) | (xx > 426); ring = np.minimum(np.hypot(xx - 66, yy - 252), np.hypot(xx - 440, yy - 252)); light = np.minimum(np.hypot(xx - 62, yy - 246), np.hypot(xx - 436, yy - 246))
handles = flat([((ring < 52) & (ring > 13), INK), ((ring < 42) & (ring > 23), (72, 66, 74)), ((np.abs(light - 32) < 5) & (yy < 252), (140, 132, 142))])
cols = np.arange(512)[None, :]; rows = np.arange(512)[:, None]; top[(rows > 186) & ((cols < 78) | (cols > 428))] = 0
legs = s.copy(); legs[:446] = 0; legs[(rows < 470) & ((cols < 92) | (cols > 414))] = 0; legs[:, 196:308] = 0; legs[(rows < 482) & ((cols < 108) | (cols > 398))] = 0
pot = Image.new('RGBA', (512, 512))
for layer in (handles, legs, top, iron): pot.alpha_composite(Image.fromarray(layer))
if 'show' in sys.argv: pot.save('/tmp/gf/pot.png')
sym = pot.copy(); sym.alpha_composite(letters([('F', 158, 352, 4, 1), ('S', 338, 356, -5, 1)], 262, GOLD, deep=24, bevel=11, ink=11)); sym.save(G + 'assets/symbols/S.png')

# the rider: his laughing dance, behind the pot's front rim, looking the way he sails
raw = subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-ss', '2.5', '-i', G + 'assets/character/dance.webm', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True, check=True).stdout
him = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1600, 900, 4)).transpose(Image.FLIP_LEFT_RIGHT); box = him.getbbox(); him = him.crop(box)
W, K = 940, 1.5; big = pot.resize((int(512 * K), int(512 * K)), Image.LANCZOS); front = np.array(big); h, w = front.shape[:2]; y, x = np.mgrid[:h, :w] / K
rim = 188 + 33 * np.sqrt(np.clip(1 - ((x - 252) / 168) ** 2, 0, 1)); front[..., 3] = (front[..., 3] * np.clip((y - rim) + .5, 0, 1)).astype(np.uint8)
him = him.resize((int(him.width * .98), int(him.height * .98)), Image.LANCZOS); T = 1180; o = Image.new('RGBA', (W, T)); px, py = (W - w) // 2, T - h
o.alpha_composite(big, (px, py)); cut = np.array(him); gx, gy = W // 2 - int(him.width * .50), py + int(330 * K) - int(him.height * .80)
full = Image.new('RGBA', (W, T)); full.paste(him, (gx, gy)); f = np.array(full); f[py + int(250 * K):, :, 3] = 0; yy2, xx2 = np.mgrid[:T, :W]; u, v = (xx2 - px) / K, (yy2 - py) / K
inside = 186 + 38 * np.sqrt(np.clip(1 - ((u - 252) / 160) ** 2, 0, 1)); f[..., 3][(v > inside) | ((v > 118) & (np.abs(u - 252) > 150))] = 0
o.alpha_composite(Image.fromarray(f)); o.alpha_composite(Image.fromarray(front), (px, py)); o = o.crop(o.getbbox()); print(o.size); o.save(G + 'assets/decor/rider.png'); 
