"""The reel frame: the leftover flame scraps at the top corners (from when the frame was cut out of the flame
version) are taken off, and every edge gets the black outline the rest of the frame has (the top corner plates
were cut flat with none). Reads source/art/frame/reels_orig.png (copied there the first time), writes
assets/frame/reels.png. Usage: python3 source/tools/fix_frame.py   (from games/dumpster-fire)"""
import os
import shutil

import cv2
import numpy as np

ORIG = 'source/art/frame/reels_orig.png'
if not os.path.exists(ORIG):
    shutil.copy('assets/frame/reels.png', ORIG)
img = cv2.imread(ORIG, cv2.IMREAD_UNCHANGED).astype(np.float32)
b, g, r, a = img[..., 0], img[..., 1], img[..., 2], img[..., 3]
H, W = a.shape
# flame scraps: orange or red, not the plates' yellow, in the top band at either corner
ys, xs = np.mgrid[0:H, 0:W]
corner = (ys < 125) & ((xs < 70) | (xs > W - 70))
scrap = corner & (r > 170) & (g < 170) & (b < 90)
a[scrap] = 0
# and the flame's own dark outline left behind: thin strokes in the corners, gone with an opening
# (the plates were cut flat at the bar's top edge; above it, at the corners, nothing of the frame belongs)
TOP = int(np.argmax((a[:, W // 2] > 128)))  # the top bar's first row, in the middle of the frame
a[(ys < TOP + 2) & ((xs < 180) | (xs > W - 180))] = 0
a[(ys < TOP + 26) & ((xs < 10) | (xs > W - 10))] = 0  # the old flame's outline hooking round the plates' outer corners
# loose bits left in the corners (pieces of the old flame's outline), not joined to the frame
n, labels, stats, _ = cv2.connectedComponentsWithStats((a > 40).astype(np.uint8), connectivity=4)
for i in range(1, n):
    if stats[i, cv2.CC_STAT_AREA] < 2000:
        a[labels == i] = 0
# an outline round everything: the frame's own edge colour, a near-black brown
solid = (a > 128).astype(np.uint8)
ring = cv2.dilate(solid, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) - solid
soft = cv2.GaussianBlur(ring.astype(np.float32), (0, 0), 0.8)
edge = np.array([14, 10, 26], np.float32)  # BGR of the frame's outline
out = img.copy()
out[..., 3] = a
mask = (soft > 0.02) & (a < 250)
k = soft[mask][:, None]
out[mask, :3] = out[mask, :3] * (1 - k) * (out[mask, 3:4] / 255) + edge * (1 - (1 - k) * (out[mask, 3:4] / 255))
out[mask, 3] = np.maximum(out[mask, 3], soft[mask] * 255)
cv2.imwrite('assets/frame/reels.png', np.clip(out, 0, 255).astype(np.uint8))
print('frame fixed:', int(scrap.sum()), 'scrap pixels removed')
