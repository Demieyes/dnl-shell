"""Captain Squawk: the seagull that crosses the sky now and then (game.ambient.flocks), drawn here as a 2 x 2 sheet of
wing positions (decor/flyer.png, 512 x 512; the shell flaps through the four cells). A plain cartoon gull: white body,
grey wings with dark tips, a yellow beak, a thick dark outline to match the game's art."""
import math, cairocffi as cairo
S = 256
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2 * S, 2 * S)
ctx = cairo.Context(surf)
OUT = (0.16, 0.11, 0.08)

def wing(cx, cy, side, lift):
    # a wing from the shoulder out to the tip; lift: -1 (down) .. 1 (up)
    tipx, tipy = cx + side * 104, cy - 52 * lift
    midx, midy = cx + side * 56, cy - 34 * lift - 14
    ctx.move_to(cx + side * 6, cy - 4)
    ctx.curve_to(cx + side * 30, cy - 28 * lift - 18, midx, midy, tipx, tipy)
    ctx.curve_to(midx + side * 8, midy + 26, cx + side * 30, cy + 10, cx + side * 6, cy + 8)
    ctx.close_path()
    ctx.set_source_rgb(0.62, 0.66, 0.72); ctx.fill_preserve()
    ctx.set_source_rgb(*OUT); ctx.set_line_width(6); ctx.stroke()
    # dark tip
    ctx.move_to(tipx, tipy)
    ctx.line_to(tipx - side * 26, tipy + 4 + 10 * lift)
    ctx.line_to(tipx - side * 18, tipy + 16)
    ctx.close_path()
    ctx.set_source_rgb(0.18, 0.18, 0.2); ctx.fill_preserve()
    ctx.set_source_rgb(*OUT); ctx.set_line_width(4); ctx.stroke()

def gull(ox, oy, lift):
    cx, cy = ox + S / 2, oy + S / 2 + 18
    wing(cx, cy, -1, lift)
    wing(cx, cy, 1, lift)
    # body: a plump oval, head to the right (it flies left to right)
    ctx.save(); ctx.translate(cx + 6, cy + 4); ctx.scale(44, 20)
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgb(0.98, 0.98, 0.97); ctx.fill_preserve()
    ctx.set_source_rgb(*OUT); ctx.set_line_width(6); ctx.stroke()
    # head
    ctx.arc(cx + 50, cy - 6, 16, 0, 2 * math.pi)
    ctx.set_source_rgb(0.98, 0.98, 0.97); ctx.fill_preserve()
    ctx.set_source_rgb(*OUT); ctx.set_line_width(6); ctx.stroke()
    # beak
    ctx.move_to(cx + 62, cy - 8); ctx.line_to(cx + 84, cy - 3); ctx.line_to(cx + 62, cy + 2); ctx.close_path()
    ctx.set_source_rgb(0.98, 0.76, 0.18); ctx.fill_preserve()
    ctx.set_source_rgb(*OUT); ctx.set_line_width(4); ctx.stroke()
    # eye
    ctx.arc(cx + 54, cy - 10, 3.2, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.fill()

for k, lift in enumerate([1.0, 0.35, -0.6, 0.35]):
    gull((k % 2) * S, (k // 2) * S, lift)
surf.write_to_png('../assets/decor/flyer.png')
print('decor/flyer.png')
