from PIL import Image; import numpy as np, json
from scipy import ndimage as N
a=np.array(Image.open('digits.png').convert('RGBA')); m=a[...,3]>40; lab,n=N.label(m); S=N.find_objects(lab)
o=[(s,i+1) for i,s in enumerate(S) if (lab[s]==i+1).sum()>300]; print(len(o))
H=m.shape[0]; rows=[[],[],[]]
for s,i in o: rows[min(2,int((s[0].start+s[0].stop)/2/H*3))].append((s,i))
for r,names in zip(rows,['01234','56789','x+$.,']):
    r.sort(key=lambda q:q[0][1].start); print(len(r)); y0=min(s[0].start for s,_ in r); y1=max(s[0].stop for s,_ in r)
    for (s,i),c in zip(r,names):
        q=a[y0:y1,s[1]].copy(); q[...,3]=np.where(lab[y0:y1,s[1]]==i,q[...,3],0); Image.fromarray(q).save('sym/n_%s.png'%{'.':'dot',',':'comma','$':'usd','+':'plus'}.get(c,c)); print(c,q.shape)
