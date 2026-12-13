"""The raccoon's bin stands on the ground: the pizza box it stood half on is taken out of the wide backgrounds
(the shell draws a contact shadow under the bin). Run after make_smoke.py, which writes base.jpg.
Usage: python3 source/tools/make_ground.py   (from games/dumpster-fire)"""
import os
import shutil

import cv2
import numpy as np

BOX = np.array([[2190, 1218], [2318, 1188], [2408, 1212], [2410, 1272], [2348, 1372], [2192, 1336]], np.int32)
for name in ['base.jpg', 'bonus.jpg']:
    keep = os.path.join('source/art/backgrounds', name)
    if not os.path.exists(keep):
        shutil.copy(os.path.join('assets/backgrounds', name), keep)
    path = os.path.join('assets/backgrounds', name)
    img = cv2.imread(path if name == 'base.jpg' else keep)
    mask = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(mask, [BOX], 255)
    mask = cv2.dilate(mask, np.ones((15, 15), np.uint8))
    clean = cv2.inpaint(img, mask, 15, cv2.INPAINT_TELEA)
    # the lower part, seen between the bin's wheels, is plain ground: each column takes the ground's colour from
    # just below the box, softly blended in
    ground = clean[1385:1430].astype(np.float32).mean(axis=0)
    low = mask.copy()
    low[:1262] = 0
    a = cv2.GaussianBlur(low, (0, 0), 6).astype(np.float32)[..., None] / 255
    fill = np.broadcast_to(ground[None], clean.shape).astype(np.float32)
    clean = (clean * (1 - a) + fill * a).astype(np.uint8)
    cv2.imwrite(path, clean, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(name, 'box taken out')
