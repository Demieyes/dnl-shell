"""The upright scenes, drawn so that what the board leaves free is full of farm (harsh review, 29 Dec 2026: "the bottom half of a phone is an empty
orange plain"), and the hanging sign of the Total Win card. From the painted pieces, free. Run from the repo root, after make_art.py."""
import random
src=open('games/dice-yard/source/tools/make_art.py').read(); exec(src[:src.index('# ---- scenes')])
import os
rnd=random.Random(11); W,H=1440,2560
day,night=op(R+'scene.png').convert('RGB').resize((2560,1440),Image.LANCZOS),op(R+'night.png').convert('RGB')
Q=2
def shape(c,pts,fill,line=9):
    """a flat piece with a thick ink line, drawn at twice the size"""
    xs,ys=[p[0] for p in pts],[p[1] for p in pts]; x0,y0=min(xs)-20,min(ys)-20; w,h=int(max(xs)-x0+20),int(max(ys)-y0+20)
    l=Image.new('RGBA',(w*Q,h*Q)); d=ImageDraw.Draw(l); q=[((x-x0)*Q,(y-y0)*Q) for x,y in pts]; d.polygon(q,fill=fill)
    if line: d.line(q+q[:2],fill=INK,width=line*Q,joint='curve')
    l=l.resize((w,h),Image.LANCZOS); t=Image.new('RGBA',c.size); t.paste(l,(int(x0),int(y0))); c.alpha_composite(t)
def tuft(c,x,y,w,h=None,n=5):
    h=h or w*.55; pts=[(x-w/2,y)]
    for i in range(n):
        u=(i+.5)/n; lean=(u-.5)*w*.5; k=1-abs(u-.5)*1.1
        pts+=[(x-w/2+w*u+lean,y-h*k*rnd.uniform(.85,1.1)),(x-w/2+w*(i+1)/n+lean*.3,y-h*.22)]
    pts+=[(x+w/2,y),(x,y+h*.12)]; shape(c,pts,(255,206,24,255),7)
def stone(c,x,y,w): shape(c,[(x+w/2*math.cos(a/12*math.tau),y+w*.24*math.sin(a/12*math.tau)) for a in range(12)],(196,118,38,255),6)
def egg(c,n,x,y,w,turn=0): put(c,fit(P(n),w=w),x,y,turn)
def nest(c,x,y,w,eggs=('egg','egg')):
    """the whole nest, the eggs in it, then its front rim again over their feet"""
    e=fit(P('nest'),w=w); at=(round(x-w/2),round(y-e.height/2)); l=Image.new('RGBA',c.size); l.paste(e,at); c.alpha_composite(l)
    for i,k in enumerate(eggs): egg(c,k,x+(i-(len(eggs)-1)/2)*w*.24,y-w*.13,w*.27,(i-(len(eggs)-1)/2)*-16)
    m=Image.new('L',e.size,255); ImageDraw.Draw(m).ellipse((e.width*.17,-e.height*.6,e.width*.83,e.height*.57),fill=0)
    f=e.copy(); f.putalpha(Image.fromarray(np.minimum(np.array(m),np.array(e.getchannel('A'))))); l=Image.new('RGBA',c.size); l.paste(f,at); c.alpha_composite(l)

# ---- day: the horizon with sun, tractor and scarecrow stands above the board; barn door, wheel, nests and barrow below it
K=1440/1390; part=day.crop((680,0,2070,1440)).resize((W,round(1440*K)),Image.LANCZOS)   # tractor to scarecrow
top=tuple(int(v) for v in np.median(np.array(part)[:3],axis=(0,1))); OFF=190
c=Image.new('RGB',(W,H),top); c.paste(part,(0,OFF)); c=c.convert('RGBA')
grass=tuple(np.array(part)[700,700])+(255,); ground=(221,140,51,255); low=(204,122,40,255)
G0=1690
d=ImageDraw.Draw(c); d.rectangle((0,1000,W,H),fill=grass)
# two far rows in the meadow, so it is no plain
for y in (980,1230,1470):
    for x in range(60,W,250): x+=rnd.uniform(-60,60); shape(c,[(x-26,y),(x-16,y-30),(x-4,y-6),(x+4,y-38),(x+12,y-6),(x+26,y-26),(x+30,y)],(104,132,34,255),0)
