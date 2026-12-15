import numpy as np, json
from PIL import Image
A='/home/claude/dnl-shell/games/snowball-brawl/assets/'
def keyM(im):
    a=np.asarray(im.convert('RGB')).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]
    d=np.sqrt((255-r)**2+g**2+(255-b)**2); m=np.clip(1-(d-45)/70,0,1)
    spill=np.clip(np.minimum(r,b)-g,0,None)*(m>0.02); out=a.copy(); out[...,0]-=spill*0.5*m; out[...,2]-=spill*0.5*m
    al=(1-m)*255; al[al<20]=0
    return Image.fromarray(np.dstack([np.clip(out,0,255),al]).astype(np.uint8),'RGBA')
def keyG(im):
    a=np.asarray(im.convert('RGB')).astype(np.int16); r,g,b=a[...,0],a[...,1],a[...,2]
    spill=g-np.maximum(r,b); al=np.clip(255-(spill-40)*4,0,255); al[al<20]=0
    g2=np.minimum(g,np.maximum(r,b)+8)
    return Image.fromarray(np.dstack([r,g2,b,al]).astype(np.uint8),'RGBA')
def fit(im,W,H,pad=0.94):
    im=im.crop(im.getbbox()); s=min(W*pad/im.width,H*pad/im.height)
    im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',(W,H),(0,0,0,0)); c.paste(im,((W-im.width)//2,(H-im.height)//2),im); return c
def cover(im,W,H):
    im=im.convert('RGB'); s=max(W/im.width,H/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    x=(im.width-W)//2; y=(im.height-H)//2; return im.crop((x,y,x+W,y+H))
# logo
fit(keyM(Image.open('logo.png')),1200,600).save(A+'titles/logo.png')
# backgrounds
cover(Image.open('bonus.png'),2560,1440).save(A+'backgrounds/bonus.jpg',quality=90)
cover(Image.open('base_up.png'),1440,2560).save(A+'backgrounds/base.portrait.jpg',quality=90)
cover(Image.open('bonus_up.png'),1440,2560).save(A+'backgrounds/bonus.portrait.jpg',quality=90)
# banners 2 cols x 3 rows
k=keyM(Image.open('banners.png'))
for i,n in enumerate(['nice','amazing','epic','mega','insane','max']):
    cell=k.crop(((i%2)*768,(i//2)*341,(i%2)*768+768,(i//2)*341+341))
    fit(cell,1400,500).save(A+f'banners/{n}.png')
# cards 3x3
c=Image.open('cards.png').convert('RGB'); a=np.asarray(c).astype(int)
white=(a.min(axis=2)>235)
cols=np.where(white.mean(axis=0)>0.9)[0]; rows=np.where(white.mean(axis=1)>0.9)[0]
def spans(idx,n):
    cuts=[0]; prev=None
    groups=[]
    for v in idx:
        if prev is None or v!=prev+1: groups.append([v,v])
        else: groups[-1][1]=v
        prev=v
    edges=[g for g in groups if 50<g[0]<n-50]
    bounds=[0]+[x for g in edges for x in (g[0],g[1]+1)]+[n]
    return [(bounds[i],bounds[i+1]) for i in range(0,len(bounds),2)]
cx=spans(cols,c.width); cy=spans(rows,c.height)
print('card cols',cx,'rows',cy)
k=1
for (y0,y1) in cy:
    for (x0,x1) in cx:
        cover(c.crop((x0+4,y0+4,x1-4,y1-4)),640,400).save(A+f'cards/feature-{k}.jpg',quality=90); k+=1
# lettering: split rows by transparent gaps
names=[['feature-1','feature-2','feature-3','feature-4','feature-5'],['feature-6','feature-7','feature-8','feature-9','total-win']]
for sheet,ns in zip(['letters1.png','letters2.png'],names):
    k2=keyG(Image.open(sheet)); al=np.asarray(k2)[...,3]
    rowfill=(al>40).sum(axis=1)>3
    bands=[];start=None
    for y,v in enumerate(rowfill):
        if v and start is None: start=y
        if not v and start is not None:
            if y-start>30: bands.append((start,y))
            start=None
    if start is not None: bands.append((start,len(rowfill)))
    print(sheet,len(bands),bands)
    for (y0,y1),n in zip(bands,ns):
        fit(k2.crop((0,max(0,y0-6),k2.width,min(k2.height,y1+6))),1000,300,0.96).save(A+f'titles/{n}.png')
# frame: key, trim, find window
f=keyM(Image.open('frame.png')); f=f.crop(f.getbbox()); al=np.asarray(f)[...,3]
h,w=al.shape; cyy=h//2; cxx=w//2
row=al[cyy]>128; col=al[:,cxx]>128
left=np.argmax(~row[:cxx][::-1]==False) if False else None
# window: from centre walk outwards until opaque
x0=cxx
while x0>0 and al[cyy,x0]<128: x0-=1
x1=cxx
while x1<w-1 and al[cyy,x1]<128: x1+=1
y0=cyy
while y0>0 and al[y0,cxx]<128: y0-=1
y1=cyy
while y1<h-1 and al[y1,cxx]<128: y1+=1
f.save(A+'frame/reels.png')
print('frame size',f.size,'window',[x0+1,y0+1,x1-x0-1,y1-y0-1], 'ratio', (x1-x0-1)/(y1-y0-1))
