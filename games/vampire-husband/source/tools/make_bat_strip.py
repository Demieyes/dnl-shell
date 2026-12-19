"""A flapping cartoon bat for the entrance (decor/bat-strip.png): 4 frames of 160 x 120 in one row (wings up, level,
down, level), thick dark outline, purple body, red wing skin, red eyes and two white fangs, in the game's style."""
import math, sys, cairocffi as cairo
out = sys.argv[1]
FW, FH, N = 160, 120, 4
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, FW * N, FH); c = cairo.Context(surf)
OUT = (0.10, 0.04, 0.10); BODY = (0.24, 0.13, 0.30); SKIN = (0.70, 0.08, 0.16); SKIN2 = (0.86, 0.16, 0.22)
def wing(cx, cy, side, ang):
    # a bat wing: shoulder at (cx, cy); tips spread on an arc, scalloped trailing edge
    c.save(); c.translate(cx, cy); c.scale(side, 1); c.rotate(-ang)
    pts = [(0, 0), (18, -16), (44, -22), (66, -14), (70, 2)]
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    # scallops back toward the body
    c.curve_to(60, -2, 56, 6, 50, 8); c.curve_to(44, 0, 36, 2, 32, 10); c.curve_to(26, 2, 18, 4, 12, 12); c.close_path()
    c.set_source_rgb(*SKIN); c.fill_preserve(); c.set_line_width(4.5); c.set_source_rgb(*OUT); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    c.set_line_width(2.2)
    for (x, y) in [(44, -22), (66, -14)]:
        c.move_to(4, -2); c.line_to(x * 0.86, y * 0.86); c.stroke()
    c.restore()
for f in range(N):
    ang = [0.55, 0.05, -0.45, 0.05][f]
    ox = f * FW; cx, cy = ox + FW / 2, FH / 2 + 6
    wing(cx - 8, cy - 4, -1, ang); wing(cx + 8, cy - 4, 1, ang)
    # body
    c.save(); c.translate(cx, cy + 6); c.scale(1, 1.25); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*BODY); c.fill_preserve(); c.set_line_width(4.5); c.set_source_rgb(*OUT); c.stroke()
    # head and ears
    for s in (-1, 1):
        c.move_to(cx + s * 5, cy - 18); c.line_to(cx + s * 14, cy - 34); c.line_to(cx + s * 15, cy - 14); c.close_path()
        c.set_source_rgb(*BODY); c.fill_preserve(); c.set_line_width(4); c.set_source_rgb(*OUT); c.stroke()
    c.arc(cx, cy - 12, 14, 0, 2 * math.pi); c.set_source_rgb(*BODY); c.fill_preserve(); c.set_line_width(4.5); c.set_source_rgb(*OUT); c.stroke()
    for s in (-1, 1):
        c.arc(cx + s * 5.5, cy - 14, 3.6, 0, 2 * math.pi); c.set_source_rgb(1, 0.2, 0.2); c.fill()
        c.arc(cx + s * 6.5, cy - 15, 1.2, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
        c.move_to(cx + s * 2.5, cy - 6); c.line_to(cx + s * 4.5, cy - 1); c.line_to(cx + s * 6, cy - 6); c.close_path(); c.set_source_rgb(1, 1, 1); c.fill()
surf.write_to_png(out); print('ok')
