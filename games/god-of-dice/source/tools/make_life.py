"""The life maps of the two scenes (shell/sceneLife.ts): red = sky (its clouds drift), green = the torn banners (they blow), blue = what glows. Run from the repo root.
Shapes are in the 950x534 (wide) and 300x534 (tall) pictures; look at release/god-of-dice/life.jpg after a change of scene."""
import numpy as np, os
from PIL import Image, ImageDraw
from scipy import ndimage as N
B='games/god-of-dice/assets/backgrounds/'
WIDE=dict(size=(950,534),floor=432,
 still=[[(0,0),(125,0),(118,45),(80,70),(78,290),(135,275),(130,340),(180,340),(240,395),(268,440),(0,440)],[(890,0),(950,0),(950,470),(680,455),(690,435),(735,400),(780,440),(783,360),(762,330),(762,250),(840,240),(868,300),(925,285)]],
 round=[(208,68,98,92),(437,98,122,100),(687,37,46,48),(603,76,26,28),(200,182,28,26)],temple=[(575,125),(640,95),(735,55),(805,0),(890,30),(905,130),(880,180),(875,235),(750,262),(700,225),(590,205)],
 cloth=[((0,0,62,205),0),((78,8,192,285),10),((826,95,952,298),95)])
TALL=dict(size=(300,534),floor=452,
 still=[[(0,90),(45,95),(45,370),(85,425),(85,470),(0,470)],[(262,100),(300,100),(300,470),(215,470),(225,425),(238,345),(262,340)]],
 round=[(50,45,48,48),(137,55,62,58),(235,21,24,24),(208,44,14,14),(52,100,16,15)],temple=[(140,115),(190,85),(215,40),(250,30),(300,45),(300,140),(255,155),(200,140)],
 cloth=[((0,92,60,290),95),((250,140,302,302),140)])
def make(pic,out,g):
    W,H=g['size']; im=Image.open(B+pic).convert('RGB'); w,h=(1280,720) if W>H else (720,1280); a=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(float); k=w/W
    m=Image.new('L',(w,h),255); d=ImageDraw.Draw(m); s=lambda p:[(x*k,y*k) for x,y in p]
    for p in g['still']+[g['temple']]: d.polygon(s(p),fill=0)
    for x,y,rx,ry in g['round']: d.ellipse([(x-rx)*k,(y-ry)*k,(x+rx)*k,(y+ry)*k],fill=0)
    d.rectangle([0,(g['floor']-12)*k,w,h],fill=0); r,gr,b=a[...,0],a[...,1],a[...,2]
    cloth=np.zeros((h,w))
    for (x0,y0,x1,y1),top in g['cloth']:
        box=np.zeros((h,w)); box[int(max(0,y0)*k):int(y1*k),int(max(0,x0)*k):int(x1*k)]=1
        red=(r>gr*1.9)&(r>b*1.15)&(r<(215 if 'bonus' in pic else 178))&(gr<(80 if 'bonus' in pic else 58)); red=N.binary_closing(N.binary_opening(red&(box>0),iterations=1),iterations=7); lab,n=N.label(red)
        if n: size=N.sum(red,lab,range(1,n+1)); red=np.isin(lab,1+np.where(size>1200*k*k/2)[0])
        drop=np.clip((np.arange(h)/k-top)/max(1,y1-top),0,1)[:,None]**.8; cloth=np.maximum(cloth,N.binary_dilation(red,iterations=4)*(.12+.88*drop))
    sky=np.asarray(m)/255.; sky*=1-(N.binary_dilation(cloth>0,iterations=14)); sky=N.gaussian_filter(sky,7)
    if 'bonus' in pic: # the bolts stand still and only flicker
        bolt=(a.max(2)>225)&(np.asarray(m)>0); bolt[int(.72*h):]=0; sky*=1-N.gaussian_filter(N.binary_dilation(bolt,iterations=16).astype(float),5); sky=np.clip(sky,0,1)
    lum=a.max(2); sat=(a.max(2)-a.min(2)); glow=np.clip((lum-215)/35,0,1)*np.clip((sat-95)/60,0,1)
    if 'bonus' not in pic: glow[:int(g['floor']*k)][:, :]*=0; halo=np.zeros((h,w)); hx=(g['temple'][3][0]-20)*k; glow[int(20*k):int(120*k),int((575 if W>H else 180)*k):int((900 if W>H else 300)*k)]=(np.clip((lum-225)/25,0,1)*np.clip((sat-120)/50,0,1))[int(20*k):int(120*k),int((575 if W>H else 180)*k):int((900 if W>H else 300)*k)]
    glow=N.gaussian_filter(glow,2.2)*(1 if 'bonus' in pic else .6)
    o=(np.stack([sky,N.gaussian_filter(cloth,3),glow],2).clip(0,1)*255).astype('u1'); Image.fromarray(o).save(B+out,optimize=True); return Image.fromarray(np.hstack([o,(a*.5+o*.5).astype('u1')])).resize((w,h//2) if W>H else (w*2//2,h//2))
ims=[make('base.jpg','life.png',WIDE),make('bonus.jpg','life-bonus.png',WIDE),make('base.portrait.jpg','life.portrait.png',TALL),make('bonus.portrait.jpg','life-bonus.portrait.png',TALL)]
os.makedirs('release/god-of-dice',exist_ok=True); sh=Image.new('RGB',(2000,1360)); sh.paste(ims[0],(0,0)); sh.paste(ims[1],(0,365)); sh.paste(ims[2],(1280,0)); sh.paste(ims[3],(1280,650)); sh.save('release/god-of-dice/life.jpg',quality=88)
