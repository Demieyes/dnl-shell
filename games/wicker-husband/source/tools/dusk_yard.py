# The bonus scene: the same backyard after sunset (DNL, Dec 2026: "the different scene for the bonus"). Painted from
# source/backgrounds/yard-hd.jpg in code, no art service: a new sky (sunset, moon, stars), the yard in evening light,
# the windows lit, the string lights and the coals of the grill throwing their light on what stands near them.
#   python3 source/tools/dusk_yard.py          writes assets/backgrounds/bonus.jpg and bonus.portrait.jpg
import cv2, numpy as np
B = 'assets/backgrounds/'
W, H = 2560, 1440
src = cv2.resize(cv2.imread('source/backgrounds/yard-hd.jpg'), (W, H), interpolation=cv2.INTER_AREA)
f = src.astype(np.float32) / 255
hsv = cv2.cvtColor(src, cv2.COLOR_BGR2HSV); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = xx / W, yy / H
blur = lambda m, r: cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), max(r / 8, .6)), (W, H), interpolation=cv2.INTER_LINEAR)
smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))

# the sky: blue or cloud white, above the fence, joined to the top of the picture
blue = (h > 92) & (h < 128) & (s > 40) & (v > 110)
white = (s < 105) & (v > 150) & (h > 85) | ((s < 40) & (v > 190))
m = ((blue | white) & (Y < .46) & ~((X > .885) & (Y > .12)) & ~((X < .30) & (Y > .36))).astype(np.uint8)
# the house's windows are blue too: they stay out
m[(X < .075) & (Y > .09)] = 0; m[(X < .14) & (Y > .22)] = 0
roof = np.zeros((H, W), np.uint8); cv2.fillPoly(roof, [np.array([(int(a * W), int(b * H)) for a, b in ((0, 0), (.036, 0), (.143, .142), (.106, .160), (.106, .238), (.146, .242), (.295, .405), (.24, .46), (0, .46))], np.int32)], 1)
m[roof > 0] = 0; m[(Y > .39) & ((X < .39) | (X > .46))] = 0; m[(X > .68) & (Y > .355)] = 0
n, lab, stat, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
big = np.zeros(n, np.uint8); big[1:] = stat[1:, 4] > 25; sky = big[lab]
sky = cv2.morphologyEx(sky, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
sky = cv2.dilate(sky, np.ones((3, 3), np.uint8)).astype(np.float32); sky = cv2.GaussianBlur(sky, (0, 0), 1.1)[..., None]

# the new sky: top to horizon
stops = [(0, (74, 26, 30)), (.14, (118, 44, 62)), (.26, (134, 62, 128)), (.36, (108, 92, 226)), (.44, (96, 158, 255))]
ys = [a * H for a, _ in stops]
grad = np.stack([np.interp(np.arange(H), ys, [c[i] for _, c in stops]) for i in range(3)], -1)[:, None, :].astype(np.float32) / 255
new = np.repeat(grad, W, 1)
sun = np.exp(-(((X - .50) / .30) ** 2 + ((Y - .44) / .16) ** 2))[..., None]
new = new + sun * np.array([.02, .20, .30], np.float32)
# the painted clouds keep their shapes: lit from below by the sunset, violet on top
g = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
# the moon: in the gap between the house and the board, where every wide screen shows it; the clouds part round it
mx, my, mr = .205 * W, .085 * H, 46
cloud = (smooth(170, 60, s.astype(np.float32)) * smooth(.55, .85, g) * smooth(80, 210, np.hypot(xx - mx, yy - my)))[..., None]
low = smooth(.05, .42, Y)[..., None]
tone = (1 - low) * np.array([.60, .34, .46], np.float32) + low * np.array([.52, .58, 1.0], np.float32)
new = new * (1 - .82 * cloud) + tone * (.55 + .5 * g[..., None]) * .82 * cloud
# stars, more of them higher up, never in a cloud
rng = np.random.default_rng(11); st = np.zeros((H, W), np.float32)
for _ in range(330):
    x, y = rng.uniform(0, W), rng.uniform(0, 1) ** 1.7 * .30 * H; r = rng.choice([.9, 1.3, 1.9], p=[.6, .3, .1])
    cv2.circle(st, (int(x * 8), int(y * 8)), int(r * 8), float(rng.uniform(.45, 1)), -1, cv2.LINE_AA, 3)
st = st + .5 * cv2.GaussianBlur(st, (0, 0), 3)
new += (st[..., None] * (1 - cloud) * smooth(.34, .16, Y)[..., None]) * np.array([1, .95, .9], np.float32)
d = np.hypot(xx - mx, yy - my); new += np.exp(-(d / 150) ** 2)[..., None] * np.array([.34, .28, .24], np.float32) * .9
moon = smooth(mr + 1.2, mr - 1.2, d)[..., None]
sh = 1 - .10 * smooth(18, 6, np.hypot(xx - mx + 14, yy - my + 10)) - .08 * smooth(14, 4, np.hypot(xx - mx - 16, yy - my - 12)) - .07 * smooth(10, 3, np.hypot(xx - mx - 8, yy - my + 20))
new = new * (1 - moon) + moon * sh[..., None] * np.array([.80, .95, 1.0], np.float32)

# the yard: evening light, cool, with the colours of things still there
lum = g[..., None]
night = (f * .72 + lum * .28) * np.array([.66, .43, .40], np.float32)
night = night ** 1.12
night *= (1 - .16 * smooth(.62, 1, Y))[..., None]
# rim of sunset on the tree tops and fence, just under the sky
rim = np.clip(blur(sky[..., 0], 40) - sky[..., 0], 0, 1)[..., None]
night += f * rim * np.array([.10, .22, .46], np.float32)

# lights in the yard. Each: where it is, how far it reaches, how strong
light = np.zeros((H, W), np.float32)
hot = (src[..., 2] > 246) & (src[..., 1] > 215) & (src[..., 0] > 95) & (Y > .37) & (Y < .56) & (X > .25)
bulbs = cv2.morphologyEx(hot.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, _, stat, cen = cv2.connectedComponentsWithStats(bulbs)
# only what hangs on the wire along the fence (its line, read off the painting at 1500 px wide)
wire = np.array([(385, 380), (430, 400), (465, 412), (500, 420), (540, 425), (597, 421), (625, 431), (700, 433), (740, 432), (785, 430), (815, 420), (860, 425), (905, 418), (965, 408), (1012, 397), (1062, 407), (1090, 405), (1145, 398), (1190, 390), (1230, 380), (1260, 370), (1300, 354), (1375, 358), (1415, 372), (1460, 380), (1500, 370)], np.float32) * (W / 1500)
near = [(x, y) for x, y in (cen[i] for i in range(1, n) if 40 < stat[i, 4] < 900 and max(stat[i, 2], stat[i, 3]) < 2.1 * min(stat[i, 2], stat[i, 3])) if -8 < y - np.interp(x, wire[:, 0], wire[:, 1]) < 36]
pts = []
for q in sorted(near):
    if all(np.hypot(q[0] - r[0], q[1] - r[1]) > 26 for r in pts): pts.append(q)
print('bulbs', len(pts))
core = np.zeros((H, W), np.float32)
for x, y in pts: cv2.circle(core, (int(x), int(y)), 9, 1., -1, cv2.LINE_AA)
light += 7 * blur(core, 46) + 14 * blur(core, 120) + 14 * blur(core, 230)
win = np.zeros((H, W), np.float32)
for poly in ([(0, .113), (.019, .118), (.019, .192), (0, .188)], [(.026, .122), (.053, .131), (.053, .204), (.026, .197)], [(0, .406), (.021, .408), (.021, .55), (0, .55)], [(.032, .410), (.064, .413), (.064, .55), (.032, .55)]):
    cv2.fillPoly(win, [np.array([(int(a * W), int(b * H)) for a, b in poly], np.int32)], 1., cv2.LINE_AA)
light += 1.5 * blur(win, 70) + 2.2 * blur(win, 190)
grill = np.exp(-(((X - .925) / .075) ** 2 + ((Y - .66) / .20) ** 2)); light2 = 1.1 * grill
warm = np.array([.34, .74, 1.0], np.float32); red = np.array([.12, .42, 1.0], np.float32)
yard = night + f * np.clip(light, 0, 1.15)[..., None] * warm * .92 + f * light2[..., None] * red * .75
yard += (.10 * np.clip(blur(core, 60) * 6, 0, 1) + .05 * np.clip(blur(core, 170) * 9, 0, 1))[..., None] * warm
# window glass, lit from inside, the bars still there
glass = cv2.GaussianBlur(win, (0, 0), 1)[..., None] * smooth(95, 80, np.abs(h.astype(np.float32) - 105) * 2.2)[..., None]
pane = (.55 + .6 * lum) * np.array([.36, .80, 1.05], np.float32)
yard = yard * (1 - glass) + pane * glass
# the bulbs themselves
yard += (cv2.GaussianBlur(core, (0, 0), 5) * .75)[..., None] * np.array([.70, .95, 1.0], np.float32)
# coals: a hot line where the lid meets the bowl, and its glow
gx, gy = .9225 * W, .6005 * H
ln = np.exp(-((yy - gy - 9 * ((xx - gx) / 128) ** 2) / 4.5) ** 2) * smooth(132, 112, np.abs(xx - gx))
yard += ln[..., None] * np.array([.18, .62, 1.0], np.float32) + (blur(ln, 34) * 3.2)[..., None] * red

out = yard * (1 - sky) + new * sky
# evening haze over the far trees, where the last light is
haze = (np.exp(-((Y - .43) / .07) ** 2) * (1 - smooth(.50, .54, Y)) * .20)[..., None] * smooth(.28, .34, X)[..., None]
out = out * (1 - haze) + np.array([.42, .46, .86], np.float32) * haze
out = np.clip(out, 0, 1); out8 = (out * 255 + .5).astype(np.uint8)
cv2.imwrite('/tmp/dusk.png', out8); cv2.imwrite('/tmp/sky.png', (sky * 255).astype(np.uint8))
# the upright scene: the same framing as sharpen_yard.py
k = W / 1536; x0, cw, top, T, PW = round(868 * k), round(660 * k), 400, 2560, 1440
p = cv2.resize(out8[:, x0:x0 + cw], (PW, round(864 * PW / 660)), interpolation=cv2.INTER_CUBIC).astype(np.float32); lo = T - top - len(p)
ramp = lambda a, b, n: np.linspace(a, b, n)[:, None, None]
tall = np.clip(np.vstack([p[:top][::-1] * ramp(.80, 1, top), p, p[-lo:][::-1] * ramp(1, .8, lo)]), 0, 255).astype(np.uint8)
cv2.imwrite(f'{B}bonus.jpg', out8, [cv2.IMWRITE_JPEG_QUALITY, 90]); cv2.imwrite(f'{B}bonus.portrait.jpg', tall, [cv2.IMWRITE_JPEG_QUALITY, 88])

# its life map: the day's, but the sky round the moon stands still (a drifting sky would show the moon twice)
life = cv2.imread(f'{B}life.png'); lh, lw = life.shape[:2]; ly, lx = np.mgrid[0:lh, 0:lw]
far = smooth(150, 215, np.hypot(lx * W / lw - mx, ly * H / lh - my))
life[..., 2] = (life[..., 2] * far).astype(np.uint8); cv2.imwrite(f'{B}life-bonus.png', life)
