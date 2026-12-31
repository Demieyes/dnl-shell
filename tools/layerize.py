"""layerize: one flat cartoon symbol picture split into layers, in code, at no cost.

Why (Dylan, 30 Dec 2026, on the Exoframe Labs thread about their Yokai Lantern scatter: "Apply it to ours but without me
editing anything"): their symbols are not one picture nudged about. The picture is split into the parts that have to move
on their own (body, hair, eyes, mouth, brows), the pixels each part was hiding are rebuilt, the parts are put back on the
SAME canvas in the SAME place under clear names, the stack is checked against the original, and only then is it animated:
the frame and the body hold still, the loose ends swing from pinned roots, the face blinks. Trash Alley, the studio's game
that passed review, was made the same way (Layer's Layerize at 0.73 credits a layer; games/dumpster-fire/source/layers).

This tool does the split without an image model and without a hand in Photoshop. It works on the studio's flat cartoon
art (flat fills inside dark outlines), where it can be exact:

- the picture is read as dark outline ("ink") and filled areas ("paint"); a part is named by a point inside each of its
  filled areas (picture units: 0,0 top left, 1,1 bottom right);
- a part that sits ON something (kind "decal": an eye on a face, a label on a bottle) takes its whole outline with it, and
  the surface under it is rebuilt in the surface's own flat colour;
- a part that sticks OUT of something (kind "limb": a claw, a stem, a flame) takes the outline on its own side; the line
  it shares with its neighbour stays on both, so no gap opens when it turns on its joint. Best of all is to cut a loose end
  THROUGH its own material and pin it there (clip=box: a stalk above its cap, a leaf's tip, flames above the pot): nothing
  rebuilt is ever shown. A part drawn behind the body (z=-1) can go on under its neighbour in its own colour (tuck=0.05:
  a crown behind a cap, a bone in the meat); one lying over its neighbour can have the neighbour continued under it
  (under=0.03: what lies beside it carried on under it, colour and alpha), so keep such turns small;
- every layer is written whole-canvas, never trimmed, bottom to top, with layers.json (the format the rigging tool and
  Trash Alley's layers use);
- the fit check is automatic: the stack at rest is laid over the original and the difference is measured. A split that
  does not give the original picture back is refused (exit 1).

A game lists its parts in games/<id>/source/layers.py:   PARTS = {'H3': [dict(name='claw_l', kind='limb', seeds=[...]), ...]}
(top-most part LAST), then from the repo root:

    python3 tools/layerize.py --map <game> SYMBOL ...   the filled areas, numbered, with a seed point inside each
    python3 tools/layerize.py <game> [SYMBOL ...]

It writes games/<id>/source/layers/<SYMBOL>/NN_name.png + layers.json and a picture to look at:
/tmp/layers/<game>-<SYMBOL>.png (the original, the stack, then each layer on its own over grey, with what was rebuilt).
"""
import importlib.util
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = 0.42  # a pixel no channel of which is brighter than this is outline
LEVEL = {'ink': INK}
FIT = 2.5  # the stack may differ from the original by at most this many 255ths on average over the symbol's pixels


def load(path, size=None):
    im = Image.open(path).convert('RGBA')
    if size and im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255


def over(bottom, top):
    """Straight-alpha top over straight-alpha bottom."""
    ta, ba = top[..., 3:4], bottom[..., 3:4]
    a = ta + ba * (1 - ta)
    rgb = (top[..., :3] * ta + bottom[..., :3] * ba * (1 - ta)) / np.maximum(a, 1e-6)
    return np.concatenate([rgb, a], axis=2)


def read(img):
    solid = img[..., 3] > 0.5
    ink = solid & (img[..., :3].max(axis=2) < LEVEL['ink'])
    paint = solid & ~ink
    labels, n = ndimage.label(paint)
    return ink, paint, labels, n