wave=lambda y,a,s: [(x,y+a*math.sin(x/210+s)+a*.5*math.sin(x/83+s*2)) for x in range(-20,W+21,20)]
shape(c,wave(G0,12,0)+[(W+60,H+60),(-60,H+60)],ground,10); shape(c,wave(1985,16,2)+[(W+60,H+60),(-60,H+60)],low,0)
# bushes on the edge of the yard, cut from the scene's own green
for x,y,r in ((40,G0,150),(200,G0+4,105),(1400,G0,150),(1250,G0+2,100)):
    shape(c,[(x-r*1.15,y+6)]+[(x+r*1.1*math.cos(math.pi-math.pi*a/24)*1.0,y-r*(.72*math.sin(math.pi*a/24)+.12*abs(math.sin(math.pi*a/24*4)))) for a in range(25)]+[(x+r*1.15,y+6)],(142,170,42,255),9)
wheel=Image.open(R+'scene.png').convert('RGB').resize((2560,1440),Image.LANCZOS).crop((0,880,300,1232))
barrow=fit(P('barrow'),w=430); put(c,barrow,505,1850)
nest(c,170,1870,300); nest(c,1010,1790,200,('golden',)); nest(c,300,2110,260,('egg','golden')) ; nest(c,1230,2215,240)
for x,y,w in ((60,1765,150),(330,1735,120),(760,1750,150),(820,2080,170),(1370,1790,170),(80,2240,190),(620,2290,170),(1000,2380,200),(1400,2450,220)): tuft(c,x,y,w)
for x,y,w in ((700,1900,60),(760,1925,34),(900,1960,46),(560,2110,54),(610,2140,30),(1100,2060,60),(450,2390,60),(1180,2420,44),(860,2230,40)): stone(c,x,y,w)
c.convert('RGB').save(A+'backgrounds/base.portrait.jpg',quality=93)

# ---- night: the straw comes up to where the board ends, with nests in it
b=op(A+'backgrounds/bonus.portrait.jpg') if not os.path.exists('/tmp/bonus_first.png') else op('/tmp/bonus_first.png')
b.save('/tmp/bonus_first.png'); hay=np.array(b)[2440,900]; straw=tuple(int(v) for v in hay[:3])+(255,)
strip=b.crop((0,2130,W,2400)); UP=330
n=b.copy(); n.paste(b.crop((0,1880,W,2130)).resize((W,250)),(0,1880)); ImageDraw.Draw(n).rectangle((0,2050,W,H),fill=straw); n.paste(strip,(0,2130-UP))
for x,y,w,e in ((210,1985,300,('egg','egg')),(560,2075,250,('golden',)),(1000,2010,250,('egg','golden')),(1290,2140,280,('egg','egg')),(130,2290,260,('golden','egg')),(690,2330,260,('egg','egg'))): nest(n,x,y,w,e)
n.convert('RGB').save(A+'backgrounds/bonus.portrait.jpg',quality=93)

# ---- the Total Win card's sign, on ropes that run up out of the picture
s=P('sign'); s=fit(s,w=1180); r=round(s.height*.27); ropes=s.crop((0,round(s.height*.03),s.width,round(s.height*.13)))
body=s; tall=Image.new('RGBA',(s.width,body.height+ropes.height*17))
for i in range(18): tall.paste(ropes,(0,i*ropes.height))
hang=ropes.height*17; tall.paste(body.crop((0,round(s.height*.03),s.width,s.height)),(0,hang)); tall=tall.crop(tall.getbbox())
wide=tall.resize((1400,tall.height),Image.LANCZOS); wide.save(A+'decor/win-sign.webp',quality=92); print('sign',wide.size,'plank from',(hang+body.height*.33)/wide.height)
