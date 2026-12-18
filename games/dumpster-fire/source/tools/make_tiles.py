"""Dumpster Fire symbol tiles (board.tiles): a dark metal plate behind each low symbol, and a plate with a hot
orange-gold rim and a warm inner glow behind each high symbol, so the board reads as a grid and the highs stand out
as premium. Drawn with cairo at 256 px, written to assets/ui/tile-low.png and tile-high.png."""
import math, sys, cairocffi as cairo
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets/ui'
S = 256

def rr(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def tile(path, rim_a, rim_b, glow, rivets):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(surf)
    m, r = 10, 34
    # soft drop shadow
    for k in range(6):
        rr(c, m + 2, m + 6 + k, S - 2 * m - 4, S - 2 * m - 4, r); c.set_source_rgba(0, 0, 0, 0.06); c.fill()
    # rim: a vertical gradient band
    rr(c, m, m, S - 2 * m, S - 2 * m, r)
    g = cairo.LinearGradient(0, m, 0, S - m); g.add_color_stop_rgb(0, *rim_a); g.add_color_stop_rgb(0.5, *rim_b); g.add_color_stop_rgb(1, *rim_a)
    c.set_source(g); c.fill()
    # plate: dark, lighter at the top
    i = m + 9
    rr(c, i, i, S - 2 * i, S - 2 * i, r - 8)
    g = cairo.LinearGradient(0, i, 0, S - i); g.add_color_stop_rgb(0, 0.17, 0.13, 0.24); g.add_color_stop_rgb(1, 0.07, 0.05, 0.11)
    c.set_source(g); c.fill()
    # inner glow
    if glow:
        rr(c, i, i, S - 2 * i, S - 2 * i, r - 8); c.save(); c.clip()
        rg = cairo.RadialGradient(S / 2, S * 0.62, 10, S / 2, S * 0.62, S * 0.62)
        rg.add_color_stop_rgba(0, *glow, 0.75 if "lit" in path else 0.42); rg.add_color_stop_rgba(1, *glow, 0.0); c.set_source(rg); c.paint(); c.restore()
    # top sheen
    rr(c, i + 6, i + 4, S - 2 * i - 12, (S - 2 * i) * 0.32, r - 12)
    g = cairo.LinearGradient(0, i, 0, i + (S - 2 * i) * 0.32); g.add_color_stop_rgba(0, 1, 1, 1, 0.13); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g); c.fill()
    # inner dark line under the rim
    rr(c, i, i, S - 2 * i, S - 2 * i, r - 8); c.set_line_width(3); c.set_source_rgba(0, 0, 0, 0.55); c.stroke()
    for (x, y) in rivets:
        c.arc(x, y, 6.5, 0, 2 * math.pi); c.set_source_rgb(*[v * 0.55 for v in rim_a]); c.fill()
        c.arc(x - 1.5, y - 1.5, 3.2, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.55); c.fill()
    surf.write_to_png(path)

corners = [(m, n) for m in (30, S - 30) for n in (30, S - 30)]
tile(f'{OUT}/tile-low.png', (0.34, 0.40, 0.44), (0.62, 0.68, 0.72), None, [])
tile(f'{OUT}/tile-high.png', (0.80, 0.33, 0.05), (1.0, 0.80, 0.30), (1.0, 0.45, 0.10), corners)
print('ok')
# the plate a winning symbol lights up on: a white-hot rim and a strong fire glow
tile(f'{OUT}/tile-lit.png', (1.0, 0.55, 0.10), (1.0, 0.96, 0.70), (1.0, 0.55, 0.12), corners)
