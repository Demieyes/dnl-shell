import sys,random,math,subprocess; import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
T='/home/claude/demieyes/dnl-shell/games/cauldron-queen/source/fonts/TitanOne.ttf'; F=lambda s: ImageFont.truetype(T,s)
W,H=1920,1080; INK=(18,8,16); L=Image.LANCZOS
sym={n:Image.open(f'sym/{n}.png') for n in ['H1','H2','H3','H4','L1','L2','L3','L4','L5','S','d1','d2','d3','d4','d5','d6']}
fit=lambda p,w,h:(lambda k:p.resize((max(1,int(p.width*k)),max(1,int(p.height*k))),L))(min(w/p.width,h/p.height))
def put(o,p,cx,cy): o.paste(p,(int(cx-p.width/2),int(cy-p.height/2)),p)
def num(s,h):
    g=[(lambda p:p.crop(p.getbbox()))(Image.open('sym/n_%s.png'%{'.':'dot',',':'comma','$':'usd','+':'plus'}.get(c,c))) for c in s]; ov=.03
    w=int(sum(x.width for x in g)-ov*300*(len(g)-1)); q=Image.new('RGBA',(w,320)); x=0
    for a in g: q.alpha_composite(a,(int(x),320-a.height)); x+=a.width-ov*300
    return fit(q,9999,h)
ch=Image.open('/mnt/user-data/uploads/2ce176a1-image.png').convert('RGBA'); ch.putalpha(ch.getchannel('A').point(lambda v:0 if v<60 else v)); ch=fit(ch.crop(ch.getbbox()),760,960)
logo=Image.open('logo.png'); logo=fit(logo.crop(logo.getbbox()),390,300)
# frame: opening 242..1809 x 185..1416 of 2048x1536
C=(148,140); K=C[1]*5/1231; fr=Image.open('frame.png'); fr=fr.resize((int(2048*C[0]*6/1567),int(1536*K)),L); BX,BY=425,118; FX,FY=int(BX-242*C[0]*6/1567),int(BY-185*K)
bg=Image.open('scene.png').convert('RGB').resize((W,H),L)
random.seed(5); N=['H1','H2','H3','H4','L1','L2','L3','L4','L5']; WT=[2,3,3,4,6,6,6,6,6]
G=[[random.choices(N,WT)[0] for _ in range(6)] for _ in range(5)]; WIN=[(0,0),(1,2),(1,4),(2,0),(2,5),(3,1),(3,3),(4,2),(4,5)]
for r in range(5):
    for c in range(6): G[r][c]='L3' if (r,c) in WIN else ('L2' if G[r][c]=='L3' else G[r][c])
G[0][1]='S'; G[4][3]='S'
def static():
    o=bg.copy(); g=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(g); d.rectangle((BX-6,BY-6,BX+C[0]*6+6,BY+C[1]*5+6),fill=(38,12,36,236))
    for c in range(1,6): d.line((BX+c*C[0],BY,BX+c*C[0],BY+C[1]*5),fill=(120,48,84,120),width=3)
    o.paste(g,(0,0),g); o.paste(fr,(FX,FY),fr); o.paste(logo,(16,18),logo); d=ImageDraw.Draw(o)
    for y,a,b,f,lo in ((430,'BUY','BONUS',(255,150,24),(222,92,14)),(610,'SUPER','BONUS',(214,36,110),(140,18,86))):
        P=[(40,y-62),(262,y-74),(286,y-20),(262,y+62),(24,y+74),(16,y+10)]; Q=lambda e:[(151+(x-151)*e,y+(z-y)*e) for x,z in P]
        d.polygon(Q(1.1),fill=INK); d.polygon(Q(1),fill=f); d.polygon([Q(1)[3],Q(1)[4],Q(1)[5],Q(1)[2]],fill=lo)
        for t,yy in ((a,y-22),(b,y+22)): d.text((151,yy),t,font=F(40),fill='white',anchor='mm',stroke_width=5,stroke_fill=INK)
    P=[(400,952),(1330,944),(1352,1000),(1318,1056),(388,1062),(372,1008)]
    d.polygon([(860+(x-860)*1.012,1003+(z-1003)*1.12) for x,z in P],fill=(255,168,34)); d.polygon(P,fill=(44,14,40))
    for x,a,b in ((505,'BALANCE','$5,000.00'),(1205,'BET','$1.00')): d.text((x,975),a,font=F(22),fill='#ffbf5a',anchor='mm'); d.text((x,1016),b,font=F(36),fill='white',anchor='mm')
    d.text((855,966),'WIN',font=F(22),fill='#ffbf5a',anchor='mm'); return o
