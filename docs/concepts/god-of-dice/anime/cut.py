from PIL import Image; import numpy as np, os
from scipy import ndimage as N
os.makedirs('sym',exist_ok=True)
def cut(f,cols,rows,names):
    im=Image.open(f).convert('RGBA'); a=np.array(im); m=a[...,3]>40; H,W=m.shape
    lab,n=N.label(N.binary_dilation(m,iterations=10)); idx={}
    for i,s in enumerate(N.find_objects(lab),1):
        k=(lab[s]==i)&m[s]
        if k.sum()<2500: continue
        cy=(s[0].start+s[0].stop)/2; cx=(s[1].start+s[1].stop)/2
        idx.setdefault(int(cy/H*rows)*cols+int(cx/W*cols),[]).append(i)
    for j,nm in enumerate(names):
        q=a.copy(); q[...,3]=np.where(np.isin(lab,idx[j]),q[...,3],0); q[...,3][q[...,3]<12]=0
        p=Image.fromarray(q); p=p.crop(p.getbbox()); p.save(f'sym/{nm}.png'); print(nm,p.size,len(idx[j]))
cut('highs.png',2,2,['H1','H2','H3','H4']); cut('lows.png',3,2,['L1','L2','L3','L4','L5','S']); cut('amber.png',3,2,['d1','d2','d3','d4','d5','d6'])
