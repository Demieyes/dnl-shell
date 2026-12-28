"""Chunky raised lettering for the wild flag and the bonus chest: a bevelled face, a thick side below it, a dark outline.
Every tone is a flat step, so it has depth and still matches the symbols (Dylan, 28 Dec 2026: "the FS should not be flat, neither
should the Wild")."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = '/home/claude/fonts/TitanOne.ttf'; INK = (38, 12, 10)
GOLD = dict(face=[(255, 236, 120), (255, 206, 56), (247, 170, 28)], lit=(255, 251, 214), low=(196, 104, 14), side=[(168, 74, 14), (122, 44, 12)])
ICE = dict(face=[(255, 255, 255), (214, 246, 255), (140, 220, 248)], lit=(255, 255, 255), low=(44, 142, 206), side=[(22, 104, 172), (14, 66, 124)])
el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2)
def letters(glyphs, size, tones, N=512, Q=3, deep=20, bevel=9, ink=9, bend=0):
    """glyphs: (letter, x, y, turn, scale) in N-pixel places. Returns an N x N RGBA picture."""
    n = N * Q; out = Image.new('RGBA', (n, n))
    for ch, x, y, turn, sc in glyphs:
        f = ImageFont.truetype(FONT, int(size * sc * Q)); m = Image.new('L', (n, n)); ImageDraw.Draw(m).text((x * Q, y * Q), ch, font=f, fill=255, anchor='mm')
        m = np.array(m.rotate(turn, Image.BICUBIC, center=(x * Q, y * Q))) > 127
        m = cv2.dilate(m.astype(np.uint8), el(2 * Q)) > 0
        block = m.copy()
        for k in range(1, deep * Q): block |= np.roll(m, k, 0)
        o = np.zeros((n, n, 4), np.uint8); o[cv2.dilate(block.astype(np.uint8), el(ink * Q)) > 0] = (*INK, 255)
        o[block] = (*tones['side'][1], 255)
        half = m.copy()
        for k in range(1, deep * Q // 2): half |= np.roll(m, k, 0)
        o[half] = (*tones['side'][0], 255)
        ys = np.where(m.any(1))[0]; a, b = ys[0], ys[-1]; yy = (np.arange(n)[:, None] - a) / (b - a)
        o[m] = (*tones['face'][2], 255); o[m & (yy < .74)] = (*tones['face'][1], 255); o[m & (yy < .4)] = (*tones['face'][0], 255)
        d = cv2.GaussianBlur(cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5), (0, 0), 2 * Q)
        gy, gx = cv2.Sobel(d, cv2.CV_32F, 0, 1), cv2.Sobel(d, cv2.CV_32F, 1, 0); light = (gx * .45 + gy * .9) / (np.hypot(gx, gy) + 1e-3)
        edge = m & (cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5) < bevel * Q)
        o[edge & (light > .35)] = (*tones['lit'], 255); o[edge & (light < -.35)] = (*tones['low'], 255)
        out.alpha_composite(Image.fromarray(o))
    return out.resize((N, N), Image.LANCZOS)
