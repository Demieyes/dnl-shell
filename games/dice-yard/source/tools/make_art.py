"""Everything of Dice Yard's that is built from its painted pieces (source/art), free: scenes for upright phones, the plank frame and its
wells, win banners, lettering, the bonus tiles, the straw wall of the scene change, cards. Run from the repo root."""
import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G='games/dice-yard/'; R=G+'source/art/'; A=G+'assets/'; F='/home/claude/fonts/TitanOne.ttf'; INK=(18,10,8,255); rnd=random.Random(6)
op=lambda p: Image.open(p).convert('RGBA')
def tight(im): return im.crop(im.getchannel('A').point(lambda v:255 if v>30 else 0).getbbox())
def fit(im,w=None,h=None): s=(w/im.width) if w else h/im.height; return im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.LANCZOS)
def put(c,im,x,y,turn=0):
    if turn: im=im.rotate(turn,Image.BICUBIC,expand=True)
    x,y=round(x-im.width/2),round(y-im.height/2); l=Image.new('RGBA',c.size); l.paste(im,(x,y)); c.alpha_composite(l)
P=lambda n: tight(op(R+f'prop/{n}.png')); Y=lambda n: tight(op(R+f'sym/{n}.png')); FLIP=Image.FLIP_LEFT_RIGHT

# ---- scenes
day,night=op(R+'scene.png').convert('RGB'),op(R+'night.png').convert('RGB')
day.save(A+'backgrounds/base.jpg',quality=93); night.save(A+'backgrounds/bonus.jpg',quality=93)
s=day.resize((2048,1152),Image.LANCZOS).crop((300,0,1740,1152)); a=np.array(s); top=np.median(a[:3],axis=(0,1)).astype(int); bot=np.median(a[-3:],axis=(0,1)).astype(int); Y0=640
tall=Image.new('RGB',(1440,2560)); tall.paste(tuple(int(v) for v in top),(0,0,1440,Y0+4)); tall.paste(tuple(int(v) for v in bot),(0,Y0+1100,1440,2560)); tall.paste(s,(0,Y0)); tall=tall.convert('RGBA')
tall.convert('RGB').save(A+'backgrounds/base.portrait.jpg',quality=92)
n=np.array(night.resize((4551,2560),Image.LANCZOS).crop((1500,0,2940,2560))).astype(np.float32); b=cv2.GaussianBlur(n,(0,0),3); Image.fromarray((n+.7*(n-b)).clip(0,255).astype(np.uint8)).save(A+'backgrounds/bonus.portrait.jpg',quality=92)

# ---- the frame: hand-cut planks, flat tones, thick outline. window = game.js frameArt.window
W,H,WIN=1320,1124,(85,101,1152,922); Q=2; fr=Image.new('RGBA',(W*Q,H*Q)); x0,y0,w,h=WIN; x1,y1=x0+w,y0+h
def plank(x,y,X,YY,along,face=(205,118,48,255),dark=(158,82,30,255),lite=(231,152,72,255),grain=(96,46,18,255)):
    n=14; j=lambda a: rnd.uniform(-a,a)
    if along=='x': pts=[(x+(X-x)*i/n,y+j(3)) for i in range(n+1)]+[(X+j(7),y+(YY-y)*i/3) for i in (1,2)]+[(X-(X-x)*i/n,YY+j(3)) for i in range(n+1)]+[(x+j(7),YY-(YY-y)*i/3) for i in (1,2)]
    else: pts=[(x+(X-x)*i/3,y+j(7)) for i in range(4)]+[(X+j(3),y+(YY-y)*i/n) for i in range(1,n)]+[(X-(X-x)*i/3,YY+j(7)) for i in range(4)]+[(x+j(3),YY-(YY-y)*i/n) for i in range(1,n)]
    m=Image.new('L',fr.size); ImageDraw.Draw(m).polygon([(min(W-3,max(3,a))*Q,b*Q) for a,b in pts],fill=255); inner=m.filter(ImageFilter.MinFilter(4*Q*2+1))
    fr.paste(INK,(0,0),m); t=Image.new('RGBA',fr.size,face); q=ImageDraw.Draw(t)
    if along=='x': q.rectangle((x*Q,(YY-(YY-y)*.27)*Q,X*Q,(YY+9)*Q),fill=dark); q.rectangle((x*Q,(y-9)*Q,X*Q,(y+13)*Q),fill=lite)
    else: q.rectangle(((X-(X-x)*.27)*Q,y*Q,(X+9)*Q,YY*Q),fill=dark); q.rectangle(((x-9)*Q,y*Q,(x+13)*Q,YY*Q),fill=lite)
    for i in range(8):
        u,v,l=rnd.uniform(.05,.85),rnd.uniform(.25,.68),rnd.uniform(.05,.13)
        if along=='x': a,b,c=x+(X-x)*u,y+(YY-y)*v,x+(X-x)*(u+l); q.polygon([(a*Q,b*Q),(c*Q,(b-2.6)*Q),(c*Q,(b+2.6)*Q)],fill=grain)
        else: a,b,c=x+(X-x)*v,y+(YY-y)*u,y+(YY-y)*(u+l); q.polygon([(a*Q,b*Q),((a-2.6)*Q,c*Q),((a+2.6)*Q,c*Q)],fill=grain)
    fr.paste(t,(0,0),inner)
