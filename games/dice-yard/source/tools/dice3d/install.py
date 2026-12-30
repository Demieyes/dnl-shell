"""Puts the rendered dice (dice_anim.py's out folder) into the game: python3 install.py <out folder>, from the repo root."""
import sys, os
from PIL import Image
O=sys.argv[1]+'/'; A='games/dice-yard/assets/symbols/'; S='games/dice-yard/source/art/sym/'
IDS=dict(rooster='H1',milk='H2',hay='H3',crate='H4',bull='L1',cow='L2',pig='L3',goat='L4',sheep='L5',wild='W',bonus='S')
for n,i in IDS.items():
    p=Image.open(O+n+'.png'); p.save(A+i+'.png',optimize=True)
    for k,e in (('win',''),('idle','2')):
        w=Image.open(O+f'{n}_{k}.png'); z=256 if k=='win' else 232; al=w.getchannel('A')
        for f in range(36):
            x,y=f%6*z,f//6*z; c=al.crop((x,y,x+z,y+z)); b=[c.crop(q).getextrema()[1] for q in ((0,0,z,1),(0,z-1,z,z),(0,0,1,z),(z-1,0,z,z))]
            if max(b)>60: print(i,k,'frame',f,'touches its edge (top bottom left right)',b)
        w.save(A+f'live/{i}{e}.webp',quality=86,method=6)
print('in the game')