ST=static(); IM={n:fit(sym[n],C[0]*.93,C[1]*.93) for n in N+['S']}; BIG={n:sym[n] for n in N+['S']}
def board(t,pulse=0,dim=0,win='$0.00',char=True):
    o=ST.copy()
    for r in range(5):
        for c in range(6):
            if (r,c) not in WIN: put(o,IM[G[r][c]],BX+(c+.5)*C[0],BY+(r+.5)*C[1])
    if dim:
        v=Image.new('L',(W,H)); ImageDraw.Draw(v).rectangle((BX,BY,BX+C[0]*6,BY+C[1]*5),fill=int(175*dim)); o.paste((20,4,22),(0,0),v)
    for r,c in WIN:
        s=1+.14*pulse*abs(math.sin(t*7+c*.5)); put(o,fit(BIG['L3'],C[0]*.93*s,C[1]*.93*s).rotate(5*pulse*math.sin(t*9+r),resample=Image.BICUBIC,expand=True),BX+(c+.5)*C[0],BY+(r+.5)*C[1])
    if char: o.paste(ch,(W-ch.width+36,H-ch.height+4+int(7*math.sin(t*2.4))),ch)
    put(o,num(win,46),855,1012); return o
def hand(i,z=1,sx=0,sy=0):
    p=Image.open(f'mf1/{i:03d}.png').convert('RGB'); w,h=int(W*z),int(H*z); p=p.resize((w,h),Image.BICUBIC); fx,fy=.46,.55; x=int((w-W)*fx+sx); y=int((h-H)*fy+sy); x=max(0,min(w-W,x)); y=max(0,min(h-H,y)); return p.crop((x,y,x+W,y+H))
def lines(o,cx,cy,k,col=(255,255,255)):
    d=ImageDraw.Draw(o,'RGBA'); R=random.Random(k)
    for _ in range(46):
        a=R.uniform(0,6.283); r0=R.uniform(560,900); w=R.uniform(.004,.016); d.polygon([(cx+r0*math.cos(a),cy+r0*math.sin(a)),(cx+2300*math.cos(a-w),cy+2300*math.sin(a-w)),(cx+2300*math.cos(a+w),cy+2300*math.sin(a+w))],fill=col+(210,))
def wipe(a,b,k,rev=False):
    # a jagged slash opens across the screen
    m=Image.new('L',(W,H)); d=ImageDraw.Draw(m); h=(W+H)*.62*k**1.5; e=[]; n=14
    pts=lambda off,j:[( -100+i*(W+200)/n, H*.5+(W/2-(-100+i*(W+200)/n))*.42+off+(j if i%2 else -j)) for i in range(n+1)]
    d.polygon(pts(-h,34*(1-k)+8)+pts(h,-34*(1-k)-8)[::-1],fill=255); r=m.filter(ImageFilter.MaxFilter(25)); o=a.copy(); o.paste((255,60,150),(0,0),m.filter(ImageFilter.MaxFilter(41))); o.paste((255,255,255),(0,0),r); o.paste(b,(0,0),m); return o
def impact(i,inv):
    g=np.array(hand(i,1.08).convert('L').filter(ImageFilter.GaussianBlur(1.5))); m=g>118
    if inv: m=~m
    a=np.where(m[...,None],np.array((255,255,255),np.uint8),np.array((24,4,20),np.uint8)); o=Image.fromarray(a.astype(np.uint8)); lines(o,W*.45,H*.6,i,(255,255,255) if not inv else (24,4,20)); return o
eo=lambda x:1-(1-min(1,max(0,x)))**3
def ring(o,cx,cy,k):
    if not 0<k<1: return
    d=ImageDraw.Draw(o,'RGBA'); r=90+250*eo(k); a=int(255*(1-k)); d.ellipse((cx-r,cy-r*.42,cx+r,cy+r*.42),outline=(255,230,150,a),width=int(26*(1-k))+2)
    for q in range(9): t=q*.7+cx; x,y=cx+math.cos(t)*r*1.1,cy+math.sin(t)*r*.55-60*math.sin(k*3); s=16*(1-k); d.polygon([(x,y-s),(x+s*.5,y),(x,y+s),(x-s*.5,y)],fill=(255,190,60,a))
