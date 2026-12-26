"""Frame, logo and scenes from their source pictures. Run from the repo root."""
import sys
import cv2, numpy as np
from PIL import Image
S, A = 'games/hot-mess/source/', 'games/hot-mess/assets/'

def frame():
    a = np.array(Image.open(S + 'frame.png').convert('RGBA')); a[a[..., 3] < 12] = 0
    al = a[..., 3] > 128; H, W = al.shape
    def window(al):
        cy, cx = al.shape[0] // 2, al.shape[1] // 2
        l = cx - np.argmax(al[cy, :cx][::-1]); r = cx + np.argmax(al[cy, cx:])
        # below the sign and between the ropes: the straight edges of the bars
        xs = [cx - 250, cx + 250] if al.shape[1] > 1400 else [cx - 150, cx + 150]
        t = max(cy - np.argmax(al[:cy, x][::-1]) for x in xs + [cx]); b = min(cy + np.argmax(al[cy:, x]) for x in xs)
        return l, t, r, b
    l, t, r, b = window(al); print('drawn opening', l, t, r, b, (r - l) / (b - t))
    cut = round(((r - l) - 1.2 * (b - t)) / 2)
    # take a plain piece of plank out of each side: from just past the rope towards the sign
    x0, x1 = l + 72, r - 72 - cut
    keep = np.r_[0:x0, x0 + cut:x1, x1 + cut:W]; a = a[:, keep]
    # the pepper bunches come off (they crowded the logo and were cut off on phones): the top corners are the clean
    # bottom ones turned over; the sign and the plain top bar either side of it stay
    l, t, r, b = window(a[..., 3] > 128); top = a.copy(); mid = (t + b) // 2
    rows = np.clip(t + b - 1 - np.arange(mid), 0, a.shape[0] - 1); a[:mid] = a[rows]
    # only the sign itself comes from the drawn top bar: it is the one thing that stands taller than the bar
    y = np.nonzero(top[:, l + 90, 3] > 128)[0][0] - 8; xs = np.nonzero(top[y, l + 90:r - 90, 3] > 128)[0] + l + 90; sx0, sx1 = xs[0], xs[-1] + 1
    sign = top[:t + 14, sx0:sx1]; a[:t + 14, sx0:sx1] = np.where(sign[..., 3:] > 8, sign, a[:t + 14, sx0:sx1])
    im = Image.fromarray(a); box = im.getchannel('A').getbbox(); im = im.crop(box)
    w = window(np.array(im)[..., 3] > 128)
    k = 1400 / im.width; im = im.resize((1400, round(im.height * k)), Image.LANCZOS); im.save(A + 'frame/reels.png')
    w = [round(v * k) for v in w]; print(f'frameArt: {{ size: [{im.width}, {im.height}], window: [{w[0]}, {w[1]}, {w[2]-w[0]}, {w[3]-w[1]}] }}')

def logo():
    a = np.array(Image.open(S + 'logo.png').convert('RGB')); near = (a.min(axis=2) > 232).astype(np.uint8); ff = near.copy()
    cv2.floodFill(ff, np.zeros((a.shape[0] + 2, a.shape[1] + 2), np.uint8), (2, 2), 2)
    hole = np.zeros_like(near); n, lab, st, _ = cv2.connectedComponentsWithStats((ff == 1).astype(np.uint8))
    for i in range(1, n):  # the middle of the O is a hole, the letters' white highlights are not
        if st[i][4] > 3000: print('hole', st[i]); hole |= (lab == i).astype(np.uint8)
    m = ((ff != 2) & (hole == 0)).astype(np.uint8); inner = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=2)
    al = np.where(inner > 0, 255, np.where(m > 0, np.clip((250 - a.min(axis=2).astype(float)) * 1.25, 0, 255), 0)).astype(np.uint8)
    e = (m > 0) & (inner == 0); a[e] = np.minimum(a[e], 40)
    im = Image.fromarray(np.dstack([a, al])); im = im.crop(im.getchannel('A').getbbox()); im.thumbnail((1180, 580), Image.LANCZOS)
    c = Image.new('RGBA', (1200, 600)); c.paste(im, ((1200 - im.width) // 2, (600 - im.height) // 2)); c.save(A + 'titles/logo.png')

def cv2_sharp(im):
    a = np.array(im); return Image.fromarray(cv2.addWeighted(a, 1.6, cv2.GaussianBlur(a, (0, 0), 2.2), -0.6, 0))

def scenes(names):
    for src, out in names:
        im = Image.open(f'{S}{src}.png').convert('RGB'); W, H = im.size
        big = lambda c, size: cv2_sharp(c.resize(size, Image.LANCZOS))
        h = round(W * 9 / 16); y = round((H - h) * 0.55); big(im.crop((0, y, W, y + h)), (2560, 1440)).save(f'{A}backgrounds/{out}.jpg', quality=88)
        # phones: the scene's own upright picture
        im = Image.open(f'{S}{src}-tall.png').convert('RGB'); W, H = im.size; w = round(H * 9 / 16); x = (W - w) // 2
        big(im.crop((x, 0, x + w, H)), (1440, 2560)).save(f'{A}backgrounds/{out}.portrait.jpg', quality=86)

if __name__ == '__main__':
    if 'frame' in sys.argv: frame()
    if 'logo' in sys.argv: logo()
    if 'scenes' in sys.argv: scenes([('scene-sunset', 'base'), ('scene-night', 'bonus')])
