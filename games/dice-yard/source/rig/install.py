"""Puts the redrawn yard into the game: rigs, symbols, poster, scenes, the board, the buy coin. Run from dadrig after sym/draw/scenes and the two builds."""
import os,shutil,glob,subprocess; from PIL import Image
G='/home/claude/demieyes/dnl-shell/games/dice-yard/assets/'; L='/home/claude/llm2d/subjects/'
os.makedirs(G+'rigs',exist_ok=True)
def rig(src,name,out):
    shutil.copy(f'{src}/{name}.l2db',G+f'rigs/{out}.l2db'); a=open(f'{src}/{name}.atlas').read()
    for p in glob.glob(f'{src}/{name}*.png'):
        b=os.path.basename(p); w=b.replace(name,out,1).replace('.png','.webp'); Image.open(p).save(G+'rigs/'+w,quality=94,alpha_quality=100,method=6); a=a.replace(b,w)
    open(G+f'rigs/{out}.atlas','w').write(a)
for s in 'H1 H2 H3 H4 L1 L2 L3 L4 L5 S W'.split():
    rig(f'{L}yard/out/{s}',s.lower(),s); i=Image.open(f'sympng/{s}/_all.png').convert('RGBa'); k=3; i.crop((20*k,16*k,588*k,584*k)).resize((512,512),Image.LANCZOS).convert('RGBA').save(G+f'symbols/{s}.png')
rig(L+'dad/out/rig','dad','dad')
# his standing picture, in the same window as the rig's (game.character.rig.frame)
p=Image.open('/tmp/dadp/00000.png').convert('RGBA'); p.save(G+'character/poster.png')
for n in ('base','bonus','base.portrait','bonus.portrait'): Image.open(f'sc/{n}.png').convert('RGB').save(G+f'backgrounds/{n}.jpg',quality=94)
Image.open('sc/backing.png').convert('RGB').save(G+'frame/backing.png')
import math
def coin():
    r=''.join(f'<path d="M0,0 L{400*math.cos(a):.0f},{400*math.sin(a):.0f} L{400*math.cos(a+.2244):.0f},{400*math.sin(a+.2244):.0f}Z" fill="#ffb347"/>' for a in [i*.4488 for i in range(14)])
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-256 -256 512 512" width="512" height="512"><circle r="248" fill="#17100d"/><circle r="234" fill="#ffc83c"/><path d="M-165,165 A234,234 0 0 0 234,0 L204,0 A204,204 0 0 1 -144,144Z" fill="#e2960c"/><circle r="200" fill="#17100d"/><clipPath id="c"><circle r="188"/></clipPath><g clip-path="url(#c)"><rect x="-200" y="-200" width="400" height="400" fill="#ff8f22"/>{r}</g></svg>'
open('sc/coin.svg','w').write(coin())
