"""Finds how each painted face (art/13.png) lies on her standing pose (art/1b.png): scale, turn and shift, by matching the head."""
import cv2, numpy as np, json, sys
sys.path.insert(0, 'games/full-service/source/tools')
from make_assets import clean, A
body = clean(A + '1b.png'); heads = clean(A + '13.png'); ys, xs = np.where(body[..., 3] > 40); print('body', xs.min(), ys.min(), xs.max(), ys.max())
def flat(a): f = a.astype(np.float32); al = f[..., 3:] / 255; return (f[..., :3] * al + 128 * (1 - al)).astype(np.uint8)
B = cv2.cvtColor(flat(body), cv2.COLOR_RGB2GRAY); sift = cv2.SIFT_create(6000); mb = np.zeros_like(B); mb[0:420] = 255
kb, db = sift.detectAndCompute(B, mb); out = []
for i in range(6):
    r, c = divmod(i, 3); cell = heads[r * 512:(r + 1) * 512, c * 512:(c + 1) * 512]; g = cv2.cvtColor(flat(cell), cv2.COLOR_RGB2GRAY)
    k, d = sift.detectAndCompute(g, None); m = [a for a, b in cv2.BFMatcher().knnMatch(d, db, k=2) if a.distance < .78 * b.distance]
    M, inl = cv2.estimateAffinePartial2D(np.float32([k[a.queryIdx].pt for a in m]), np.float32([kb[a.trainIdx].pt for a in m]), ransacReprojThreshold=4)
    print(i, len(m), int(inl.sum()), 'scale %.3f' % np.hypot(M[0, 0], M[1, 0]), 'turn %.2f' % np.degrees(np.arctan2(M[1, 0], M[0, 0])), M[:, 2].round(1)); out.append(M.tolist())
json.dump(out, open('/tmp/fs_heads.json', 'w'))
rows = [flat(body)[0:420, 250:800]]
for i, M in enumerate(out):
    r, c = divmod(i, 3); w = cv2.warpAffine(heads[r * 512:(r + 1) * 512, c * 512:(c + 1) * 512], np.float32(M), (1024, 1536), flags=cv2.INTER_AREA); rows.append(flat(w)[0:420, 250:800])
cv2.imwrite('/tmp/heads.png', cv2.cvtColor(np.vstack([np.hstack(rows[:4]), np.hstack(rows[4:] + [rows[0]])]), cv2.COLOR_RGB2BGR))
