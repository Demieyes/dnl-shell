from PIL import Image,ImageDraw,ImageFont,ImageFilter; import random
T='/home/claude/demieyes/dnl-shell/games/cauldron-queen/source/fonts/TitanOne.ttf'; F=lambda s: ImageFont.truetype(T,s); INK=(20,10,14)
R=lambda n: (lambda p:p.crop(p.getbbox()))(Image.open(f'out/{n}.png').convert('RGBA'))
fit=lambda p,w,h: (lambda k:p.resize((int(p.width*k),int(p.height*k)),Image.LANCZOS))(min(w/p.width,h/p.height))
ch=Image.open('/mnt/user-data/uploads/2ce176a1-image.png').convert('RGBA'); ch.putalpha(ch.getchannel('A').point(lambda v:0 if v<60 else v)); ch=ch.crop(ch.getbbox())
def put(o,p,cx,cy): o.paste(p,(int(cx-p.width/2),int(cy-p.height/2)),p)
def txt(o,s,xy,size,fill='#ffd23a',low='#ff9a16',sw=9,anchor='mm'):
    l=Image.new('L',o.size); d=ImageDraw.Draw(l); d.text(xy,s,font=F(size),fill=255,anchor=anchor); q=ImageDraw.Draw(o); q.text((xy[0],xy[1]+size*.05),s,font=F(size),fill=INK,anchor=anchor,stroke_width=sw,stroke_fill=INK); q.text(xy,s,font=F(size),fill=INK,anchor=anchor,stroke_width=sw,stroke_fill=INK)
    b=l.getbbox(); m2=Image.new('L',o.size); m2.paste(l.crop((0,int((b[1]+b[3])/2),o.width,o.height)),(0,int((b[1]+b[3])/2))); o.paste(Image.new('RGB',o.size,fill),(0,0),l); o.paste(Image.new('RGB',o.size,low),(0,0),m2)
def board(o,bx,by,c,gap=0):
    d=ImageDraw.Draw(o); W,H=c*6,c*5; e=44
    d.rounded_rectangle((bx-e-6,by-e-6,bx+W+e+6,by+H+e+6),30,fill=INK); d.rounded_rectangle((bx-e,by-e,bx+W+e,by+H+e),26,fill=(255,184,38)); d.rounded_rectangle((bx-e,by+H+e-20,bx+W+e,by+H+e),12,fill=(204,116,20)); d.rounded_rectangle((bx-e+8,by-e+8,bx+W+e-8,by-e+15),4,fill=(255,232,140))
    # a key pattern of dice corners along the rail
    for x in range(int(bx-8),int(bx+W+8),44):
        for y in (by-e+16,by+H+14): d.line([(x,y+16),(x,y),(x+26,y),(x+26,y+12),(x+11,y+12)],fill=(150,72,14),width=5)
    for y in range(int(by+30),int(by+H-20),44):
        for x in (bx-e+15,bx+W+14): d.line([(x,y+26),(x,y),(x+16,y),(x+16,y+17),(x+8,y+17)],fill=(150,72,14),width=5)
    d.rounded_rectangle((bx-9,by-9,bx+W+9,by+H+9),16,fill=INK); d.rounded_rectangle((bx-3,by-3,bx+W+3,by+H+3),12,fill=(64,22,52))
    for x in range(6):
        if x%2: d.rectangle((bx+x*c,by,bx+x*c+c,by+H),fill=(74,28,60))
    for x,y in ((-1,-1),(1,-1),(-1,1),(1,1)):
        q=fit(R('d6'),1,1) if 0 else None; cx,cy=bx+W/2+x*(W/2+e/2),by+H/2+y*(H/2+e/2); d.rounded_rectangle((cx-34,cy-34,cx+34,cy+34),14,fill=INK); d.rounded_rectangle((cx-28,cy-28,cx+28,cy+28),10,fill=(255,238,214)); d.rectangle((cx+18,cy-20,cx+27,cy+22),fill=(214,178,170)); [d.ellipse((cx+a-6,cy+b-6,cx+a+6,cy+b+6),fill=INK) for a,b in ((-13,-13),(9,9),(-2,-2))]
def scene():
    o=Image.open('scene.png').convert('RGB').resize((1920,1080),Image.LANCZOS); return o
S=['sun','medusa','cyclops','hermes','fire','water','storm','nature','stone']; W=[2,3,3,4,6,6,6,6,6]; random.seed(11)
o=scene(); bx,by,c=330,170,152; board(o,bx,by,c); imgs={n:fit(R(n),c*.90,c*.90) for n in S+['wild']}
g=[[random.choices(S,W)[0] for _ in range(6)] for _ in range(5)]; g[0][1]='wild'; g[4][3]='wild'
win=[(0,0),(1,2),(1,4),(2,0),(2,5),(3,1),(3,3),(4,2),(4,5)]
for r in range(5):
    for k in range(6):
        if (r,k) in win: g[r][k]='storm'
        elif g[r][k]=='storm': g[r][k]='water'
        put(o,imgs[g[r][k]],bx+(k+.5)*c,by+(r+.5)*c)
