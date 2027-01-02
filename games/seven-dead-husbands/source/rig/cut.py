"""The Widow cut into layers from pictures that share one canvas (her whole; her body with head and arms taken away and the hidden
parts painted; four faces). Where whole and body differ is what was taken away, so no seam is guessed.
    python3 cut.py <folder with Widow*.png>"""
import sys, json, cv2, numpy as np
S = sys.argv[1]; rd = lambda n: cv2.imread(f'{S}/{n}.png').astype(np.float32)
W, B = rd('Widow'), rd('Widow-Body'); RAW = W.copy(); H, Wd = W.shape[:2]; yy, xx = np.mgrid[:H, :Wd].astype(np.float32)
bl = lambda m, s: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s); ss = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
bgd = lambda p: (p[..., 0] > 150) & (p[..., 1] < 70) & (p[..., 2] > 150)
def spread(p, ok, n):
    """colours carried outwards from where they are good, so a soft edge never shows the backdrop"""
    p, ok = p.copy(), ok.copy()
    for _ in range(n):
        k = bl(ok, .8); q = np.dstack([bl(p[..., c] * ok, .8) for c in range(3)]) / np.maximum(k, 1e-4)[..., None]; new = ~ok & (k > .02); p[new] = q[new]; ok |= new
    return p
def soft(fg): return ss(bl(fg, .9), .3, .85)
def clean(p, fg):
    """the pink backdrop's tint taken out of the rim (the gown's own soft mauve stays inside)"""
    near = 1 - ss(cv2.distanceTransform(fg.astype(np.uint8), cv2.DIST_L2, 5), 4, 11); m = np.clip(np.minimum(p[..., 0], p[..., 2]) - p[..., 1] - 3, 0, None) * near
    q = p.copy(); q[..., 0] -= m; q[..., 2] -= m; return q
def cut(p, fg, keep):
    """keep: 0..1 share of the picture that belongs to this part"""
    col = spread(p, cv2.erode(fg.astype(np.uint8), np.ones((3, 3))) > 0, 5); return np.dstack([col, soft(fg) * keep * 255])
fgW, fgB = ~bgd(W), ~bgd(B); D = np.abs(W - B).max(2) > 6; W, B = clean(W, fgW), clean(B, fgB); D = cv2.morphologyEx(D.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7))) > 0
body = cut(B, fgB, np.ones((H, Wd), np.float32))
# head: all that differs above the shoulders; the neck under the chin fades into the body's own neck
hz = (yy < 385) & (xx > 340) & (xx < 712); h = (D & hz & fgW).astype(np.float32)
neck = (xx > 538) & (xx < 606) & (yy > 300) & (cv2.erode((W[..., 2] > 105).astype(np.uint8), np.ones((5, 5))) > 0); h = np.where(neck & fgW, np.maximum(h * (yy < 322), 1 - ss(yy, 306, 330)), h)
head = cut(W, fgW & (h > .01), h)
# far arm (right of the picture, the glass): lies behind the bust, so its root is carried on under it
az = (xx > 665) & (yy > 180) & (yy < 640) & ((xx > 712) | (yy > 385)); af = D & az & fgW; n, lab, st, _ = cv2.connectedComponentsWithStats(af.astype(np.uint8)); af = lab == 1 + np.argmax(st[1:, 4])
root = cv2.dilate(af.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71))) > 0; root &= fgB & (xx < 745) & (xx > 655) & (yy > 405) & (yy < 540) & ~af
good = af & (cv2.distanceTransform((~(~af & fgW & (xx < 760))).astype(np.uint8), cv2.DIST_L2, 5) > 11); fill = spread(W, cv2.erode(good.astype(np.uint8), np.ones((3, 3))) > 0, 90); hid = root | (af & ~good & (xx < 762) & (yy > 400) & (yy < 540)); pr = np.where(hid[..., None], fill, W)
ok = good & (W[..., 2] > 40); skin = np.median(W[good & (xx < 765) & (yy > 440) & (yy < 540) & (W[..., 2] > 200)], 0)
# what lies behind the bust is carried on straight across the arm (its bands run that way), the skin plain and a little in shadow
for y, x in zip(*np.where(hid)):
    for t in range(2, 110):
        X, Y = int(x + .82 * t), int(y - .58 * t)
        if 0 <= Y < H and X < Wd and good[Y, X]: q = W[int(min(Y + 0, H - 1)), min(X + 3, Wd - 1)]; pr[y, x] = skin * .97 if q[2] > 120 else q; break
    else: pr[y, x] = skin * .9 if y > 455 else (26, 20, 26)