def regions_of(part, labels, size, img=None, paint=None):
    out = np.zeros(labels.shape, bool)
    if part.get('tint'):  # a part with no outline of its own (a flame printed on a label): what is not the surface's colour inside a box
        x0, y0, x1, y1 = [int(round(c * (size - 1))) for c in part['tint']]
        inside = np.zeros(labels.shape, bool)
        inside[y0:y1 + 1, x0:x1 + 1] = True
        edge = inside & ~ndimage.binary_erosion(inside, iterations=3) & paint
        surface = np.median(img[edge][:, :3], axis=0)
        out |= inside & paint & (np.abs(img[..., :3] - surface).max(axis=2) > part.get('tintBy', 0.16))
        out = ndimage.binary_propagation(ndimage.binary_opening(out, iterations=1), mask=out)  # specks go, thin tips stay
        lab, k = ndimage.label(out)
        if k > 1:  # the one piece meant, not a speck of another colour beside it
            out = lab == (1 + np.argmax(ndimage.sum(out, lab, range(1, k + 1))))
        out = ndimage.binary_dilation(out, iterations=part.get('tintGrow', 3)) & inside & paint  # and its soft rim, so none of it stays behind on the surface
    for u, v in part.get('seeds', []):
        x, y = int(round(u * (size - 1))), int(round(v * (size - 1)))
        k = labels[y, x]
        if k == 0:  # the point fell on a line: the nearest filled area within a few pixels
            y0, y1, x0, x1 = max(0, y - 4), y + 5, max(0, x - 4), x + 5
            near = labels[y0:y1, x0:x1]
            if not near.any():
                raise SystemExit(f"{part['name']}: the point ({u}, {v}) is on an outline, not inside a filled area")
            k = np.bincount(near[near > 0]).argmax()
        out |= labels == k
    if part.get('box'):  # every filled area lying (nearly) wholly inside a box (x0, y0, x1, y1), such as a row of teeth
        x0, y0, x1, y1 = [int(round(c * (size - 1))) for c in part['box']]
        inside = np.zeros(labels.shape, bool)
        inside[y0:y1 + 1, x0:x1 + 1] = True
        for k in np.unique(labels[inside]):
            if k and (inside & (labels == k)).sum() > 0.85 * (labels == k).sum():
                out |= labels == k
    if part.get('clip'):  # keep only what lies inside a box: one filled area shared by two parts is split there
        x0, y0, x1, y1 = [int(round(c * (size - 1))) for c in part['clip']]
        keep = np.zeros(labels.shape, bool)
        keep[y0:y1 + 1, x0:x1 + 1] = True
        out &= keep
    return out