def film(dice,base,out,fps=30,total=5.6):
    mult=int(''.join(map(str,dice))); n=len(dice); amt=base*mult; cx0=BX+C[0]*3; cy=BY+C[1]*2.05; gap={1:0,2:270,3:240,4:212}[n]; sz={1:300,2:280,3:250,4:225}[n]
    X=[cx0+(i-(n-1)/2)*gap for i in range(n)]; TL=[3.38+.13*i for i in range(n)]; ts=TL[-1]+.34; fx=[(.12,.95),(.42,1.08),(.72,1.05),(.02,.7)]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for f in range(int(total*fps)):
        t=f/fps; R=random.Random(f)
        def hs(t):
            if t<1.86:
                k=(t-.9)/.96; sh=5+16*k; return hand(int(42+k*25),1.34-.30*eo((t-.9)/.3)+.05*k,R.uniform(-sh,sh)*2,R.uniform(-sh,sh))
            i=min(112,int(69+(t-1.96)*27)); z=1.03+.10*(1-eo((t-1.96)/.5)); sh=18*(1-min(1,(t-1.96)/.5)); o=hand(i,z,R.uniform(-sh,sh),R.uniform(-sh,sh))
            if 2.1<t<2.45: lines(o,W*.46,H*.58,f)
            for j in range(n):
                k=(t-2.42-j*.07)/.5
                if 0<k<1:
                    e=k**1.7; s=60+620*e; q=fit(sym[f'd{1+(f*2+j*3)%6}'],s,s).rotate((f*47+j*90)%360,resample=Image.BICUBIC,expand=True); tx,ty=fx[j]; x=W*(.46+(tx-.46)*e*1.25); y=H*(.6+(ty-.6)*e*1.25)
                    d=ImageDraw.Draw(o,'RGBA'); dx,dy=x-W*.46,y-H*.6; L0=math.hypot(dx,dy)+1; ux,uy=-dy/L0,dx/L0; w=s*.36; d.polygon([(W*.46,H*.6),(x+ux*w,y+uy*w),(x-ux*w,y-uy*w)],fill=(255,170,30,130)); d.polygon([(W*.46,H*.6),(x+ux*w*.5,y+uy*w*.5),(x-ux*w*.5,y-uy*w*.5)],fill=(255,244,190,170)); put(o,q,x,y)
            return o
        def bs(t):
            o=board(t,.5 if t<ts else 1,.95 if t<4.9 else .5,'$%s'%format(base if t<ts+.25 else base+(amt-base)*eo((t-ts-.25)/.7),',.2f'))
            for j in range(n):
                k=(t-TL[j]+.32)/.32
                if k<=0: continue
                if k<1:
                    e=k*k; s=sz*(2.6-1.6*e); y=cy-560*(1-e); q=fit(sym[f'd{1+(f*2+j)%6}'],s*1.2,s*1.28).rotate((f*61+j*50)%360,resample=Image.BICUBIC,expand=True); x=X[j]+(cx0-X[j])*(1-e)*.4
                    d=ImageDraw.Draw(o,'RGBA'); d.polygon([(x-s*.36,y),(x+s*.36,y),(x+(x-X[j])*.5,y-520)],fill=(255,150,30,120)); put(o,q,x,y)
                else:
                    b=t-TL[j]; sq=math.exp(-b*9)*math.cos(b*30); q=fit(sym[f'd{dice[j]}'],sz*1.0,sz*1.28); q=q.resize((int(q.width*(1+.24*sq)),int(q.height*(1-.24*sq))),L); y=cy+sz*.64-q.height/2; ring(o,X[j],cy+sz*.5,b/.4); put(o,q,X[j],y)
            if t>ts:
                b=t-ts; s=1+1.5*(1-eo(b/.16)); g=num(f'{mult}x',int(225*s)); 
                if g.width>C[0]*6*1.05*s: g=fit(g,C[0]*6*1.05*s,999)
                if b<.12: lines(o,cx0,cy+300,f,(255,214,90))
                put(o,g.rotate(4,resample=Image.BICUBIC,expand=True),cx0,cy+sz*.64+150)
            sh=0
            for q in TL+[ts]:
                if 0<=t-q<.22: sh=max(sh,(16 if q==ts else 9)*(1-(t-q)/.22))
            if sh: o=o.transform((W,H),Image.AFFINE,(1,0,R.uniform(-sh,sh),0,1,R.uniform(-sh,sh)))
            return o
        if t<.9: o=board(t,1,.75*eo((t-.15)/.3),'$%.2f'%base)
        elif t<1.1: o=wipe(board(t,1,.75,'$%.2f'%base),hs(t),(t-.9)/.2+.05)
        elif t<1.86: o=hs(t)
        elif t<1.96: o=impact(66 if t<1.91 else 68,t<1.91)
        elif t<2.98: o=hs(t)
        elif t<3.06: o=Image.blend(hs(t),Image.new('RGB',(W,H),(255,248,220)),.55+.45*(t-2.98)/.08)
        elif t<3.18: o=Image.blend(Image.new('RGB',(W,H),(255,248,220)),bs(t),(t-3.06)/.12)
        else: o=bs(t)
        p.stdin.write(o.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
if __name__=='__main__':
    board(0,0,0,'$0.00').save('God-Of-Dice-Anime-Board.png')
    if 'still' not in sys.argv: film([2,5],2,'r2.mp4'); film([4,6,3,1],.5,'r4.mp4',total=6.0)
