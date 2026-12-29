"""WILD and BONUS on their symbols, spaced by each letter's real width."""
import sys; sys.path.insert(0,'/home/claude/demieyes/dnl-shell/tools'); from letters import letters,GOLD,ICE,FONT; from PIL import Image,ImageFont
def word(t,cx,cy,size,tones,arc=0,track=1.08,**k):
    f=ImageFont.truetype(FONT,size); w=[f.getlength(c)*track for c in t]; x=cx-sum(w)/2; g=[]
    for c,a in zip(t,w): m=x+a/2; d=(m-cx)/100; g.append((c,m,cy+arc*d*d,-d*arc*.5,1)); x+=a
    return letters(g,size,tones,**k)
for n,p in (('W',word('WILD',256,384,138,ICE,deep=14,bevel=6,ink=7)),('S',word('BONUS',256,352,104,GOLD,arc=4,deep=12,bevel=5,ink=6))):
    i=Image.open(f'/home/claude/dy/symraw/{n}.png').convert('RGBA'); i.alpha_composite(p); i.save(f'/home/claude/dy/sym/{n}.png')