def cut(current, part, size):
    """One part out of the picture as it stands: returns (the part's layer, the picture without it, pixels rebuilt)."""
    ink, paint, labels, _ = read(current)
    mine = regions_of(part, labels, size, current, paint)
    if not mine.any():
        raise SystemExit(f"{part['name']}: no filled area found")
    others = paint & ~mine
    d_mine = ndimage.distance_transform_edt(~mine)
    d_other = ndimage.distance_transform_edt(~others) if others.any() else np.full(mine.shape, 1e9)
    reach = part.get('reach', 0.022) * size  # how far the part's own outline lies from its fill
    seen = current[..., 3] > 0.004
    decal = part.get('kind', 'limb') == 'decal'
    extra = np.zeros(mine.shape, bool)  # outline the part owns beyond its reach (a pupil that runs into a brow): circles (x, y, r)
    yy, xx = np.mgrid[0:size, 0:size]
    for u, v, r in part.get('ink', []):
        extra |= ink & ((xx - u * (size - 1)) ** 2 + (yy - v * (size - 1)) ** 2 <= (r * size) ** 2)
    if part.get('lid'):  # the pupil: the outline-dark blob inside the white of the eye
        hull = np.zeros(mine.shape, np.uint8)
        cv2.fillConvexPoly(hull, cv2.convexHull(np.argwhere(mine)[:, ::-1].astype(np.int32)), 1)
        extra |= ink & ndimage.binary_dilation(hull > 0, iterations=2)
    if decal:
        # the whole outline goes with it, and two pixels more: the soft rim of the line
        mask = ndimage.binary_dilation(ndimage.binary_fill_holes(mine | extra | (ink & (d_mine <= reach))), iterations=2) & seen
        shared = np.zeros(mask.shape, bool)
    else:
        if part.get('own'):
            # a part lying ON the picture (a run of butter over the kernels): of the lines round it only its own outline,
            # the band within reach of its fill; the lines of what it lies on (the kernels' grid) stay where they are
            mask = mine | extra | (seen & ~paint & ~ink & (d_mine <= d_other)) | (ink & (d_mine <= reach))
        else:
            mask = mine | extra | (seen & ~paint & (d_mine <= d_other)) | (ink & (d_mine <= reach))
        # skip=[(x, y, r)]: a bit of somebody else's line that lies on the part's side of the gap (the tip of a brow poking
        # out beside a flame) stays where it is; left in the part it rides along as a speck in mid-air
        for u, v, r in part.get('skip', []):
            mask &= ~((xx - u * (size - 1)) ** 2 + (yy - v * (size - 1)) ** 2 <= (r * size) ** 2)
        if part.get('clip'):
            x0, y0, x1, y1 = [int(round(c * (size - 1))) for c in part['clip']]
            keep = np.zeros(mask.shape, bool)
            # exactly the box: its edge IS the cut, and the rig pins the part on that very row (a cut eleven pixels past
            # the joint moved against the part and showed as a tick at a stalk's foot)
            keep[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = True
            mask &= keep
        # only what hangs together with the part's own fill: a crumb of a neighbour's outline that fell on its side of the
        # gap would ride along with it as a speck floating in mid-air
        lab, k = ndimage.label(mask)
        if k > 1:
            mask &= np.isin(lab, np.unique(lab[mine & mask]))
        shared = ink & (d_other <= reach) & mask  # the line between the part and its neighbour stays on both
        if part.get('own'):  # its line is its own alone (a run of butter lying on the cob): left on both, a stretch doubled it
            shared = np.zeros(mask.shape, bool)
    tucked = None
    if not decal and part.get('tuck') and others.any():
        # the part is drawn BEHIND its neighbour (z: -1) and goes on under it this far in its own colour, with no line of
        # its own there: when it turns or lifts, more of it comes out from behind, never a gap or a doubled line
        own = ndimage.binary_erosion(mine, iterations=3)
        _, (iy, ix) = ndimage.distance_transform_edt(~(own if own.any() else mine), return_indices=True)
        # under the neighbour's fill and the line between them, but never out to the symbol's own edge: a tucked pixel there
        # would swing out past the silhouette as a whisker
        inner = ndimage.binary_erosion(current[..., 3] > 0.98, iterations=part.get('tuckIn', 12))
        zone = inner & (others | (ink & (d_other <= part['tuck'] * size))) & (d_mine <= part['tuck'] * size)
        if part.get('tuckAt'):  # only round its joint (x, y, radius): elsewhere what was tucked would slide out beside the body
            u, v, r = part['tuckAt']
            zone &= (xx - u * (size - 1)) ** 2 + (yy - v * (size - 1)) ** 2 <= (r * size) ** 2
        if part.get('_avoid') is not None:  # never over another part that is also drawn behind the body (two feelers side by side)
            zone &= ~ndimage.binary_dilation(part['_avoid'], iterations=int(reach) + 2)
        zone = zone | (ndimage.binary_dilation(zone, iterations=3) & mine)  # and the soft rim of its own old outline there
        tucked = (zone, current[iy, ix])
        mask = mask | zone
    # the layer: the picture under the mask; where the picture is solid its edge fades over the two pixels outside it
    soft = np.clip(cv2.GaussianBlur(ndimage.binary_dilation(mask, iterations=1).astype(np.float32), (0, 0), 0.9) * 1.25, 0, 1)
    w = np.where(mask, 1.0, np.where(current[..., 3] > 0.95, soft, 0.0)).astype(np.float32)
    layer = current.copy()
    layer[..., 3] = current[..., 3] * w
    if tucked is not None:
        zone, colour = tucked
        wgt = (zone | mine).astype(np.float32)[..., None]
        melt = cv2.GaussianBlur(np.where(zone[..., None], colour, current) * wgt, (0, 0), 1.5) / np.maximum(cv2.GaussianBlur(wgt, (0, 0), 1.5)[..., None], 1e-4)
        layer = np.where(zone[..., None], melt, layer)
        layer[..., 3] = np.where(zone, 1.0, layer[..., 3])
        shared = shared | zone  # the neighbour keeps every pixel of its own there: it is on top
    gone = mask & ~shared
    rest = current.copy()
    rebuilt = 0
    if decal:
        # the surface it sat on (the filled area with the longest border round the part), continued in its own flat colour
        band = ndimage.binary_dilation(mask, iterations=6) & ~ndimage.binary_dilation(mask, iterations=1)
        ring = band & others
        if ring.sum() > 0.3 * (band & seen).sum():
            host = labels == np.bincount(labels[ring]).argmax()
            flat = np.median(current[host & ndimage.binary_dilation(mask, iterations=14) & ~mask], axis=0)
        elif (band & ink).any():  # it sits on something as dark as the outline (letters on an iron pot)
            flat = np.median(current[band & ink], axis=0)
        else:
            raise SystemExit(f"{part['name']}: a decal must sit on something")
        flat[3] = 1.0
        rest = np.where(gone[..., None], flat, current)
        if part.get('fill') == 'near':
            # it lies over more than one surface (a tongue: half in the dark of the mouth, half over the chin): each pixel
            # under it takes the colour of the nearest pixel beside it, so a wag shows mouth by the mouth and skin by the skin
            _, (iy, ix) = ndimage.distance_transform_edt(mask, return_indices=True)
            rest = np.where(gone[..., None], current[iy, ix], current)
        melt = cv2.GaussianBlur(rest, (0, 0), 1.6)  # its edge melts into the surface round it
        rest = np.where(gone[..., None], melt, rest)
        # solid under the part; where the part ran out over the symbol's soft edge there is nothing under it
        rest[..., 3] = np.where(gone, (current[..., 3] > 0.98).astype(np.float32), current[..., 3])
        rebuilt = int(gone.sum())
        if part.get('lid'):
            # a closed eye in the symbol's own line: the eye's shape in the skin's own colour inside its own outline (a darker
            # lid read as a patch or a mask to blind readers).
            # It is drawn over the open eye for the few frames of a blink (hidden at rest).
            pts = np.argwhere(mine)[:, ::-1].astype(np.int32)  # the white of the eye: its pupil lies inside this shape
            hull = np.zeros(mask.shape, np.uint8)
            cv2.fillConvexPoly(hull, cv2.convexHull(pts), 1)
            inside = cv2.GaussianBlur(((hull > 0) & mask).astype(np.float32), (0, 0), 0.8)[..., None]
            lid = layer.copy()
            lid[..., :3] = lid[..., :3] * (1 - inside) + flat[:3] * part.get('lidShade', 1.0) * inside
            # the frame between open and shut: the lid half way down, its edge a line in the outline's own colour,
            # following the eye's own shape (an eye squashed flat read as smeared art to blind readers)
            area = (hull > 0) & mask
            cols = np.nonzero(area.any(axis=0))[0]
            top = np.array([np.argmax(area[:, x]) for x in cols], np.float32)
            bot = np.array([size - 1 - np.argmax(area[::-1, x]) for x in cols], np.float32)
            mid = top + 0.5 * (bot - top)
            if len(mid) > 9:
                mid = np.convolve(np.pad(mid, 4, mode='edge'), np.ones(9) / 9, mode='valid')
            edge = np.full(size, -1e9, np.float32)
            edge[cols] = mid
            down = (yy < edge[None, :]) & area
            line = (np.abs(yy - edge[None, :]) <= 1.6) & area
            dark = np.median(current[ink & mask], axis=0) if (ink & mask).any() else np.array([0.15, 0.05, 0.05, 1], np.float32)
            # the shut eye has its lash line, low in the eye and following its shape: without it five blind readers in a row
            # read the shut eyes as "empty holes", "goggles", "switched off"
            low = top + 0.74 * (bot - top)
            if len(low) > 9:
                low = np.convolve(np.pad(low, 4, mode='edge'), np.ones(9) / 9, mode='valid')
            lash = np.full(size, -1e9, np.float32)
            lash[cols] = low
            k = np.clip(cv2.GaussianBlur(((np.abs(yy - lash[None, :]) <= 1.5) & area).astype(np.float32), (0, 0), 0.6)[..., None] * 1.6, 0, 1)
            lid[..., :3] = lid[..., :3] * (1 - k) + dark[:3] * k
            part['_lid'] = lid
            half = layer.copy()
            k = cv2.GaussianBlur(down.astype(np.float32), (0, 0), 0.7)[..., None]
            half[..., :3] = half[..., :3] * (1 - k) + flat[:3] * k
            k = cv2.GaussianBlur(line.astype(np.float32), (0, 0), 0.6)[..., None] * 1.6
            half[..., :3] = half[..., :3] * (1 - np.clip(k, 0, 1)) + dark[:3] * np.clip(k, 0, 1)
            part['_half'] = half
    else:
        rest[..., 3] = np.where(gone, 0.0, current[..., 3])
        if part.get('under'):
            # what lies beside the part goes on under it, this deep: each pixel under it takes the colour AND the alpha of
            # the nearest pixel that is not the part. Above a straight cut through the part's own material that is the row
            # under the cut carried straight up (its outline stays an outline); at its free sides it is the empty
            # background. So a lean shows more of what was beside it: never a hole, never the fill's colour inside a line.
            depth, (iy, ix) = ndimage.distance_transform_edt(mask, return_indices=True)
            grow = gone & (depth <= part['under'] * size)
            rest = np.where(grow[..., None], current[iy, ix], rest)
            rebuilt = int(grow.sum())
    return layer, rest, rebuilt


def layerize(game, symbol, parts, size=512, ink=None):
    LEVEL['ink'] = ink or INK  # a symbol with dark grey fills (an iron pot) gives its own level
    src = os.path.join(ROOT, 'games', game, 'assets', 'symbols', symbol + '.png')
    original = load(src, size)
    current = original.copy()
    layers = []
    # the parts drawn behind the body, as they lie in the picture: one's tuck never covers another
    _, _, labels0, _ = read(original)
    low = {p['name']: regions_of(p, labels0, size, original, read(original)[1]) for p in parts if p.get('z', 1) < 0}
    for p in parts:
        others_low = [m for n, m in low.items() if n != p['name']]
        p['_avoid'] = np.any(others_low, axis=0) if others_low else None
    for part in reversed(parts):  # the top-most part comes off first
        layer, current, rebuilt = cut(current, part, size)
        if part.get('_lid') is not None:
            layers.append((part['name'].replace('eye', 'lid'), part.pop('_lid'), 0))
            layers.append((part['name'].replace('eye', 'half'), part.pop('_half'), 0))
        layers.append((part['name'], layer, rebuilt))
    layers.append((PARTS_BASE.get(symbol, 'body'), current, 0))
    layers.reverse()  # bottom to top
    # parts drawn under the body (z: -1), such as feelers that come out from behind a head
    under = {p['name'] for p in parts if p.get('z', 1) < 0}
    order = [l for l in layers if l[0] in under] + [l for l in layers if l[0] not in under]
    stack = np.zeros_like(original)
    hidden = lambda name: name.startswith('lid') or name.startswith('half')  # a closed or half-closed eye shows only during a blink
    for name, layer, _ in order:
        if not hidden(name):
            stack = over(stack, layer)
    # the fit check: the stack at rest against the original
    seen = original[..., 3] > 0.02
    pm = lambda a: a[..., :3] * a[..., 3:4]
    diff = np.abs(pm(stack) - pm(original)).max(axis=2)
    da = np.abs(stack[..., 3] - original[..., 3])
    mean, worst = float(diff[seen].mean() * 255), float(max(diff.max(), da.max()) * 255)
    out = os.path.join(ROOT, 'games', game, 'source', 'layers', symbol)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    meta = {'width': size, 'height': size, 'from': os.path.relpath(src, ROOT), 'fit': {'mean': round(mean, 3), 'worst': round(worst, 1)}, 'layers': []}
    for i, (name, layer, rebuilt) in enumerate(order):
        f = f'{i + 1:02d}_{name}.png'
        Image.fromarray((np.clip(layer, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(out, f))
        meta['layers'].append({'file': f, 'name': name, 'hidden': False, **({'rest': 'not drawn'} if hidden(name) else {}), **({'rebuilt': rebuilt} if rebuilt else {})})
    json.dump(meta, open(os.path.join(out, 'layers.json'), 'w'), indent=1)
    # the picture to look at
    os.makedirs('/tmp/layers', exist_ok=True)
    cell = 256
    tiles = [('original', original), ('stack at rest', stack)] + [(n, l) for n, l, _ in order]
    sheet = Image.new('RGB', (cell * len(tiles), cell + 22), (70, 70, 84))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    for i, (name, a) in enumerate(tiles):
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').resize((cell, cell), Image.LANCZOS)
        sheet.paste(im, (i * cell, 22), im)
        d.text((i * cell + 5, 5), name, fill=(255, 255, 120))
    sheet.save(f'/tmp/layers/{game}-{symbol}.png')
    ok = mean <= FIT
    print(f"{'ok  ' if ok else 'FAIL'} {symbol}: {len(order)} layers ({', '.join(n for n, _, _ in order)}); the stack differs from the original by {mean:.2f}/255 on average, {worst:.0f}/255 at worst")
    return ok


PARTS_BASE = {}


def draw_map(game, symbol, size=512, ink=None):
    """The picture's filled areas, each in its own colour and numbered, with a point inside each to use as a seed."""
    from PIL import ImageDraw
    LEVEL['ink'] = ink or INK
    img = load(os.path.join(ROOT, 'games', game, 'assets', 'symbols', symbol + '.png'), size)
    ink_, paint, labels, n = read(img)
    cols = np.random.RandomState(3).randint(70, 255, (n + 1, 3))
    m = cols[labels].astype(np.uint8)
    m[ink_] = (0, 0, 0)
    m[img[..., 3] <= 0.5] = (45, 45, 60)
    side = 1000
    im = Image.fromarray(m).resize((side, side), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for k in range(1, 10):
        v = k * side // 10
        d.line([(v, 0), (v, side)], fill=(255, 255, 255), width=1)
        d.line([(0, v), (side, v)], fill=(255, 255, 255), width=1)
        d.text((v + 2, 2), f'.{k}', fill=(255, 255, 0))
        d.text((2, v + 2), f'.{k}', fill=(255, 255, 0))
    sizes = np.bincount(labels.ravel())
    deep = ndimage.distance_transform_edt(paint)
    print(symbol)
    for i, k in enumerate([k for k in sorted(range(1, n + 1), key=lambda k: -sizes[k]) if sizes[k] >= 60], 1):
        y, x = np.unravel_index(np.where(labels == k, deep, 0).argmax(), deep.shape)
        ys, xs = np.nonzero(labels == k)
        print(f'  {i:2d}  {sizes[k]:6d} px  seed ({x / (size - 1):.3f}, {y / (size - 1):.3f})   x {xs.min() / (size - 1):.2f}-{xs.max() / (size - 1):.2f}  y {ys.min() / (size - 1):.2f}-{ys.max() / (size - 1):.2f}')
        d.text((x / (size - 1) * side - 4, y / (size - 1) * side - 6), str(i), fill=(0, 0, 0))
    os.makedirs('/tmp/layers', exist_ok=True)
    im.save(f'/tmp/layers/map-{game}-{symbol}.png')
    print(f'  -> /tmp/layers/map-{game}-{symbol}.png (black: outline; grey: outside)')


if __name__ == '__main__':
    if sys.argv[1] == '--map':  # python3 tools/layerize.py --map <game> SYMBOL ...
        for s in sys.argv[3:]:
            draw_map(sys.argv[2], s)
        sys.exit(0)
    game = sys.argv[1]
    spec = importlib.util.spec_from_file_location('layers_spec', os.path.join(ROOT, 'games', game, 'source', 'layers.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    PARTS_BASE.update(getattr(mod, 'BASE', {}))
    want = sys.argv[2:] or list(mod.PARTS)
    good = [layerize(game, s, mod.PARTS[s], getattr(mod, 'SIZE', 512), getattr(mod, 'INK', {}).get(s)) for s in want]
    sys.exit(0 if all(good) else 1)
