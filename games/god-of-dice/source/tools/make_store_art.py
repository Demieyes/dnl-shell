"""Engine's Requested art (Media page) and the two tiles, from the game's own art. Run from the repo root after tools/make-media.py (it lifts the tile backgrounds). Writes release/god-of-dice/media/."""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as N
S='games/god-of-dice/source/art/'; A='games/god-of-dice/assets/'; M='release/god-of-dice/media/'; L=Image.LANCZOS
op=lambda p: Image.open(p).convert('RGBA'); tight=lambda i: i.crop(i.getbbox())
def on(c,im,x,y,w=None,h=None,turn=0):
    k=w/im.width if w else h/im.height; q=im.resize((round(im.width*k),round(im.height*k)),L)
    if turn: q=q.rotate(turn,Image.BICUBIC,expand=True)
    o=Image.new('RGBA',c.size); o.paste(q,(round(x-q.width/2),round(y-q.height/2))); c.alpha_composite(o)
def paper(f):
    """his drawing off its white paper: white that reaches the edge, or a closed gap of pure paper of some size, goes"""
    a=np.array(op(f)); w=(a[...,:3].min(2)>244); lab,_=N.label(w); edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bg=np.isin(lab,list(edge|{lab[200,700],lab[335,335]}-{0})); # (two gaps: behind his collar, inside his elbow)
    al=N.gaussian_filter(1-N.binary_dilation(bg,iterations=1).astype(float),.7); a[...,3]=(np.clip(al*1.25-.12,0,1)*255).astype('u1'); return tight(Image.fromarray(a))
hero=tight(op(S+'store-hero.png')); body=paper(S+'char_white.png'); logo=tight(op(S+'logo.png')); day=op(S+'scene.png'); tall=op(S+'tall.png'); sym=lambda n: tight(op(A+f'symbols/{n}.png'))
# the tiles: his throw on the 3:4 one, and on the wide one (in the editor, enlarge until he meets the bottom edge)
c=Image.new('RGBA',(1200,1600)); k=1160/hero.width; h=round(hero.height*k); c.paste(hero.resize((1160,h),L),(20,1600-h)); c.save(M+'GodofDice-Tile-FG.png')
t=Image.open(M+'GodofDice-Tile-BG.jpg').convert('RGBA'); t.alpha_composite(c)
c=Image.new('RGBA',(1920,1080)); on(c,hero,960,575,h=1010); c.save(M+'GodofDice-Wide-FG.png')
w=Image.open(M+'GodofDice-Wide-BG.jpg').convert('RGBA'); w.alpha_composite(c); o=Image.new('RGB',(1840,720)); o.paste(w.convert('RGB').resize((1280,720)),(0,0)); o.paste(t.convert('RGB').resize((540,720)),(1300,0)); o.save(M+'preview-only.jpg',quality=88)
# requested art
day.resize((1920,1080),L).convert('RGB').save(M+'Store-Background.jpg',quality=94)
c=Image.new('RGBA',(1080,1080)); on(c,body,540,540,h=1040); c.save(M+'Store-Character.png')
c=Image.new('RGBA',(1920,640)); on(c,logo,960,320,h=600); c.save(M+'Store-Logo.png')
c=day.crop((500,0,1940,1440)).resize((1080,1080),L); on(c,hero,540,562,h=1040); on(c,logo,540,945,w=520); c.convert('RGB').save(M+'Store-Square.jpg',quality=94)
c=day.resize((1920,1080),L).crop((0,150,1920,790)); on(c,hero,1370,505,h=990); on(c,logo,520,320,h=520); c.convert('RGB').save(M+'Store-Banner.jpg',quality=94)
# what can be bought, 2:1: the menu card's own painting, its name on the right
C=op(S+'cards.png')
for n,(x,y),name in (('1',(0,0),'Divine-Favor'),('4',(1,0),'Hand-of-God'),('7',(0,1),'Olympus-Rolls'),('8',(1,1),'Wrath-of-Dice')):
    q=C.crop((x*1024+4,y*1024+4,x*1024+1020,y*1024+1020)); a=np.array(q.resize((1160,1160),L).crop((0,40,1160,1000))); b=np.array(op(S+('scene' if n in '17' else 'night')+'.png').resize((2100,1181),L).crop((90,110,2010,1070))).astype(float)
    b[...,:3]*=.55; f=np.clip((1160-np.arange(1920))/300,0,1); f=f*f*(3-2*f); full=np.zeros((960,1920,4)); full[:,:1160]=a; o=b*(1-f[None,:,None])+full*f[None,:,None]; o[...,3]=255; o=Image.fromarray(o.astype('u1'))
    on(o,tight(op(A+f'titles/deck-{n}.png')),1450,480,w=780); o.convert('RGB').save(M+f'Store-Buy-{name}.webp',quality=93)
for n,name in (('S','Bonus'),('H1','Sun-God'),('H2','Medusa'),('H3','Cyclops'),('H4','Hermes'),('L1','A'),('L2','K'),('L3','Q'),('L4','J'),('L5','10')):
    s=sym(n); c=Image.new('RGBA',(1080,1080)); k=min(980/s.width,980/s.height); on(c,s,540,540,w=s.width*k); c.save(M+f'Store-Symbol-{name}.png')
# the films' opening and closing pictures
if len(sys.argv)>1:
    O=sys.argv[1]+'/'; c=day.resize((1920,1080),L); on(c,hero,1400,620,h=1080); on(c,logo,560,500,w=980); c.convert('RGB').save(O+'card.png')
    c=tall.resize((1080,1920),L); on(c,hero,540,1260,w=1060); on(c,logo,540,340,w=940); c.convert('RGB').save(O+'cardv.png')