sm = np.dstack([bl(pr[..., i], 1.6) for i in range(3)]); pr = np.where(hid[..., None], sm, pr); arm_r = np.dstack([spread(pr, cv2.erode((af | root).astype(np.uint8), np.ones((3, 3))) > 0, 5), soft(af | root) * 255])
# the empty top of the glass shows the backdrop through it: clear dark glass instead
g = (xx > 850) & (xx < 1000) & (yy > 270) & (yy < 318) & (arm_r[..., 1] < 95) & (arm_r[..., 0] > arm_r[..., 1] + 18) & (arm_r[..., 2] > arm_r[..., 1] + 12); g = bl(cv2.dilate(g.astype(np.uint8), np.ones((3, 3))), .8)[..., None]; lum = arm_r[..., :3].mean(2, keepdims=True); arm_r[..., :3] = arm_r[..., :3] * (1 - g) + (lum * np.array([[[.75, 1.0, .7]]]) * .8) * g; arm_r[..., 3:] *= 1 - .5 * g
# near arm (left): in front; the bare shoulder fades into the chest
sz = (xx < 560) & (yy > 375) & (yy < 900) & fgW & ((xx < 300) | (yy < 740)); d = np.hypot(xx - 470, yy - 430); inarm = D & sz; n, lab, st, _ = cv2.connectedComponentsWithStats(inarm.astype(np.uint8)); inarm = lab == 1 + np.argmax(st[1:, 4])
cap = (1 - ss(d, 40, 64)) * (xx < 530) * fgW; k = np.maximum(bl(inarm, 1.5) * (inarm | (cap > 0)), cap); k = np.where(inarm, 1, k); arm_l = cut(W, fgW & (k > .01), k)
out = []
def save(name, p, hidden=False, pad=3):
    a = p[..., 3]; ys, xs = np.where(a > 2); y0, y1, x0, x1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, H), max(xs.min() - pad, 0), min(xs.max() + pad + 1, Wd)
    cv2.imwrite(f'layers/{name}.png', p[y0:y1, x0:x1].clip(0, 255).round().astype(np.uint8)); out.append({'file': f'{name}.png', 'name': name, 'x': int(x0), 'y': int(y0), **({'hidden': True} if hidden else {})}); print(name, x1 - x0, y1 - y0, 'at', x0, y0)
save('arm_r', arm_r); save('body', body); save('arm_l', arm_l); save('head', head)
for f, name in (('Widow-BLINK-Pink', 'blink'), ('Widow-HALF', 'half'), ('Widow-LAUGH', 'laugh'), ('Widow-POUT', 'pout')):
    p = rd(f); m = (np.abs(p - RAW).max(2) > 4).astype(np.uint8); m = bl(cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15))), np.ones((9, 9))), 2); save(name, np.dstack([p, np.clip(m * 1.15, 0, 1) * 255]), True)
    if name == 'blink': save('wink', np.dstack([p, np.clip(m * 1.15, 0, 1) * 255 * (1 - ss(xx, 585, 596))]), True)   # (her near eye only)
json.dump({'width': Wd, 'height': H, 'layers': out}, open('layers/layers.json', 'w'), indent=1)
# proof: the stack against the picture, and the parts pulled apart
st = np.zeros((H, Wd, 3), np.float32) + (70, 60, 40); ref = st.copy(); al = soft(fgW)[..., None]; ref = ref * (1 - al) + spread(W, cv2.erode(fgW.astype(np.uint8), np.ones((3, 3))) > 0, 5) * al
for p in (arm_r, body, arm_l, head): a = p[..., 3:] / 255; st = st * (1 - a) + p[..., :3] * a
e = np.abs(st - ref).sum(2); print('stack against picture: mean', e.mean().round(3), 'of 765, pixels over 60:', int((e > 60).sum()))
ex = np.zeros((1200, 2300, 3), np.float32) + (70, 60, 40)
def put(p, dx, dy):
    for_ = ex[dy:dy + 1100, dx:dx + 1104]; q = p[60:60 + for_.shape[0], :for_.shape[1]]; a = q[..., 3:] / 255; for_[:] = for_ * (1 - a) + q[..., :3] * a
put(arm_r, 1150, 0); put(body, 420, 0); put(arm_l, -0 + 0, 0); put(head, 900, 500)
cv2.imwrite('/tmp/cut.png', ex); cv2.imwrite('/tmp/stack.png', np.hstack([st[40:920, 330:1010], e[40:920, 330:1010, None].repeat(3, 2)]).clip(0, 255))
