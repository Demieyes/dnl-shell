"""The yard's own movement (Dylan, 29 Dec 2026: "Have some background movement too, move the dice scarecrow over so it's fully visible and have its
head spin around"): the scarecrow, clouds and sun rays leave the painting and become pieces shell/FarmLife.svelte moves. Free, from the game's own art.
Run from the repo root:  python3 games/dice-yard/source/tools/make_farm.py   (reads source/art/scene.png and night.png; writes backgrounds/ and farm/)"""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
G='games/dice-yard/'; A=G+'assets/'; O=A+'farm/'; os.makedirs(O,exist_ok=True)
INK=(16,9,7)
day=Image.open(G+'source/art/scene.png').convert('RGB'); a=np.array(day).astype(int)
r,g,b=a[...,0],a[...,1],a[...,2]
H,W=r.shape
def box(x0,y0,x1,y1):
    m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=True; return m
def poly(pts):
    m=Image.new('L',(W,H)); ImageDraw.Draw(m).polygon(pts,fill=255); return np.array(m)>0
def grow(m,k): return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,2*k+1)))>0
def cut(mask,where,name,q=92):
    """the piece alone; where it is not a colour of its own it is ink, so no sky is left on its edge"""
    x0,y0,x1,y1=where; al=Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)); im=day.convert('RGBA'); im.putalpha(al); im=im.crop(where); im.save(O+name+'.webp',quality=q,method=6); return im