plain=o.copy()
def rest(o,bar):
    p=fit(ch,760,1040); o.paste(p,(1920-p.width+40,1080-p.height+18),p); d=ImageDraw.Draw(o)
    txt(o,'GOD OF',(142,70),54,'#ffffff','#ffd9b0',10); txt(o,'DICE',(142,146),98,'#ffd23a','#ff9a16',12)
    d.rounded_rectangle((330,986,1242,1062),20,fill=INK); d.rounded_rectangle((336,992,1236,1056),16,fill=(64,22,52)); 
    for x,a,b in ((440,'BALANCE','$5,000.00'),(780,'WIN',bar),(1130,'BET','$1.00')): d.text((x,1010),a,font=F(20),fill='#e0b9a8',anchor='mm'); d.text((x,1037),b,font=F(27),fill='#ffd23a' if a=='WIN' else 'white',anchor='mm')
    for y,a,b,f in ((420,'BUY','BONUS',(245,138,18)),(590,'SUPER','BONUS',(176,27,88))): d.rounded_rectangle((52,y-62,250,y+66),26,fill=INK); d.rounded_rectangle((59,y-55,243,y+57),20,fill=f); d.text((151,y-20),a,font=F(38),fill='white',anchor='mm',stroke_width=4,stroke_fill=INK); d.text((151,y+22),b,font=F(38),fill='white',anchor='mm',stroke_width=4,stroke_fill=INK)
rest(plain,'$0.00'); plain.save('God-Of-Dice-Board.png')
# the roll
o=Image.blend(o,Image.new('RGB',o.size,(30,8,28)),.0); v=Image.new('L',o.size); ImageDraw.Draw(v).rounded_rectangle((bx-3,by-3,bx+c*6+3,by+c*5+3),12,fill=150); o.paste((26,8,26),(0,0),v)
for r,k in win: put(o,fit(R('storm'),c*1.02,c*1.02),bx+(k+.5)*c,by+(r+.5)*c)
rest(o,'$2.00'); h=fit(R('hand'),900,640); h=h.rotate(-8,expand=True,resample=Image.BICUBIC); put(o,h,790,215)
for n,x,y,a in (('d2',600,640,9),('d5',985,650,-8)): p=fit(R(n),300,300).rotate(a,expand=True,resample=Image.BICUBIC); put(o,p,x,y)
txt(o,'25x',(790,868),190,'#ffffff','#ffd23a',16); o.save('God-Of-Dice-Roll.png')
# the sheet
o=scene().resize((2400,1350)).crop((0,0,2400,1350)); q=Image.new('RGB',(2400,2060),(58,20,48)); q.paste(o,(0,0)); q=Image.blend(q.filter(ImageFilter.GaussianBlur(14)),Image.new('RGB',q.size,(48,16,40)),.72); d=ImageDraw.Draw(q)
txt(q,'GOD OF DICE',(90,120),130,'#ffd23a','#ff9a16',12,'lm'); d.text((2310,122),'Symbols, first look',font=F(60),fill='white',anchor='rm',stroke_width=5,stroke_fill=INK)
def row(t,y,N,sz,rim):
    d.text((90,y),t,font=F(54),fill='white',anchor='lm',stroke_width=5,stroke_fill=INK); n=len(N); g=34; w=(2220-g*(n-1))/n
    for i,(f,l) in enumerate(N): X=90+i*(w+g); Y=y+46; d.rounded_rectangle((X,Y,X+w,Y+sz),40,fill=(70,26,56),outline=rim,width=9); put(q,fit(R(f),w-44,sz-104),X+w/2,Y+22+(sz-104)/2); d.text((X+w/2,Y+sz-42),l,font=F(42),fill='#ffe9c4',anchor='mm',stroke_width=4,stroke_fill=INK)
row('High pays',260,[('sun','Sun God'),('medusa','Medusa'),('cyclops','Cyclops'),('hermes','Hermes')],520,(255,184,38)); row('Low pays',890,[('fire','Fire'),('water','Sea'),('storm','Storm'),('nature','Forest'),('stone','Titan')],440,(168,92,110)); row('Specials',1440,[('wild','Bonus'),('d2','Rolls a 2'),('d5','Rolls a 5'),('hand','Hand of God')],520,(245,138,18))
q.save('God-Of-Dice-Symbols.png')