plank(x0-74,y0-30,x0+3,y1+34,'y'); plank(x1-3,y0-30,x1+74,y1+34,'y'); plank(x0-80,y0-88,x1+80,y0+3,'x'); plank(x0-80,y1-3,x1+80,y1+88,'x')
hole=Image.new('L',fr.size,255); ImageDraw.Draw(hole).rounded_rectangle((x0*Q,y0*Q,x1*Q,y1*Q),16*Q,fill=0); al=Image.new('L',fr.size); al.paste(fr.getchannel('A'),(0,0),hole); fr.putalpha(al); d=ImageDraw.Draw(fr)
d.rounded_rectangle(((x0-5)*Q,(y0-5)*Q,(x1+5)*Q,(y1+5)*Q),20*Q,outline=INK,width=7*Q)
def nail(x,y,r=10): d.ellipse(((x-r-4)*Q,(y-r-4)*Q,(x+r+4)*Q,(y+r+4)*Q),fill=INK); d.ellipse(((x-r)*Q,(y-r)*Q,(x+r)*Q,(y+r)*Q),fill=(150,152,160,255)); d.pieslice(((x-r)*Q,(y-r)*Q,(x+r)*Q,(y+r)*Q),150,300,fill=(214,216,222,255))
for x in (x0-36,x1+36):
    for y in (y0-44,y1+44): nail(x,y)
FR=fr.resize((W,H),Image.LANCZOS); FR.save(A+'frame/reels.png')
bk=Image.new('RGBA',(1000,800),(44,20,20,255)); d=ImageDraw.Draw(bk)
for c in range(5):
    for r in range(4): x,y=c*200,r*200; d.rounded_rectangle((x+5,y+5,x+195,y+195),26,fill=(26,10,12,255)); d.rounded_rectangle((x+8,y+12,x+192,y+193),24,fill=(74,38,34,255) if (c+r)%2 else (64,31,29,255))
bk.resize((1200,960),Image.LANCZOS).save(A+'frame/backing.png')
nf=Image.new('RGBA',(400,400))  # the menu wears the same planks (nine-slice, 150 px corners)
for box,at in (((0,8,150,158),(0,0)),((W-150,8,W,158),(250,0)),((0,H-158,150,H-8),(0,250)),((W-150,H-158,W,H-8),(250,250)),((400,8,500,158),(150,0)),((400,H-158,500,H-8),(150,250)),((0,500,150,600),(0,150)),((W-150,500,W,600),(250,150))): nf.paste(FR.crop(box),at)
nf.save(A+'ui/deck-frame.webp',lossless=True)

