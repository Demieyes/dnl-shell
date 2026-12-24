"""The shop at dusk and at midnight (source/backgrounds, 2560x1440) -> the game's pictures and their life maps (shell/sceneLife.ts:
green hangs and sways, or floats at midnight; blue glows). Coordinates are on a 1600x900 copy.
    python3 source/tools/make_scenes.py          (from games/cauldron-queen)"""
import os

import cv2
import numpy as np

B = 'assets/backgrounds/'
W, H = 768, 432
K = W / 1600


def soft(shapes, blur, W=W, H=H, K=K):
    m = np.zeros((H, W), np.uint8)
    for x0, y0, x1, y1 in shapes:
        cv2.ellipse(m, (round((x0 + x1) / 2 * K), round((y0 + y1) / 2 * K)), (max(2, round((x1 - x0) / 2 * K)), max(2, round((y1 - y0) / 2 * K))), 0, 0, 360, 255, -1)
    return cv2.GaussianBlur(m, (0, 0), blur).astype(np.float32) / 255


def glow(small, hues, sat, val, y=1.0):
    H, W = small.shape[:2]
    h, s, v = cv2.split(cv2.cvtColor(small, cv2.COLOR_BGR2HSV))
    m = np.zeros((H, W), bool)
    for a, b in hues:
        m |= (h >= a) & (h <= b)
    m &= (s > sat) & (v > val)
    m[round(H * y):] = False
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return np.clip(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.2) * 1.25, 0, 1)


def save(name, green, blue):
    red = np.zeros(green.shape, np.float32)
    cv2.imwrite(B + name, (np.dstack([blue, green, red]) * 255).astype(np.uint8))


HERBS = [(440, 90, 535, 245), (535, 80, 615, 190), (715, 60, 785, 175), (850, 60, 915, 175), (930, 75, 1005, 205), (1070, 90, 1135, 230)]
VINES = [(120, 10, 260, 215), (190, 180, 235, 285), (1440, 215, 1510, 365), (1500, 175, 1600, 230)]
FLOATING = [(65, 50, 125, 115), (65, 95, 180, 218), (190, 155, 255, 235), (250, 105, 302, 215), (300, 175, 360, 250), (380, 170, 490, 290), (60, 255, 140, 335), (190, 280, 285, 385), (60, 380, 145, 465),
            (195, 445, 275, 535), (345, 290, 545, 450), (305, 410, 360, 500), (350, 455, 450, 555), (485, 435, 615, 510), (228, 550, 410, 680), (190, 610, 265, 710), (860, 440, 920, 525), (950, 455, 1035, 530),
            (1030, 380, 1160, 485), (1085, 315, 1160, 385), (1105, 485, 1175, 560), (1135, 210, 1215, 340), (1195, 175, 1260, 245), (1450, 40, 1590, 230), (365, 40, 450, 155), (575, 55, 635, 140), (980, 40, 1050, 160),
            (490, 105, 575, 185), (670, 0, 765, 145), (880, 60, 975, 180), (1065, 40, 1170, 175), (1330, 345, 1585, 755), (390, 620, 1210, 780)]

# the upright pictures, on a 900x1600 copy
TALL_HERBS = [(170, 80, 275, 265), (260, 70, 335, 190), (430, 60, 505, 185), (570, 65, 650, 205), (645, 85, 730, 240)]
TALL_VINES = [(0, 235, 145, 375), (790, 480, 890, 690)]
TALL_FLOATING = [(30, 0, 220, 130), (200, 70, 305, 175), (365, 50, 435, 205), (445, 0, 545, 175), (570, 110, 655, 215), (640, 45, 730, 235), (735, 70, 810, 210), (815, 55, 880, 175), (30, 160, 95, 275), (70, 215, 140, 335),
                 (260, 175, 355, 255), (795, 185, 855, 315), (735, 280, 795, 395), (705, 390, 885, 550), (640, 520, 790, 630), (805, 555, 880, 670), (730, 620, 800, 710), (805, 675, 890, 760), (670, 715, 740, 785),
                 (700, 775, 850, 895), (685, 770, 885, 1245), (195, 450, 250, 535), (30, 375, 120, 495), (125, 415, 185, 520), (30, 525, 110, 620), (45, 645, 130, 730), (155, 665, 235, 760), (10, 1240, 890, 1450)]

if __name__ == '__main__':
    for src, wide in (('shop', 'base'), ('midnight', 'bonus')):
        a = cv2.imread(f'source/backgrounds/{src}.png')
        a = cv2.convertScaleAbs(a, alpha=.86 if wide == 'base' else .9)  # a step darker than painted: the board and the witch stand out
        cv2.imwrite(f'{B}{wide}.jpg', a, [cv2.IMWRITE_JPEG_QUALITY, 90])
        s = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
        tall = f'source/backgrounds/{src}-tall.png'
        if os.path.exists(tall):
            t = cv2.resize(cv2.imread(tall), (1440, 2560), interpolation=cv2.INTER_CUBIC)
        else:  # a stand-in until the upright pictures are made: the fireplace side
            t = cv2.resize(a[:, 1750:2560], (1440, 2560), interpolation=cv2.INTER_CUBIC)
        if os.path.exists(tall):
            t = cv2.convertScaleAbs(t, alpha=.86 if wide == 'base' else .9)
        cv2.imwrite(f'{B}{wide}.portrait.jpg', t, [cv2.IMWRITE_JPEG_QUALITY, 88])
        if wide == 'base':
            fire = 1 - soft([(1160, 300, 1500, 700)], 14)
            save('life.png', np.clip(soft(HERBS + VINES, 4), 0, 1), np.maximum(glow(s, [(90, 118), (128, 172)], 105, 205, .74), glow(s, [(12, 32)], 60, 244, .6)) * fire)
        else:
            save('life-bonus.png', np.clip(soft(FLOATING, 7), 0, 1), glow(s, [(28, 75), (140, 172)], 95, 190))

        # its own life map
        TW, TH = 432, 768
        q = cv2.resize(t, (TW, TH), interpolation=cv2.INTER_AREA)
        size = dict(W=TW, H=TH, K=TW / 900)
        if not os.path.exists(tall):
            save('life.portrait.png' if wide == 'base' else 'life-bonus.portrait.png', np.zeros((TH, TW), np.float32), np.zeros((TH, TW), np.float32))
        elif wide == 'base':
            fire = 1 - soft([(110, 880, 440, 1270)], 12, **size)
            save('life.portrait.png', soft(TALL_HERBS + TALL_VINES, 4, **size), np.maximum(glow(q, [(90, 118), (128, 172)], 105, 180, .56), glow(q, [(12, 32)], 60, 208, .5)) * fire)
        else:
            save('life-bonus.portrait.png', soft(TALL_FLOATING, 7, **size), glow(q, [(28, 75), (140, 172)], 95, 170))
