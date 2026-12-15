import numpy as np
from PIL import Image
A='/home/claude/dnl-shell/games/snowball-brawl/assets/'
def key(im):
    a=np.asarray(im.convert('RGB')).astype(np.float32)
    r,g,b=a[...,0],a[...,1],a[...,2]
    # magenta-ness: high r and b, low g
    d=np.sqrt((255-r)**2+g**2+(255-b)**2)
    m=np.clip(1-(d-45)/70,0,1)
    alpha=(1-m)
    # despill: pull magenta fringe toward neutral
    spill=np.clip(np.minimum(r,b)-g,0,None)*(m>0.02)
    out=a.copy()
    out[...,0]-=spill*0.5*m; out[...,2]-=spill*0.5*m
    rgba=np.dstack([np.clip(out,0,255),alpha*255]).astype(np.uint8)
    return Image.fromarray(rgba,'RGBA')
def fit(im,W,H,box,anchor='center'):
    bb=im.getbbox(); im=im.crop(bb)
    s=min(box[0]/im.width,box[1]/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',(W,H),(0,0,0,0))
    x=(W-im.width)//2; y=(H-im.height)//2 if anchor=='center' else H-im.height-117
    c.paste(im,(x,y),im); return c
for sheet,names in (('sheet1.png',['H1','H2','H3','H4','S','Z']),('sheet2.png',['M','L1','L2','L3','L4','L5'])):
    k=key(Image.open(sheet))
    for i,n in enumerate(names):
        cell=k.crop(((i%3)*512,(i//3)*512,(i%3)*512+512,(i//3)*512+512))
        a=np.asarray(cell)[...,3]; a2=np.where(a<20,0,a).astype(np.uint8); cell.putalpha(Image.fromarray(a2))
        fit(cell,512,512,(470,470)).save(A+f'symbols/{n}.png')
fit(key(Image.open('pete.png')),900,1600,(785,1053),'bottom').save(A+'character/poster.png')
bg=Image.open('bg.png').convert('RGB')
bg.crop((0,70,1536,934)).resize((2560,1440),Image.LANCZOS).save(A+'backgrounds/base.jpg',quality=90)
bg.crop((768-288,0,768+288,1024)).resize((1440,2560),Image.LANCZOS).save(A+'backgrounds/base.portrait.jpg',quality=90)
print('ok')
