"""Engine's Requested art (Media page, 12 pieces), the stills, from the game's own art: run from the repo root after make-media.py. Writes release/dice-yard/media/."""
import os, random
src=open('games/dice-yard/source/tools/make_art.py').read(); exec(src[:src.index('# ---- scenes')])
M='release/dice-yard/media/'; rnd=random.Random(3)
day=op(R+'scene_cel.png'); night=op(R+'night_cel.png'); dad=tight(op(R+'dad_cel.png')); logo=tight(op(R+'logo.png')); sym=lambda n: fit(Y(n) if os.path.exists(R+f'sym/{n}.png') else tight(op(A+f'symbols/{n}.png')),h=1000)
def save(im,n,q=94): im.convert('RGB').save(M+n+'.jpg',quality=q) if n.endswith(('BG','Tile','Banner')) else im.save(M+n+'.png')
def on(c,im,x,y,w=None,h=None,turn=0): put(c,fit(im,w=w,h=h),x,y,turn)
day.resize((1920,1080),Image.LANCZOS).convert('RGB').save(M+'Store-Background.jpg',quality=94)
c=Image.new('RGBA',(1080,1080)); on(c,dad,540,540,h=1030); c.save(M+'Store-Character.png')
c=Image.new('RGBA',(1920,640)); on(c,logo,960,320,h=620); c.save(M+'Store-Logo.png')
# square tile: him, waist up, before the barn, his name over his feet
c=day.crop((250,0,1690,1440)).resize((1080,1080),Image.LANCZOS); on(c,dad,560,640,h=1200); on(c,logo,540,870,w=640); c.convert('RGB').save(M+'Store-Square.jpg',quality=94)
# banner: the name on the left, him in the middle, two dice on the right
c=day.resize((1920,1080),Image.LANCZOS).crop((0,335,1920,975)); on(c,logo,520,330,h=500); on(c,dad,1210,560,h=1080)
for n,x,y,w,t in (('H1',1590,470,250,-8),('S',1790,520,200,8)): on(c,sym(n),x,y,w=w,turn=t)
c.convert('RGB').save(M+'Store-Banner.jpg',quality=94)
# the options you can buy, 2:1: the picture on the left, its name on the right, on the card's own rays
import json
deck=json.load(open('games/dice-yard/source/deck.json'))
def rays(cols):
    c=Image.new('RGBA',(3840,1920),cols[0]); d=ImageDraw.Draw(c)
    for k in range(0,32,2):
        a,b=[math.tau*(k+e)/32 for e in (0,1)]; d.polygon([(1240,1000)]+[(1240+4600*math.cos(t),1000+4600*math.sin(t)) for t in (a,b)],fill=cols[1])
    for y in range(1100,1920,44):
        for x in range(0,3840,44): r=3+10*(y-1100)/820; d.ellipse((x+(y//44%2)*22-r,y-r,x+(y//44%2)*22+r,y+r),fill=cols[2])
    return c.resize((1920,960),Image.LANCZOS)
PRP=lambda n: tight(op(R+f'prop_cel/{n}.png'))
ART={'1':('Extra-Eggs',[(sym('S'),260,300,300,-12),(sym('S'),980,300,300,12),(sym('S'),620,520,640,0)]),
     '4':('Hen-Stampede',[(PRP('hen2'),210,650,400,-6),(PRP('hen4'),930,670,390,6),(PRP('goldhen'),570,470,740,0)]),
     '5':('Bumper-Crop',[(PRP('x64'),240,240,300,-10),(PRP('x64'),1000,240,300,10),(PRP('coin'),180,740,270,-14),(PRP('coin'),1060,740,270,14),(PRP('cart'),620,520,740,-4)]),
     '7':('Egg-Bonus',[(dad,620,760,880,0)]),
     '8':('Super-Egg-Bonus',[(sym('S'),165,300,260,-12),(sym('S'),1075,300,260,12),(sym('H1'),620,520,640,0)])}
for k,(name,art) in ART.items():
    c=rays(deck[k]['rays'])
    for im,x,y,w,t in art: on(c,im,x,y,w=w,turn=t)
    t=tight(op(A+f'titles/deck-{k}.png')); on(c,t,1500,480,w=700); c.convert('RGB').save(M+f'Store-Buy-{name}.webp',quality=92)
for n,name in (('W','Wild'),('S','Bonus-Egg'),('H1','Rooster'),('H2','Milk-Can'),('H3','Hay-Bale'),('H4','Crate'),('L1','Bull'),('L2','Cow'),('L3','Pig'),('L4','Goat'),('L5','Sheep')):
    c=Image.new('RGBA',(1080,1080)); s=sym(n); s=fit(s,w=1000) if s.width>1000 else s; on(c,s,540,540,w=s.width); c.save(M+f'Store-Symbol-{name}.png')
# the opening and closing pictures of the store films
import sys
if '--film-cards' in sys.argv:
    O=sys.argv[sys.argv.index('--film-cards')+1]+'/'
    c=day.resize((1920,1080),Image.LANCZOS); on(c,logo,675,500,w=960); on(c,dad,1450,607,w=720); c.convert('RGB').save(O+'card.png')
    c=op(A+'backgrounds/base.portrait.jpg').crop((0,0,1440,2560)).resize((1080,1920),Image.LANCZOS); on(c,logo,540,430,w=900); on(c,dad,560,1290,w=800); c.convert('RGB').save(O+'cardv.png')
