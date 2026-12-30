"""The bottom bar as a board from the farm: planks round a dark trough. Run from the repo root."""
import sys, random, numpy as np, cv2; sys.path.insert(0,'games/dice-yard/source/tools')
from PIL import Image, ImageDraw
from cel import light
INK=(18,10,8,255)
def bar(W,H,e,name,Q=2,nails=True):
    r=random.Random(3); im=Image.new('RGBA',(W*Q,H*Q)); d=ImageDraw.Draw(im); j=lambda a: r.uniform(-a,a)
    def poly(x,y,X,Y,face,horiz):
        n=16; P=[(x+(X-x)*i/n,y+j(1.6 if horiz else .6)) for i in range(n+1)]+[(X-(X-x)*i/n,Y+j(1.6 if horiz else .6)) for i in range(n+1)]; P=[(max(3,min(W-3,a))*Q,max(3,min(H-3,b))*Q) for a,b in P]; d.polygon(P,fill=face); d.line(P+P[:2],fill=INK,width=round(5.2*Q),joint='curve')
        for _ in range(9 if horiz else 1):
            a,b,l=r.uniform(x+30,X-90) if horiz else (x+X)/2,r.uniform(y+e*.35,Y-e*.35),r.uniform(24,70)
            if horiz: d.polygon([(a*Q,b*Q),((a+l)*Q,(b-1.6)*Q),((a+l)*Q,(b+1.6)*Q)],fill=(110,54,20,255))
    d.rounded_rectangle((8*Q,8*Q,(W-8)*Q,(H-8)*Q),10*Q,fill=(42,18,14,255)); 
    for k in (1,2): y=e+(H-2*e)*k/3; d.line((e*Q,y*Q,(W-e)*Q,y*Q),fill=(30,12,10,255),width=round(3*Q))
    WOOD=(208,120,48,255); poly(4,4,W-4,e+3,WOOD,True); poly(4,H-e-3,W-4,H-4,WOOD,True); poly(3,3,e*1.25,H-3,(222,136,60,255),False); poly(W-e*1.25,3,W-3,H-3,(222,136,60,255),False)
    if nails:
        for x in (e*.64,W-e*.64):
            for y in (e*.75,H-e*.75): s=e*.21; d.ellipse(((x-s-2)*Q,(y-s-2)*Q,(x+s+2)*Q,(y+s+2)*Q),fill=INK); d.ellipse(((x-s)*Q,(y-s)*Q,(x+s)*Q,(y+s)*Q),fill=(196,198,206,255))
    im=im.resize((W,H),Image.LANCZOS); a=light(cv2.cvtColor(np.array(im),cv2.COLOR_RGBA2BGRA),r=e*.8,dot=.02,ink=38); Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA)).save(f'games/dice-yard/assets/ui/{name}.webp',quality=93)
bar(1521,147,20,'bar'); bar(676,168,22,'bar-up')
