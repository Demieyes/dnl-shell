"""Bumper Crop's art (29 Dec 2026), free: the wheelbarrow heaped with dice coins from the painted barrow and coin, the menu card and the lettering.
Run from the repo root after make_art.py, then python3 tools/make-deck.py dice-yard 5 and this once more for the small card."""
import os
src=open('games/dice-yard/source/tools/make_art.py').read()
exec(src[:src.index('# ---- scenes')]); exec(src[src.index('# ---- lettering'):src.index('def banner(')])
from PIL import ImageEnhance
b=op(A+'decor/barrow.webp'); w,h=b.size; coin=op(A+'yard/coin.webp')
# the barrow without its eggs: all above the rim goes, the handle stays
rim=Image.new('L',b.size,255); ImageDraw.Draw(rim).polygon([(178,0),(w,0),(w,240),(684,247),(200,208),(178,150)],fill=0)
tray=b.copy(); tray.putalpha(Image.fromarray(np.minimum(np.array(b.getchannel('A')),np.array(rim))))
k=np.array(tray); y=np.arange(h)[:,None]*np.ones((1,w)); k[(k[...,0]>185)&(k[...,1]>150)&(k[...,2]>110)&(y<310),3]=0; tray=Image.fromarray(k)  # what is left of the eggs
c=Image.new('RGBA',(w+40,h+110)); up=100
for x,y,s,t in ((330,150,190,-12),(560,170,185,14),(445,95,200,6),(250,215,180,20),(640,235,170,-16),(380,215,195,-6),(520,232,195,10)): put(c,fit(coin,h=s),x,y+up-20,t)
c.alpha_composite(tray,(0,up)); c=tight(c); c.save(A+'yard/cart.webp',quality=92); c.save(R+'prop/cart.png')
t=op(A+'yard/tiles.webp'); u=t.width//8; t.crop((6*u,0,7*u,u)).save(R+'prop/x64.png'); coin.save(R+'prop/coin.png')
lettering(['BUMPER CROP'],1000,300,[GOLD]).save(A+'titles/feature-5.png')
if os.path.exists(A+'cards/deck-5.jpg'):
    im=Image.open(A+'cards/deck-5.jpg'); q=im.resize((640,round(im.height*640/im.width)),Image.LANCZOS); q.crop((0,60,640,460)).save(A+'cards/feature-5.jpg',quality=90)