# ---- lettering: fat wooden-block letters as in the logo
CREAM=dict(face=(255,245,236),low=(243,222,204),side=(255,112,8)); GOLD=dict(face=(255,206,24),low=(246,176,12),side=(196,16,36)); RED=dict(face=(255,92,60),low=(226,58,38),side=(120,14,30)); SKY=dict(face=(150,222,255),low=(96,184,240),side=(24,84,160)); PLUM=dict(face=(206,130,255),low=(168,88,232),side=(74,20,120))
def lettering(lines,w,h,tones,pad=26,arc=0):
    S=2; W,H=w*S,h*S; n=len(lines); size=600; fw=lambda z: max(sum(ImageFont.truetype(F,z).getlength(c)*1.03 for c in l) for l in lines)
    while fw(size)>W-2*pad*S or size*.86*n>H-2*pad*S: size-=6
    f=ImageFont.truetype(F,size); deep=int(size*.09); ink=max(3,int(size*.045)); out=Image.new('RGBA',(W,H)); y=H/2-size*.86*(n-1)/2-deep/2; r=random.Random(len(lines[0])); L=[]
    el=lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,2*k+1)); grow=lambda m,k: cv2.dilate(m.astype(np.uint8),el(k))>0
    for li,l in enumerate(lines):
        x=W/2-fw(size)/2 if n==1 else W/2-sum(f.getlength(c)*1.03 for c in l)/2; t=tones[li%len(tones)]
        for c in l:
            a=f.getlength(c)*1.03; X=x+a/2; x+=a
            if c==' ': continue
            yy=y+li*size*.86+r.uniform(-1,1)*size*.025+arc*((X-W/2)/(W/2))**2*size; k_=int(size*1.6); m=Image.new('L',(k_,k_)); ImageDraw.Draw(m).text((k_/2,k_/2),c,font=f,fill=255,anchor='mm'); m=grow(np.array(m.rotate(r.uniform(-3.5,3.5),Image.BICUBIC))>127,max(1,int(size*.012)))
            b=m.copy()
            for k in range(0,deep,max(1,deep//12)): b|=np.roll(np.roll(m,k,0),k//2,1)
            o=np.zeros((k_,k_,4),np.uint8); o[grow(b,ink)]=INK; p=np.zeros((k_,k_,4),np.uint8); p[b]=t['side']+(255,); p[grow(m,max(2,ink//2))]=INK; p[m]=t['low']+(255,); p[m&np.roll(m,-int(size*.05),0)&np.roll(m,-int(size*.02),1)]=t['face']+(255,); L.append((Image.fromarray(o),Image.fromarray(p),X,yy))
    for k in (0,1):
        for q in L: put(out,q[k],q[2],q[3])
    return out.resize((w,h),Image.LANCZOS)
def banner(name,words,tones,bits):
    im=Image.new('RGBA',(1400,500))
    for p,h,x,y,t in bits: put(im,fit(p,h=h),x,y,t); put(im,fit(p.transpose(FLIP),h=h),1400-x,y,-t)
    im.alpha_composite(lettering([words],1080,430,[tones],pad=20,arc=.05),(160,34)); im.save(A+f'banners/{name}.png')
P=lambda n: tight(op(R+f'prop_cel/{n}.png'))
e,g,k,c,co=P('egg'),P('golden'),P('chick'),P('C'),Y('H1')
banner('nice','NICE WIN',CREAM,[(e,190,120,300,14)]); banner('amazing','AMAZING',SKY,[(k,230,120,290,10)]); banner('epic','EPIC WIN',GOLD,[(g,250,110,280,14),(e,150,220,390,-10)])
banner('mega','MEGA WIN',RED,[(c,240,120,260,14),(g,170,215,390,-12)]); banner('insane','INSANE',PLUM,[(P('hen1'),330,140,260,6)]); banner('max','MAX WIN',GOLD,[(co,310,145,250,8),(c,170,250,400,-10)])
lettering(['TOTAL WIN'],1000,300,[GOLD]).save(A+'titles/total-win.png')
for n_,l,t in ((1,'EXTRA EGGS',CREAM),(7,'EGG BONUS',CREAM),(8,'SUPER EGGS',GOLD)): lettering([l],1000,300,[t]).save(A+f'titles/feature-{n_}.png')
lettering(['EGG','BONUS'],1000,460,[CREAM,GOLD]).save(A+'titles/tier-4.png'); lettering(['SUPER EGG','BONUS'],1000,460,[RED,GOLD]).save(A+'titles/tier-5.png')

# ---- the bonus board
for n_ in ('egg','golden','chick','broken','nest'): fit(P(n_),h=300).save(A+f'yard/{n_}.webp',quality=92)
fit(c,h=300).save(A+'yard/coin.webp',quality=92)
N=900; disc=Image.new('RGBA',(N,N)); q=ImageDraw.Draw(disc); O,Z,D=(255,112,8),(255,206,24),(214,40,48)
FIELDS=[('spins',O),('eggs',Z),('spins',O),('double',D),('eggs',Z),('spins',O),('eggs',Z),('double',D)]  # clockwise from the top (Yard.svelte knows this order)
q.ellipse((110,110,N-110,N-110),fill=INK)
for i,(z,col) in enumerate(FIELDS): q.pieslice((118,118,N-118,N-118),-90+i*45,-45+i*45,fill=col+(255,))
put(disc,fit(P('wheel'),h=880),N/2,N/2)
for i,(z,col) in enumerate(FIELDS):
    t=math.radians(-67.5+i*45); pic=fit(e,h=112) if z=='eggs' else fit(tight(lettering(['+2' if z=='spins' else 'x2'],240,190,[CREAM],pad=6)),h=92); put(disc,pic,N/2+math.cos(t)*250,N/2+math.sin(t)*250,-(i*45+22.5))
disc.resize((720,720),Image.LANCZOS).save(A+'yard/wheel.webp',quality=92); P('sign').save(A+'yard/sign.webp',quality=92)
hens=Image.new('RGBA',(4*420,420))
for i in range(4): hens.paste(op(R+f'prop/hen{i+1}.png').resize((420,420),Image.LANCZOS),(i*420,0))
hens.save(A+'yard/hens.webp',quality=90)
sw=Image.new('RGBA',(2600,1300)); q=ImageDraw.Draw(sw); edge=lambda x,s:[(x+(s*(90 if i%2 else -30))+rnd.uniform(-30,30),-20+i*1340/22) for i in range(23)]
L,Rr=edge(170,-1),edge(2430,1); q.polygon(L+Rr[::-1],fill=INK); q.polygon([(x+16,y) for x,y in L]+[(x-16,y) for x,y in Rr[::-1]],fill=(255,190,18,255))
for i in range(196):
    x,y=rnd.uniform(270,2250),rnd.uniform(0,1300); l,t=rnd.uniform(60,160),rnd.uniform(-.7,.7); col,wd=((224,146,8,255),11) if i%4<2 else ((255,222,96,255),11) if i%4==2 else (INK,8); q.line((x,y,x+l*math.cos(t),y+l*math.sin(t)),fill=col,width=wd)
sw.resize((1600,800),Image.LANCZOS).save(A+'decor/straw-wall.webp',quality=88)
dad=fit(tight(op(R+'dad_cut.png')),h=1000); dad.save(A+'decor/card-start.webp',quality=92); dad.save(A+'decor/card-end.webp',quality=92)
# the nests: 0 empty, then x2 to x128, each step its own colour (Yard.svelte reads them left to right)
STEP=[((236,214,186),(208,180,148)),((255,214,70),(232,174,30)),((255,150,46),(224,108,18)),((238,72,52),(190,38,36)),((190,96,232),(138,54,186)),((70,160,246),(34,106,200)),((255,206,24),(214,140,8))]
T=240; ti=Image.new('RGBA',(T*8,T)); d=ImageDraw.Draw(ti)
for i in range(8):
    x=i*T; d.rounded_rectangle((x+5,5,x+T-6,T-6),34,fill=INK)
    if i==0:
        d.rounded_rectangle((x+13,13,x+T-14,T-14),28,fill=(74,38,34,255)); put(ti,fit(P('nest'),w=172),x+T/2,T/2+10); q=Image.new('RGBA',(T,T),(74,38,34,150)); m=Image.new('L',(T,T)); ImageDraw.Draw(m).rounded_rectangle((13,13,T-14,T-14),28,fill=150); ti.paste(Image.composite(Image.new('RGBA',(T,T),(74,38,34,255)),ti.crop((x,0,x+T,T)),m),(x,0)); continue
    a,b=STEP[i-1]; d.rounded_rectangle((x+13,13,x+T-14,T-14),28,fill=b+(255,)); d.rounded_rectangle((x+13,13,x+T-14,T-32),28,fill=a+(255,)); lay=Image.new('RGBA',(T,T)); r=ImageDraw.Draw(lay)
    if i>=4:
        for k in range(12): t0=k*math.tau/12+.13; t1=t0+math.tau/24; r.polygon([(T/2,T/2-6),(T/2+300*math.cos(t0),T/2-6+300*math.sin(t0)),(T/2+300*math.cos(t1),T/2-6+300*math.sin(t1))],fill=tuple(min(255,v+26) for v in a)+(255,))
        m=Image.new('L',(T,T)); ImageDraw.Draw(m).rounded_rectangle((13,13,T-14,T-32),28,fill=255); ti.paste(Image.composite(lay,ti.crop((x,0,x+T,T)),Image.fromarray(np.minimum(np.array(m),np.array(lay.getchannel('A'))))),(x,0))
    ti.alpha_composite(lettering([f'x{2**i}'],T-18,T-60,[dict(face=(255,250,240),low=(240,222,206),side=(40,16,12))],pad=12),(x+9,24))
# the second row: the same nests once paid, the number small over a dark plate for the amount
t2=Image.new('RGBA',(T*8,T*2)); t2.paste(ti,(0,0))
for i in range(1,8):
    x=i*T; c=ti.crop((x,0,x+T,T)); d=ImageDraw.Draw(c); a,b=STEP[i-1]; d.rounded_rectangle((13,13,T-14,T-14),28,fill=a+(255,)); d.rounded_rectangle((13,112,T-14,T-14),28,fill=(42,16,8,255)); d.rectangle((13,112,T-14,150),fill=(42,16,8,255)); d.rectangle((13,106,T-14,112),fill=INK)
    c.alpha_composite(lettering([f'x{2**i}'],T-40,104,[dict(face=(255,250,240),low=(240,222,206),side=(40,16,12))],pad=8),(20,8)); t2.paste(c,(x,T))
t2.save(A+'yard/tiles.webp',quality=94)
# what rolls past before the eggs land: five strips of ten cells
SW,SH=190,1900; st=Image.new('RGBA',(SW*5,SH)); r=random.Random(4)
for c_ in range(5):
    for k in range(10):
        z=r.choice(['egg','nest','egg','chick','nest','egg']); put(st,fit(P(z),h=130 if z!='nest' else 100),c_*SW+SW/2,k*190+95,r.uniform(-24,24))
st.resize((SW*5*2//3,SH*2//3),Image.LANCZOS).save(A+'yard/strip.webp',quality=86)
sh=Image.new('RGBA',(640,320))
for row,(f1,f2) in enumerate((((255,240,226),(226,198,168)),((255,206,24),(226,146,8)))):
    for k in range(4):
        r=random.Random(k+3); n_=6; pts=[(80+rad*math.cos(t),80+rad*math.sin(t)) for t,rad in ((j*math.tau/n_+r.uniform(-.25,.25),r.uniform(34,66)) for j in range(n_))]; l=Image.new('RGBA',(160,160)); q=ImageDraw.Draw(l); q.polygon(pts,fill=f1+(255,)); q.polygon([pts[0],pts[1],pts[2],(80,80)],fill=f2+(255,)); q.line(pts+[pts[0],pts[1]],fill=INK,width=11,joint='curve'); sh.paste(l,(k*160,row*160))
sh.save(A+'yard/shells.webp',quality=92)
pr=Image.new('RGBA',(1000,1050))
for i,(l,t_) in enumerate((('+2 SPINS',CREAM),('5 EGGS',GOLD),('DOUBLE!',RED))): pr.paste(lettering([l],1000,350,[t_]),(0,i*350))
pr.save(A+'yard/prizes.webp',quality=92); fit(P('barrow').transpose(FLIP),w=700).save(A+'decor/barrow.webp',quality=92)
# the title screen's words on things from the yard (studio rule 15): a hanging board, and two planks under the films
sg=P('sign'); m0=sg.resize((1100,600),Image.LANCZOS); mx=Image.new('RGBA',(1100,690)); mx.alpha_composite(m0.crop((0,4,1100,94)),(0,0)); mx.alpha_composite(m0.crop((0,4,1100,600)),(0,90)); a_=fit(tight(lettering(['WIN UP TO'],900,260,[CREAM],pad=6)),h=92); b_=fit(tight(lettering(['10,000x'],900,300,[GOLD],pad=6)),h=172); mx.alpha_composite(a_,((1100-a_.width)//2,336)); mx.alpha_composite(b_,((1100-b_.width)//2,448)); mx.save(A+'ui/sign-max.webp',quality=92)
for i,(w_,t_) in enumerate((('EGG BONUS',CREAM),('WAGON WHEEL',GOLD)),1):
    # the plank without its ropes: its lower half, mirrored up
    low=sg.crop((0,round(sg.height*.6),sg.width,sg.height)); tg=Image.new('RGBA',(sg.width,low.height*2-6)); tg.paste(low.transpose(Image.FLIP_TOP_BOTTOM),(0,0)); tg.paste(low,(0,low.height-6)); tg=tg.resize((760,232),Image.LANCZOS)
    for nx in (44,716): dd=ImageDraw.Draw(tg); dd.ellipse((nx-15,101,nx+15,131),fill=INK); dd.ellipse((nx-10,106,nx+10,126),fill=(190,192,200,255))
    l_=tight(lettering([w_],700,220,[t_],pad=6)); l_=fit(l_,h=min(128,round(610*l_.height/l_.width))); tg.alpha_composite(l_,((760-l_.width)//2,(232-l_.height)//2)); tg.save(A+f'ui/tag-{i}.webp',quality=92)
print('art made')
