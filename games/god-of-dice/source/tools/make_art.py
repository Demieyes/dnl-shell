"""God of Dice: every picture the shell needs, cut from the painted sheets in source/art. Run from the repo root (python3)."""
import numpy as np, os, json, sys
from PIL import Image, ImageDraw
from scipy import ndimage as N
G='games/god-of-dice/'; S=G+'source/art/'; A=G+'assets/'; L=Image.LANCZOS
for d in 'symbols frame titles ui cards banners backgrounds dice'.split(): os.makedirs(A+d,exist_ok=True)
op=lambda n: Image.open(S+n+'.png').convert('RGBA')
def pieces(f,grow=10,least=2500):
    """the separate things on a sheet, as (centre x, centre y, picture)"""
    a=np.array(op(f)); m=a[...,3]>40; lab,_=N.label(N.binary_dilation(m,iterations=grow)); out=[]
    for i,s in enumerate(N.find_objects(lab),1):
        k=(lab[s]==i)
        if (k&m[s]).sum()<least: continue
        q=a[s].copy(); q[...,3]=np.where(k,q[...,3],0); q[...,3][q[...,3]<12]=0; p=Image.fromarray(q); out.append(((s[1].start+s[1].stop)/2/m.shape[1],(s[0].start+s[0].stop)/2/m.shape[0],p.crop(p.getbbox())))
    return out
def grid(f,cols,rows,names,**k):
    got={}
    for x,y,p in pieces(f,**k): j=int(y*rows)*cols+int(x*cols); got[j]=max([got.get(j),p],key=lambda q:q.width*q.height if q else 0)
    return {n:got[j] for j,n in enumerate(names) if n}
