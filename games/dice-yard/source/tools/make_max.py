"""Max or Nothing (29 Dec 2026): its wheel (ten fields, 0 and 5 golden, the same odds as the maths), the two results, its
menu card and lettering. Free, from the painted pieces. Run from the repo root after make_art.py."""
import json, math
src=open('games/dice-yard/source/tools/make_art.py').read()
exec(src[:src.index('# ---- scenes')]); exec(src[src.index('# ---- lettering'):src.index('def banner(')])
N=1440; mid=N/2; w=Image.new('RGBA',(N,N)); d=ImageDraw.Draw(w)
ring=lambda r,c: d.ellipse((mid-r,mid-r,mid+r,mid+r),fill=c)
for r,c in ((712,INK),(696,(158,82,30,255)),(690,(205,118,48,255)),(612,INK)): ring(r,c)
for i in range(60):   # the grain of the rim
    t=i*math.tau/60+rnd.uniform(-.03,.03); r=rnd.uniform(632,672); a=rnd.uniform(.02,.07); d.arc((mid-r,mid-r,mid+r,mid+r),math.degrees(t),math.degrees(t+a),fill=(120,58,22,255),width=5)
for i in range(10):
    gold=i in (0,5); a=-90+i*36; d.pieslice((mid-598,mid-598,mid+598,mid+598),a,a+36,fill=(255,206,24,255) if gold else ((74,38,34,255) if i%2 else (96,50,42,255)))
    if gold:
        for k in range(4): d.pieslice((mid-598,mid-598,mid+598,mid+598),a+2+k*9,a+6+k*9,fill=(255,232,110,255))
for i in range(10):   # the spokes
    t=math.radians(-90+i*36); x,y=math.cos(t),math.sin(t); px,py=-y,x
    for hw,c in ((24,INK),(14,(205,118,48,255))): d.polygon([(mid+x*110+px*hw,mid+y*110+py*hw),(mid+x*622+px*hw,mid+y*622+py*hw),(mid+x*622-px*hw,mid+y*622-py*hw),(mid+x*110-px*hw,mid+y*110-py*hw)],fill=c)
maxw=fit(tight(lettering(['MAX'],700,300,[RED],pad=8)),w=270); gold=fit(P('golden'),h=170); bust=fit(P('broken'),h=170)
for i in range(10):
    t=math.radians(-72+i*36); turn=-(i*36+18)
    if i in (0,5): put(w,maxw,mid+math.cos(t)*474,mid+math.sin(t)*474,turn); put(w,gold,mid+math.cos(t)*310,mid+math.sin(t)*310,turn)
    else: put(w,bust,mid+math.cos(t)*440,mid+math.sin(t)*440,turn)
for i in range(10):
    t=math.radians(-90+i*36); x,y=mid+math.cos(t)*654,mid+math.sin(t)*654; d.ellipse((x-24,y-24,x+24,y+24),fill=INK); d.ellipse((x-16,y-16,x+16,y+16),fill=(255,226,122,255))
ring(150,INK); ring(134,(255,112,8,255)); ring(112,(255,150,46,255)); put(w,fit(P('hen1'),h=205),mid,mid)
w.resize((900,900),Image.LANCZOS).save(A+'yard/maxwheel.webp',quality=92)
r=Image.new('RGBA',(1000,700)); r.paste(lettering(['MAX WIN!'],1000,350,[GOLD]),(0,0)); r.paste(lettering(['NOTHING!'],1000,350,[SKY]),(0,350)); r.save(A+'yard/maxresult.webp',quality=92)
lettering(['MAX OR NOTHING'],1000,300,[GOLD]).save(A+'titles/feature-6.png')
w.resize((1000,1000),Image.LANCZOS).save(R+'max/wheel.png')