sky=(r>225)&(g>130)&(g<185)&(b>95)&(b<150)
ink=(r+g+b)<190
# ---- the scarecrow without his head
c15=lambda x,y:(1560+x/1.5,120+y/1.5)                                   # points read off a crop of the painting at 1.5x
body=poly([c15(*p) for p in [(262,195),(345,190),(355,218),(430,226),(450,238),(545,238),(560,222),(655,222),(735,205),(735,330),(640,345),(600,330),(578,440),(545,452),(525,440),(520,490),(481,492),(468,612),(412,606),(432,492),(392,482),(400,425),(368,412),(395,330),(335,318),(262,300)]])
yellow=(r>225)&(g>175)&(b<90); brown=(r>120)&(r<225)&(g>55)&(g<140)&(b<85); cream=(r>225)&(g>190)&(b>110)&(b<235)
col=body&(yellow|brown|cream)&~sky
n,lab,st,_=cv2.connectedComponentsWithStats(col.astype(np.uint8)); col=np.isin(lab,[i for i in range(1,n) if st[i,4]>60])
m=body&grow(col,8)&(col|ink|((r+g+b)<330))
m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))>0; m|=poly([c15(*v) for v in [(535,325),(564,325),(562,392),(535,392)]]); fill=grow(~m,1); n,lab,st,_=cv2.connectedComponentsWithStats((~m).astype(np.uint8),connectivity=4); m|=np.isin(lab,[i for i in range(1,n) if st[i,4]<900])
B=(1725,150,2060,540); im=np.array(day.convert('RGBA')); edge=m&~grow(~m,3)==False; rim=m&grow(~m,3); im[rim,:3]=INK
al=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)); sc=Image.fromarray(im); sc.putalpha(al); sc.crop(B).save(O+'scarecrow.webp',quality=93,method=6)
# ---- his head: a dice drawn all the way round, 36 pictures
N,F,SS=36,176,4
def head(yaw,pitch=math.radians(27),size=0.335):
    c=Image.new('RGBA',(F*SS,F*SS)); d=ImageDraw.Draw(c); R=F*SS*size
    def pr(x,y,z):
        x,z=x*math.cos(yaw)+z*math.sin(yaw),-x*math.sin(yaw)+z*math.cos(yaw); y2=y*math.cos(pitch)+z*math.sin(pitch); z2=z*math.cos(pitch)-y*math.sin(pitch)
        k=1/(1-z2*0.07); X,Y=x*k*R,y2*k*R; t=math.radians(-5); return (F*SS/2+X*math.cos(t)-Y*math.sin(t),F*SS/2+X*math.sin(t)+Y*math.cos(t))
    P={1:[(0,0)],2:[(-.45,-.45),(.45,.45)],3:[(-.5,-.5),(0,0),(.5,.5)],5:[(-.5,-.5),(.5,-.5),(0,0),(-.5,.5),(.5,.5)],6:[(-.45,-.55),(.45,-.55),(-.45,0),(.45,0),(-.45,.55),(.45,.55)]}
    faces=[(5,lambda u,v:(u,v,1),0),(1,lambda u,v:(1,v,-u),math.pi/2),(2,lambda u,v:(-u,v,-1),math.pi),(6,lambda u,v:(-1,v,u),-math.pi/2)]
    s=0.86; quads=[]
    for num,at,turn in faces:
        f=math.cos(yaw+turn)
        if f>0.02: quads.append((f,num,at,math.sin(yaw+turn)))
    quads=[(1,3,lambda u,v:(u,-1,v),None)]+sorted(quads,key=lambda q:q[0])
    LW=round(F*SS*0.042)
    for f,num,at,side in quads: # ink underneath, round corners
        pts=[pr(*[k*s for k in at(u,v)]) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]; d.line(pts+pts[:2],fill=INK+(255,),width=LW*2,joint='curve'); [d.ellipse((x-LW,y-LW,x+LW,y+LW),fill=INK+(255,)) for x,y in pts]
    for f,num,at,side in quads:
        pts=[pr(*[k*s for k in at(u,v)]) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
        shade=1.0 if side is None else 0.985-0.13*max(0,(side+0.35)); d.polygon(pts,fill=tuple(round(v*shade) for v in (252,246,232))+(255,)); d.line(pts+pts[:2],fill=INK+(255,),width=round(LW*0.62),joint='curve')
        for u,v in P[num]:
            ring=[pr(*[k*s for k in at(u+.155*math.cos(t/20*math.tau),v+.155*math.sin(t/20*math.tau))]) for t in range(20)]; d.polygon(ring,fill=INK+(255,))
    return c.resize((F,F),Image.LANCZOS)
sheet=Image.new('RGBA',(6*F,6*F))
for i in range(N): sheet.paste(head(math.radians(-32)+math.tau*i/N),(i%6*F,i//6*F))
sheet.save(O+'head.webp',quality=92,method=6)
# ---- clouds and sun rays
whole=lambda x0,y0,x1,y1: box(x0,y0,x1,y1)&~sky
def biggest(m):
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); return lab==1+int(np.argmax(st[1:,4]))
clouds=[]
for i,w in enumerate(((480,4,990,190),(2005,36,2320,182))):
    k=biggest(whole(*w)); k=cv2.morphologyEx(k.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0; k=k&~grow(~k,1); cut(k,w,f'cloud-{i+1}'); clouds.append(k)
yel=(r>235)&(g>195)&(b<110); rays=box(1040,15,1690,262)&yel; cut(rays,(1040,15,1690,262),'rays')
# ---- the painting without them
bg=cv2.cvtColor(np.array(day),cv2.COLOR_RGB2BGR)
gone=grow(clouds[0]|clouds[1],6)|grow(rays,5)
headbox=poly([c15(*p) for p in [(395,60),(605,60),(605,245),(395,245)]])
skypart=(grow(m,7)|headbox)&(np.arange(H)[:,None]<395)
bg=cv2.inpaint(bg,((gone|skypart)*255).astype(np.uint8),7,cv2.INPAINT_TELEA)
# the sky behind him, row by row; then the hill, the fence and the ground's edge drawn on where the painting's own lines stop (read off it, column by column)
for y in range(150,416):
    row=bg[y,1690:1732]; good=np.abs(row.astype(int)-np.array([117,158,255])).sum(1)<90; c=np.median(row[good],axis=0) if good.sum()>8 else c
    k=np.where((skypart if y<395 else m|headbox)[y])[0]; k=k[(k>1725)&(k<2060)]; bg[y,k]=c; keep=c
X0,Y0,X1,Y1=1780,370,1960,545; q=4; p=Image.fromarray(cv2.cvtColor(bg,cv2.COLOR_BGR2RGB)).crop((X0,Y0,X1,Y1)).resize(((X1-X0)*q,(Y1-Y0)*q),Image.LANCZOS); d=ImageDraw.Draw(p)
T=lambda x,y:((x-X0)*q,(y-Y0)*q); at=lambda pts,x: float(np.interp(x,[v[0] for v in pts],[v[1] for v in pts]))
RIDGE=[(1804,400),(1818,403.5),(1832,406.5),(1850,409),(1875,412),(1900,414),(1920,415),(1938,415.5)]; TOP=[(1804,452.5),(1818,456),(1832,459.5),(1840,461.5),(1852,464.5),(1866,468),(1880,471.5),(1895,474),(1912,474),(1930,473)]
BOT=[(1804,483.5),(1818,486),(1832,489),(1840,491),(1860,495.5),(1880,498.5),(1900,500),(1912,500.5),(1930,500.5)]; GROUND=[(1804,514),(1818,516.5),(1832,519.5),(1840,521),(1860,524.5),(1880,528),(1900,531.5),(1912,534),(1930,537)]
def between(x0,x1,over,below):                                          # the ground between two lines, blended from the real columns on either side
    lc,rc=x0-1,x1+1; s_=lambda x,t: a[min(H-1,int(round(over(x)+4+t*(below(x)-over(x)-8)))),x-2:x+3].mean(axis=0)
    for x in range(x0,x1+1):
        u=(x-lc)/(rc-lc); y0,y1=over(x),below(x)
        for y in range(int(y0),int(y1)+1):
            t=min(1,max(0,(y-y0)/(y1-y0))); L_c,R_c=s_(lc if x0>1820 else lc-2,t),s_(rc,t)
            if L_c.sum()<250: L_c=R_c
            if R_c.sum()<250: R_c=L_c
            bg[y,x]=(L_c*(1-u)+R_c*u)[::-1]
F_=lambda pts: (lambda x: at(pts,x))
for y in range(385,416): bg[y,1806:1938]=np.where((y<F_(RIDGE)(np.arange(1806,1938)) if False else np.array([y<at(RIDGE,x) for x in range(1806,1938)]))[:,None],keep,bg[y,1806:1938])
between(1808,1932,F_(RIDGE),F_(TOP)); between(1834,1906,F_(TOP),F_(BOT)); between(1834,1906,F_(BOT),F_(GROUND)); between(1834,1906,F_(GROUND),lambda x:544)
p=Image.fromarray(cv2.cvtColor(bg,cv2.COLOR_BGR2RGB)).crop((X0,Y0,X1,Y1)).resize(((X1-X0)*q,(Y1-Y0)*q),Image.LANCZOS); d=ImageDraw.Draw(p)
def L(pts,x0,x1,w): xs=np.linspace(x0,x1,80); d.polygon([T(x,at(pts,x)-w/2) for x in xs]+[T(x,at(pts,x)+w/2) for x in xs[::-1]],fill=INK)
L(RIDGE,1804,1940,7.2); L(TOP,1804,1936,7.4); L(BOT,1830,1912,7.6); L(GROUND,1830,1912,9.4)
p=p.resize((X1-X0,Y1-Y0),Image.LANCZOS); clean=Image.fromarray(cv2.cvtColor(bg,cv2.COLOR_BGR2RGB)); clean.paste(p,(X0,Y0)); clean.save(A+'backgrounds/base.jpg',quality=93)
# the phone's picture was made from this one (make_phone_yard.py): the same places again
K=1440/1390; tall=Image.open(G+'source/art/tall.png').convert('RGB') if os.path.exists(G+'source/art/tall.png') else Image.open(A+'backgrounds/base.portrait.jpg').convert('RGB')
if not os.path.exists(G+'source/art/tall.png'): tall.save(G+'source/art/tall.png')
up=clean.crop((680,0,2070,1440)).resize((1440,round(1440*K)),Image.LANCZOS); tall.paste(up.crop((0,0,1440,585)),(0,190)); tall.save(A+'backgrounds/base.portrait.jpg',quality=92)
# ---- what hides a hen: the straw in the barn's loft and in the hen house's top hole
for name,w in (('straw-loft',(236,390,490,560)),('straw-hole',(2180,596,2340,680))):
    k=box(*w)&(yellow|((r>200)&(g>150)&(b<100))); k=biggest(k); k=grow(k,7)&(k|((r+g+b)<330)|yellow); k=cv2.morphologyEx(k.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))>0; cut(k,w,name)
ch=Image.open(G+'source/art/prop/chick.png').convert('RGBA').resize((224,224),Image.LANCZOS); ch.crop((0,0,224,150)).save(O+'chick.webp',quality=92)
# ---- the hen house at night: a lantern that swings and a wheel that turns
n_=Image.open(G+'source/art/night.png').convert('RGB'); na=np.array(n_); cx,cy,rad=1958,380,133
yy,xx=np.mgrid[0:H,0:W]; disc=((xx-cx)**2+(yy-cy)**2)<rad**2; loop=box(1920,222,2012,300); lm=disc|(loop&box(1932,222,1998,300)&((na.astype(int).sum(2)<150)|(na[...,0]>170)))
al=Image.fromarray((lm*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)); L_=n_.convert('RGBA'); L_.putalpha(al); L_.crop((1810,120,2106,524)).save(O+'lantern.webp',quality=92,method=6)
f=na.copy(); lm2=grow(lm,5)
for y in range(218,526):
    row=np.where(lm2[y])[0]
    if len(row):
        x0,x1=row[0]-2,row[-1]+2; l_,r_=f[y,x0].astype(float),f[y,x1].astype(float); t=np.linspace(0,1,x1-x0+1)[:,None]; mix=np.where(t<0.5,l_,r_); f[y,x0:x1+1]=mix
np_=Image.fromarray(f); WX,WY,RX,RY=2307,475,141,158
S=4; hole=np_.crop((2130,280,2490,680)).resize((360*S,400*S),Image.LANCZOS); d=ImageDraw.Draw(hole); d.ellipse(((WX-2130-RX)*S,(WY-280-RY)*S,(WX-2130+RX)*S,(WY-280+RY)*S),fill=(66,18,36),outline=INK,width=8*S)
for y in (455,582): 
    h=math.sqrt(max(0,1-((y-WY)/RY)**2))*RX; d.line([((WX-2130-h)*S,(y-280)*S),((WX-2130+h)*S,(y-280)*S)],fill=INK,width=6*S)
np_.paste(hole.resize((360,400),Image.LANCZOS),(2130,280)); np_.save(A+'backgrounds/bonus.jpg',quality=93)
D=330; w=Image.new('RGBA',(D*S,D*S)); d=ImageDraw.Draw(w); C=D*S/2
for i in range(10):
    t=math.tau*i/10; u=(math.cos(t),math.sin(t)); v=(-u[1],u[0]); pt=lambda R,k:(C+u[0]*R*S+v[0]*k*S,C+u[1]*R*S+v[1]*k*S); d.polygon([pt(20,12),pt(162,19),pt(162,-19),pt(20,-12)],fill=INK); d.polygon([pt(20,6.5),pt(162,13),pt(162,-13),pt(20,-6.5)],fill=(196,96,38))
for R,cc in ((46,INK),(39,(214,112,44)),(19,INK),(13,(70,52,52))): d.ellipse((C-R*S,C-R*S,C+R*S,C+R*S),fill=cc)
mk=Image.new('L',w.size); ImageDraw.Draw(mk).ellipse((C-157*S,C-157*S,C+157*S,C+157*S),fill=255); w.putalpha(Image.fromarray(np.minimum(np.array(mk),np.array(w.getchannel('A'))))); w.resize((D,D),Image.LANCZOS).save(O+'spokes.webp',quality=92,method=6)
print({f:os.path.getsize(O+f)//1024 for f in sorted(os.listdir(O))})