def on(p,w,h,fill=.98,cy=.5):
    k=min(w*fill/p.width,h*fill/p.height); q=p.resize((max(1,round(p.width*k)),max(1,round(p.height*k))),L); o=Image.new('RGBA',(w,h)); o.paste(q,((w-q.width)//2,round((h-q.height)*cy))); return o
def save(p,path,**k): p.save(A+path,**({'quality':93} if path.endswith('webp') else {'quality':92} if path.endswith('jpg') else {})|k)
# symbols (the low ones are A K Q J 10 dice, DiceDad's wish, 31 Dec 2026; the faces they had before are in lows.png)
for n,p in (grid('highs',2,2,['H1','H2','H3','H4'])|grid('royals',3,2,['L1','L2','L3','L4','L5'],grow=14)|grid('lows',3,2,[None]*5+['S'])).items(): save(on(p,512,512,.97),f'symbols/{n}.png')
for n,p in grid('amber',3,2,['d1','d2','d3','d4','d5','d6']).items(): save(p.resize((320,round(p.height*320/p.width)),L),f'dice/{n}.webp')
# scenes
for a,b in (('scene','base'),('night','bonus'),('tall','base.portrait'),('nighttall','bonus.portrait')): save(op(a).convert('RGB'),f'backgrounds/{b}.jpg')
# the board's frame: 6 x 5 square cells in its window
f=op('frame').crop((29,38,2023,1481)); k=1231*6/5/1567; f=f.resize((round(f.width*k),f.height),L); save(f,'frame/reels.png'); print('frameArt',f.size,[round((242-29)*k),185-38,round(1567*k),1231])
# lettering
def sheet(f,cuts,names):
    """a two-column sheet whose rows end at `cuts`: every loose stroke goes with the row its middle is in"""
    a=np.array(op(f)); lab,_=N.label(a[...,3]>40); H_,W_=lab.shape; own={}
    for i,s in enumerate(N.find_objects(lab),1): own.setdefault(sum((s[0].start+s[0].stop)/2/H_>c for c in cuts)*2+int((s[1].start+s[1].stop)/2/W_*2),[]).append(i)
    out={}
    for j,n in enumerate(names): q=a.copy(); q[...,3]=np.where(np.isin(lab,own[j]),q[...,3],0); p=Image.fromarray(q); out[n]=p.crop(p.getbbox())
    return out
W=sheet('words',(.185,.345,.53,.69,.83),['nice','amazing','epic','mega','insane','max','f1','f4','f7','f8','total-win','multi'])
for n in 'nice amazing epic mega insane max'.split(): save(on(W[n],1400,500),f'banners/{n}.png')
for n in '1478': save(on(W['f'+n],1000,300),f'titles/feature-{n}.png'); save(on(W['f'+n],800,320),f'titles/deck-{n}.png')
save(on(W['f7'],1000,460),'titles/tier-4.png'); save(on(W['f8'],1000,460),'titles/tier-5.png'); save(on(W['total-win'],1000,300),'titles/total-win.png')
X={n:(lambda p:p.crop(p.getbbox()))(op('words2').crop((0,t,1920,b))) for n,t,b in (('final',0,380),('dice',380,770),('spin',770,1080))}
save(X['final'].resize((1100,round(X['final'].height*1100/X['final'].width)),L),'dice/final-roll.webp'); save(on(X['spin'],420,140),'frame/gain.png')
lg=op('logo'); save(on(lg.crop(lg.getbbox()),1200,600),'titles/logo.png')
# the interface kit: bar, square frame, coin, hanging sign, name plate
K=sorted(pieces('kit',grow=8,least=20000),key=lambda q:q[1]); bar=K[0][2]; rest=K[1:]; sq=min(rest,key=lambda q:q[0])[2]; right=sorted([q for q in rest if q[0]>.6],key=lambda q:q[1]); sign,plate=right[0][2],right[1][2]; coin=[q for q in rest if .35<q[0]<.6][0][2]
print('kit',bar.size,sq.size,coin.size,sign.size,plate.size)
save(on(coin,300,300,1),'ui/buy-coin.webp'); save(on(sign,1100,690),'ui/sign-max.webp')
def wide(p,w,h,a,b):
    """a long piece made w x h: its ends (a, b source px) keep their shape, the middle stretches"""
    k=h/p.height; q=p.resize((round(p.width*k),h),L); a,b=round(a*k),round(b*k); o=Image.new('RGBA',(w,h)); o.paste(q.crop((0,0,a,h)),(0,0)); o.paste(q.crop((q.width-b,0,q.width,h)),(w-b,0)); o.paste(q.crop((a,0,q.width-b,h)).resize((w-a-b,h),L),(a,0)); return o
b=Image.new('RGBA',(500,bar.height)); b.paste(bar.crop((0,0,88,bar.height)),(0,0)); b.paste(bar.crop((210,0,534,bar.height)),(88,0)); b.paste(bar.crop((bar.width-88,0,bar.width,bar.height)),(412,0)); save(wide(b,1521,147,88,88),'ui/bar.webp'); save(wide(b,676,168,88,88),'ui/bar-up.webp') # (no straps: the buttons sit there)
# nine-slice, 150 px corners of 400: the corner blocks sit in the corners, the beams stretch
save(sq.resize((400,400),L),'ui/deck-frame.webp')
for n,w in (('tag-1','f7'),('tag-2','f4')):
    o=plate.resize((760,232),L); t=on(W[w],600,150); o.alpha_composite(t,(80,40)); save(o,f'ui/{n}.webp')
# the multiplier sign on the frame: the hanging plaque without its words
s=np.array(sign); h=s.shape[0]; top=int(h*.33); body=s[top:]; hh,ww=body.shape[:2]; o=Image.fromarray(body); d=ImageDraw.Draw(o)
c=lambda x,y:(x*ww,y*hh); d.polygon([c(.085,.5),c(.185,.12),c(.815,.12),c(.915,.5),c(.815,.87),c(.185,.87)],fill=(54,16,44,255)); q=on(X['dice'],round(ww*.44),round(hh*.24)); o.alpha_composite(q,(round(ww*.28),round(hh*.13))); o=o.crop(o.getbbox()); save(o.resize((600,300),L),'frame/plaque.png')
# menu cards
C=op('cards').convert('RGB')
for n,(x,y) in {'1':(0,0),'4':(1,0),'7':(0,1),'8':(1,1)}.items():
    q=C.crop((x*1024+4,y*1024+4,x*1024+1020,y*1024+1020)); dx=(1016-962)//2; save(q.crop((dx,0,dx+962,1016)).resize((720,760),L),f'cards/deck-{n}.jpg'); save(q.crop((0,30,1016,665)).resize((640,400),L),f'cards/feature-{n}.jpg')
import shutil; shutil.copy(A+'cards/feature-7.jpg',A+'cards/callout-1.jpg'); shutil.copy(A+'cards/feature-4.jpg',A+'cards/callout-2.jpg')
# painted numbers
H=200; D={}
for f,names in (('digits',['01234','56789','x+$.,']),('digits2',['€£¥AC','MRSGU','DTB'])):
    if not os.path.exists(S+f+'.png'): continue
    a=np.array(op(f)); m=a[...,3]>40; lab,_=N.label(m); o=[(s,i) for i,s in enumerate(N.find_objects(lab),1) if (lab[s]==i).sum()>300]; R=[[],[],[]]
    for s,i in o: R[min(2,int((s[0].start+s[0].stop)/2/m.shape[0]*3))].append((s,i))
    for r,chars in zip(R,names):
        r.sort(key=lambda q:q[0][1].start); assert len(r)==len(chars),(f,chars,len(r))
        for (s,i),ch in zip(r,chars): q=a[s].copy(); q[...,3]=np.where(lab[s]==i,q[...,3],0); D[ch]=Image.fromarray(q)
k=150/D['0'].height; x=4; cuts={}; parts=[]
for ch in '0123456789.,x+$€£¥ACXMRSGUDTB':
    p=D.get(ch) or (D['x'] if ch=='X' else None)
    if not p: continue
    g=150/p.height if ch.isalnum() and ch!='x' or ch in '€£¥' else k*(1.02 if ch=='$' else 1); p=p.resize((round(p.width*g),round(p.height*g)),L); base=172; y=base-p.height
    if ch=='$': y=base-75-p.height//2
    if ch==',': y=base-round(p.height*.62)
    if ch=='+': y=base-75-p.height//2+6
    parts.append((p,x,y)); cuts[ch]=[x-3,y,p.width-4 if ch not in '.,' else p.width,p.height]; x+=p.width+8
o=Image.new('RGBA',(x,H)); [o.paste(p,(a,b)) for p,a,b in parts]; o.save(A+'ui/digits.png')
line=f"	digits: {{ width: {x}, height: {H}, glyphs: {{ "+', '.join(f"{c if c.isalnum() else repr(c)}: {[max(0,v) for v in q]}" for c,q in cuts.items())+' } },\n'
import re; p=G+'game.js'; t=open(p).read(); t=re.sub(r"\tdigits: \{ width.*\n",'',t); t=t.replace('\thud: {',line+'\thud: {',1); open(p,'w').write(t); print('digits',x,len(cuts))
