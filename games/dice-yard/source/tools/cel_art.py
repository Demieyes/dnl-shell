"""The scenery and the props in the dice's crisp tones: python3 cel_art.py <folder with assets/ as they were>. Never run on its own output."""
import sys, os, cv2, numpy as np
from PIL import Image
from cel import light, scene
O=sys.argv[1]+'/'; A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/')
rd=lambda f: cv2.cvtColor(np.array(Image.open(O+f).convert('RGBA' if not f.endswith('jpg') else 'RGB')),cv2.COLOR_RGBA2BGRA if not f.endswith('jpg') else cv2.COLOR_RGB2BGR)
def wr(f,im):
    p=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA if im.shape[2]==4 else cv2.COLOR_BGR2RGB)); p.save(A+f,**({'quality':93} if f.endswith('jpg') else {'quality':93} if f.endswith('webp') else {'optimize':True}))
for f,sun in (('base.jpg',(.53,.2)),('bonus.jpg',None),('base.portrait.jpg',(.49,.225)),('bonus.portrait.jpg',None)): wr('backgrounds/'+f,scene(rd('backgrounds/'+f),sun))
# whole pictures of one thing: how far the rounding reaches in, as a part of its size
for f,k in {'farm/chick.webp':16,'farm/cloud-1.webp':9,'farm/cloud-2.webp':8,'farm/lantern.webp':14,'farm/scarecrow.webp':12,'farm/spokes.webp':26,'farm/straw-hole.webp':14,'farm/straw-loft.webp':16,'decor/barrow.webp':18,'decor/card-end.webp':26,'decor/card-start.webp':26,'yard/broken.webp':10,'yard/cart.webp':20,'yard/chick.webp':12,'yard/egg.webp':7,'yard/golden.webp':7,'yard/nest.webp':14,'yard/shells.webp':26,'frame/reels.png':42}.items():
    im=rd(f); wr(f,light(im,r=max(im.shape[:2])/k,dot=.02))
im=rd('decor/win-sign.webp'); wr('decor/win-sign.webp',light(im,r=34)); im=rd('yard/sign.webp'); wr('yard/sign.webp',light(im,r=20))
# sheets: cell by cell
for f,c,r,k in (('farm/head.webp',6,6,7),('yard/hens.webp',4,1,13),('yard/goldhen.webp',4,1,13),('yard/coins.webp',3,1,12)):
    im=rd(f); o=im.copy(); h,w=im.shape[0]//r,im.shape[1]//c
    for y in range(r):
        for x in range(c): q=im[y*h:(y+1)*h,x*w:(x+1)*w]; o[y*h:(y+1)*h,x*w:(x+1)*w]=light(q.copy(),r=w/k,dot=.03)
    wr(f,o)
im=rd('yard/strip.webp'); wr('yard/strip.webp',light(im,r=11)); im=rd('yard/coin.webp'); wr('yard/coin.webp',light(im,r=20))
# the wheel: only its wood
im=rd('yard/wheel.webp'); o=light(im,r=24); hsv=cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2HSV); m=((hsv[...,0]<14)&(hsv[...,2]<185)&(hsv[...,1]>120)).astype(np.uint8); m=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)))*1.0,(0,0),.8)[...,None]; im[...,:3]=im[...,:3]*(1-m)+o[...,:3]*m; wr('yard/wheel.webp',im)
f='ui/deck-frame.webp'; im=rd(f); Image.fromarray(cv2.cvtColor(light(im,r=24),cv2.COLOR_BGRA2RGBA)).save(A+f,lossless=True)
