import numpy as np, cv2
from PIL import Image
from collections import deque
OUT='/home/claude/vh/out'
def load(f): return np.array(Image.open(f).convert('RGBA'))
def unwhite(a, thr=232):
    """make the white backdrop transparent: flood from the border through near-white pixels"""
    h,w=a.shape[:2]; rgb=a[...,:3].astype(int)
    white=(rgb.min(2)>thr)
    mask=np.zeros((h+2,w+2),np.uint8)
    flood=np.zeros((h,w),bool)
    img=(white*255).astype(np.uint8)
    for (x,y) in [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]:
        if img[y,x]==255:
            m=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(img.copy(),m,(x,y),128,flags=4|(255<<8)); flood|=m[1:-1,1:-1]>0
    a=a.copy(); al=np.where(flood,0,255).astype(np.uint8)
    al=cv2.GaussianBlur(cv2.erode(al,np.ones((2,2),np.uint8)),(3,3),0)
    a[...,3]=np.minimum(a[...,3],al); return a
def comps(a, min_area=3000):
    al=(a[...,3]>40).astype(np.uint8)
    al=cv2.dilate(al,np.ones((9,9),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(al)
    out=[(st[i],cen[i]) for i in range(1,n) if st[i][4]>=min_area]
    return out
def square(a, box, size=512, margin=0.05):
    x,y,w,h=box[:4]; crop=a[y:y+h,x:x+w]
    s=max(w,h); pad=int(s*margin); S=s+2*pad
    c=np.zeros((S,S,4),np.uint8); ox=(S-w)//2; oy=(S-h)//2; c[oy:oy+h,ox:ox+w]=crop
    return Image.fromarray(c).resize((size,size),Image.LANCZOS)
# highs: four components, sorted by row then column -> watch, hat, goblet, ring
a=load('high_2.png'); cs=sorted(comps(a),key=lambda c:(round(c[1][1]/300),c[1][0]))
assert len(cs)==4,len(cs)
for name,(st,_) in zip(['H1','H2','H3','H4'],cs): square(a,st).save(f'{OUT}/{name}.png')
# gems: red, blue, green (top row) purple, orange (bottom)
a=load('gems_3.png'); cs=sorted(comps(a),key=lambda c:(round(c[1][1]/300),c[1][0]))
assert len(cs)==5,len(cs)
for name,(st,_) in zip(['L1','L2','L3','L4','L5'],cs): square(a,st,margin=0.1).save(f'{OUT}/{name}.png')
for f,name in [('wild_3.png','W'),('bonus_3.png','S')]:
    a=unwhite(load(f)); st=max(comps(a),key=lambda c:c[0][4])[0]; square(a,st,margin=0.03).save(f'{OUT}/{name}.png')
# logo
a=unwhite(load('logo_4.png')); ys,xs=np.where(a[...,3]>20); crop=a[ys.min():ys.max()+1,xs.min():xs.max()+1]
im=Image.fromarray(crop); im.thumbnail((1200,600),Image.LANCZOS); c=Image.new('RGBA',(1200,600)); c.alpha_composite(im,((1200-im.width)//2,(600-im.height)//2)); c.save(f'{OUT}/logo.png')
# character poster
a=load('char_3.png'); ys,xs=np.where(a[...,3]>20); Image.fromarray(a[ys.min():ys.max()+1,xs.min():xs.max()+1]).save(f'{OUT}/poster.png')
# frame: window = transparent region enclosed by the frame
a=load('frame_3.png'); ys,xs=np.where(a[...,3]>20); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]
h,w=a.shape[:2]; tr=(a[...,3]<20).astype(np.uint8)
n,lab,st,cen=cv2.connectedComponentsWithStats(tr,connectivity=4)
best=None
for i in range(1,n):
    x,y,ww,hh,ar=st[i]
    if x>0 and y>0 and x+ww<w and y+hh<h and (best is None or ar>best[4]): best=st[i]
x,y,ww,hh,_=best
scale=1400/w; im=Image.fromarray(a).resize((1400,round(h*scale)),Image.LANCZOS); im.save(f'{OUT}/reels.png')
print('frame size',im.size,'window',[round(x*scale),round(y*scale),round(ww*scale),round(hh*scale)])
# backgrounds
def cover(f, W, H, yfrac=0.5):
    im=Image.open(f).convert('RGB'); s=max(W/im.width,H/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    x=(im.width-W)//2; y=int((im.height-H)*yfrac); return im.crop((x,y,x+W,y+H))
base=cover('bgwide_1.png',2560,1440,0.45); base.save(f'{OUT}/base.jpg',quality=90)
tall=cover('bgtall_3.png',1440,2560,0.5); tall.save(f'{OUT}/base.portrait.jpg',quality=90)
def bonusify(im):
    a=np.array(im).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]
    a=a*np.array([1.08,0.82,0.86]); a=np.clip(a*0.92+np.array([18,0,4]),0,255)
    return Image.fromarray(a.astype(np.uint8))
bonusify(base).save(f'{OUT}/bonus.jpg',quality=90); bonusify(tall).save(f'{OUT}/bonus.portrait.jpg',quality=90)
print('ok')
