"""Bronze, silver and gold dice coins in one strip (DiceDad, 29 Dec 2026), recoloured from the painted gold one: same light and ink, new metal."""
import numpy as np, cv2
from PIL import Image
Y='games/dice-yard/assets/yard/'; g=Image.open(Y+'coin.webp').convert('RGBA'); c=Image.new('RGBA',(300,300)); c.alpha_composite(g.resize((round(g.width*300/g.height),300)),((300-round(g.width*300/g.height))//2,0))
a=np.array(c).astype(np.float32); hsv=cv2.cvtColor(a[...,:3].astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32); lum=a[...,:3]@np.array([.3,.59,.11])
metal=np.clip((lum-70)/40,0,1)[...,None]                      # the ink and the pips stay as they are
def tone(stops):
    xs=[60,120,165,200,235]; return np.stack([np.interp(lum,xs,[s[k] for s in stops]) for k in range(3)],-1)
BRONZE=[(70,28,14),(142,66,30),(186,94,46),(214,122,66),(246,184,130)]; SILVER=[(52,58,72),(112,122,142),(164,176,196),(204,214,230),(250,252,255)]
strip=Image.new('RGBA',(900,300))
for i,s in enumerate((BRONZE,SILVER,None)):
    b=a.copy()
    if s: b[...,:3]=a[...,:3]*(1-metal)+tone(s)*metal
    strip.paste(Image.fromarray(b.clip(0,255).astype(np.uint8)),(i*300,0))
strip.save(Y+'coins.webp',quality=93); o=Image.new('RGB',(900,300),(74,38,34)); o.paste(strip,(0,0),strip); o.save('/tmp/look2/coins.png')
