# The backyard at full size (Dylan, Dec 2026: "the background is very low res"). source/backgrounds/yard.png is only 1536 px
# wide and was simply stretched; this uses it redrawn at 4x by the open Real-ESRGAN x4plus network (BSD-3, run here on
# the CPU), kept as source/backgrounds/yard-hd.jpg (3840 x 2160). Writes the wide and the upright scene, same framing as
# make_art.py (whose life maps still fit). Run after make_art.py, which writes the stretched ones.
#   python3 source/tools/sharpen_yard.py [the 4x picture, to renew yard-hd.jpg]
import sys, cv2, numpy as np
HD, B = 'source/backgrounds/yard-hd.jpg', 'assets/backgrounds/'
if len(sys.argv) > 1:
    big, soft = cv2.imread(sys.argv[1]), cv2.imread('source/backgrounds/yard.png')
    big = cv2.resize(big, (3840, 2160), interpolation=cv2.INTER_AREA)
    # the network shifts the colours a touch: the low tones stay those of the original
    low = lambda m: cv2.GaussianBlur(m.astype(np.float32), (0, 0), 24)
    big = np.clip(big + low(cv2.resize(soft, (3840, 2160), interpolation=cv2.INTER_CUBIC)) - low(big), 0, 255).astype(np.uint8)
    cv2.imwrite(HD, big, [cv2.IMWRITE_JPEG_QUALITY, 94])
yard = cv2.imread(HD); k = yard.shape[1] / 1536
wide = cv2.resize(yard, (2560, 1440), interpolation=cv2.INTER_AREA)
x0, cw, top, T, W = round(868 * k), round(660 * k), 400, 2560, 1440
m = cv2.resize(yard[:, x0:x0 + cw], (W, round(864 * W / 660)), interpolation=cv2.INTER_AREA).astype(np.float32); low = T - top - len(m)
ramp = lambda a, b, n: np.linspace(a, b, n)[:, None, None]
tall = np.clip(np.vstack([m[:top][::-1] * ramp(.84, 1, top), m, m[-low:][::-1] * ramp(1, .8, low)]), 0, 255).astype(np.uint8)
for n in ('base', 'bonus'):
    cv2.imwrite(f'{B}{n}.jpg', wide, [cv2.IMWRITE_JPEG_QUALITY, 90]); cv2.imwrite(f'{B}{n}.portrait.jpg', tall, [cv2.IMWRITE_JPEG_QUALITY, 88])
