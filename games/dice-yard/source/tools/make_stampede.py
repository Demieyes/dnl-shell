"""The Hen Stampede's art (29 Dec 2026), free: the golden hen from the painted brown ones, the menu card and the lettering.
Run from the repo root after make_art.py, then python3 tools/make-deck.py dice-yard 4 and this once more for the small card."""
import os
src=open('games/dice-yard/source/tools/make_art.py').read()
exec(src[:src.index('# ---- scenes')]); exec(src[src.index('# ---- lettering'):src.index('def banner(')])
import colorsys
def golden(im):
    a=np.array(im).astype(np.float32); hsv=cv2.cvtColor(a[...,:3].astype(np.uint8),cv2.COLOR_RGB2HSV); h,s,v=[hsv[...,k].astype(np.float32) for k in range(3)]
    brown=(h>=4)&(h<=16)&(s>90)&(v>45)&(v<200)   # her feathers; not the comb, beak, feet, eyes or ink
    k=np.clip((v-60)/90,0,1)[...,None]; gold=np.array([214,132,8])*(1-k)+np.array([255,214,40])*k
    m=cv2.GaussianBlur(brown.astype(np.float32),(0,0),.8)[...,None]; a[...,:3]=a[...,:3]*(1-m)+gold*m
    return Image.fromarray(a.clip(0,255).astype(np.uint8))
sheet=golden(op(A+'yard/hens.webp')); sheet.save(A+'yard/goldhen.webp',quality=92)
golden(op(R+'prop/hen1.png')).save(R+'prop/goldhen.png')
lettering(['HEN STAMPEDE'],1000,300,[GOLD]).save(A+'titles/feature-4.png')
if os.path.exists(A+'cards/deck-4.jpg'):
    im=Image.open(A+'cards/deck-4.jpg'); q=im.resize((640,round(im.height*640/im.width)),Image.LANCZOS); q.crop((0,60,640,460)).save(A+'cards/feature-4.jpg',quality=90)
