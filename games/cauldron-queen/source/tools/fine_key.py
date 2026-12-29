"""A finer cut-out than key_clips.key, for clips shown large (28 Dec 2026: "low quality image on the win screen"). The film's colour is
stored at half its size, which left stair-steps round her; so the frame is enlarged first, the green is measured on smoothed colour,
and the edge is drawn half a pixel inside her, where no screen light is left."""
import cv2, numpy as np
def fine(f, size, sharp=.55):
    """f: BGR frame; size: (w, h) wanted. Returns BGRA."""
    g = cv2.resize(f, size, interpolation=cv2.INTER_LANCZOS4)
    s = max(1., size[1] / f.shape[0]); y = cv2.cvtColor(g, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    for i in (1, 2): y[..., i] = cv2.GaussianBlur(y[..., i], (0, 0), .9 * s)
    soft = np.clip(cv2.cvtColor(np.clip(y, 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2BGR), 0, 255).astype(np.float32); p = g.astype(np.float32)
    bg = np.median(np.concatenate([f[:40, :40].reshape(-1, 3), f[:40, -40:].reshape(-1, 3)]), 0).astype(np.float32)
    k = (soft[..., 1] - np.maximum(soft[..., 2], soft[..., 0])) / max(1., bg[1] - max(bg[0], bg[2]))
    a = np.clip(1 - (k - .05) / .62, 0, 1); a = cv2.GaussianBlur(a, (0, 0), .8 * s); a = np.clip((a - .5) / .42, 0, 1); a = a * a * (3 - 2 * a)
    n, l, st, _ = cv2.connectedComponentsWithStats((a > .35).astype(np.uint8)); keep = np.isin(l, [i for i in range(1, n) if st[i, 4] > 26 * s * s]).astype(np.uint8)
    a *= cv2.dilate(keep, np.ones((5, 5), np.uint8))
    c = np.clip((p - (1 - a[..., None]) * bg) / np.maximum(a, .25)[..., None], 0, 255)
    rim = cv2.GaussianBlur((cv2.erode((a > .98).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(4 * s) + 1,) * 2)) < 1).astype(np.float32), (0, 0), s)
    lim = .55 * c[..., 2] + .36 * c[..., 0] + 2
    c[..., 1] = c[..., 1] * (1 - rim) + np.minimum(c[..., 1], lim) * rim
    # hair and straw thrown about let the screen shine through far in from the edge: there, yellow goes back to orange
    near = cv2.dilate((a < .97).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(26 * s) + 1,) * 2)) > 0
    yellow = cv2.GaussianBlur((near & (c[..., 2] > 90) & (c[..., 0] < .5 * c[..., 2]) & (c[..., 1] > .58 * c[..., 2])).astype(np.float32), (0, 0), 1.6 * s)
    c[..., 1] = c[..., 1] * (1 - yellow) + np.minimum(c[..., 1], .54 * c[..., 2] + .2 * c[..., 0]) * yellow
    # the rim's own colour comes from just inside her, so no pale or brown line is left
    inside = (a > .9).astype(np.float32)[..., None]; b = cv2.GaussianBlur(c * inside, (0, 0), 2 * s) / np.maximum(cv2.GaussianBlur(inside, (0, 0), 2 * s)[..., None], 1e-3)
    t = (np.clip((.9 - a) / .5, 0, 1) * 1)[..., None]; c = c * (1 - t) + b * t
    if sharp: c = np.clip(c + sharp * (c - cv2.GaussianBlur(c, (0, 0), 1.3 * s)), 0, 255)
    return np.dstack([c, a * 255]).astype(np.uint8)
