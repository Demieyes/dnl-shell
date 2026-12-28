"""The witch surfing her broom (decor/rider.png) for the wave of brew between the game and the bonus, and the menu's frame cut from
the board's own (ui/deck-frame.webp). Free: her filmed win and the broom she already has. Run from the repo root."""
import io, os, subprocess, numpy as np
from PIL import Image, ImageOps
A = 'games/cauldron-queen/assets/'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-ss', '1.2', '-i', A + 'character/win.webm', '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-pix_fmt', 'rgba', '-'], capture_output=True, check=True).stdout
her = ImageOps.mirror(Image.open(io.BytesIO(raw)).convert('RGBA')); a = np.array(her); a[a[..., 3] < 40] = 0; her = Image.fromarray(a); her = her.crop(her.getbbox())
broom = ImageOps.mirror(Image.open(A + 'effects/broom.webp').convert('RGBA')).rotate(5, Image.BICUBIC, expand=True)
W = 860; o = Image.new('RGBA', (W, her.height + 190)); by = her.height - 120
o.alpha_composite(broom, ((W - broom.width) // 2, by)); o.alpha_composite(her, ((W - her.width) // 2 - 40, 0)); o = o.crop(o.getbbox()); o.save(A + 'decor/rider.webp', quality=90, method=6); print('rider', o.size)
f = Image.open(A + 'frame/reels.png').convert('RGBA'); w, h = f.size; c = 128; C, M = 150, 100; n = Image.new('RGBA', (2 * C + M,) * 2)
bl = f.crop((0, h - c, c, h)).resize((C, C), Image.LANCZOS); bar = f.crop((500, h - c, 540, h)).resize((M, C), Image.LANCZOS); side = f.crop((0, 700, c, 740)).resize((C, M), Image.LANCZOS)
tl = ImageOps.flip(bl)
for im, at in ((bl, (0, C + M)), (ImageOps.mirror(bl), (C + M, C + M)), (tl, (0, 0)), (ImageOps.mirror(tl), (C + M, 0)), (bar, (C, C + M)), (ImageOps.flip(bar), (C, 0)), (side, (0, C)), (ImageOps.mirror(side), (C + M, C))): n.paste(im, at)
n.save(A + 'ui/deck-frame.webp', quality=95)
