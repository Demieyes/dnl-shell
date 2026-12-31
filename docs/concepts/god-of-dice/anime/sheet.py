from film import *; from PIL import ImageFilter
o=bg.resize((2400,1350),L); q=Image.new('RGB',(2400,2130),(40,14,38)); q.paste(o,(0,0)); q=Image.blend(q.filter(ImageFilter.GaussianBlur(14)),Image.new('RGB',q.size,(40,12,38)),.74); d=ImageDraw.Draw(q)
lg=Image.open('logo.png'); lg=fit(lg.crop(lg.getbbox()),640,250); q.paste(lg,(80,14),lg)
def row(t,y,Ns,sz,rim):
    d.text((90,y),t,font=F(54),fill='white',anchor='lm',stroke_width=6,stroke_fill=INK); n=len(Ns); g=34; w=(2220-g*(n-1))/n
    for i,(f,l) in enumerate(Ns):
        X=90+i*(w+g); Y=y+46; c=26; P=[(X+c,Y),(X+w,Y),(X+w,Y+sz-c),(X+w-c,Y+sz),(X,Y+sz),(X,Y+c)]; d.polygon(P,fill=(52,18,48)); d.line(P+[P[0],P[1]],fill=rim,width=9,joint='curve'); p=fit(sym[f],w-50,sz-110); q.paste(p,(int(X+w/2-p.width/2),int(Y+22+(sz-110-p.height)/2)),p)
        d.text((X+w/2,Y+sz-44),l,font=F(44),fill='#ffe9c4',anchor='mm',stroke_width=5,stroke_fill=INK)
row('High pays',310,[('H1','Sun God'),('H2','Medusa'),('H3','Cyclops'),('H4','Hermes')],540,(255,176,36)); row('Low pays',960,[('L1','Fire'),('L2','Sea'),('L3','Storm'),('L4','Forest'),('L5','Titan')],450,(224,48,122))
row('Bonus and the multiplier dice',1520,[('S','Bonus')]+[(f'd{i}',str(i)) for i in range(1,7)],500,(245,130,24)); q.save('God-Of-Dice-Anime-Symbols.png'); q.resize((1200,1065)).save('/tmp/a.jpg')
