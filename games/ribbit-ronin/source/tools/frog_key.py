import glob, numpy as np, sys
from PIL import Image
from scipy import ndimage as N
def cut(f):
    a=np.array(Image.open(f).convert('RGB')).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]; mx=np.maximum(np.maximum(r,b),1); m=np.minimum(r,b)-g; q=m/mx
    hard=(q>.62)|((q>.34)&(mx>150)&(r>b*.95))          # the pink wall, its shadow (dark but fully pink) and the glow on it
    soft=hard; L,K=N.label(soft); E=set(np.unique(np.r_[L[0],L[-1],L[:,0],L[:,-1]]))-{0}   # the fire's pink glow: only where it joins the wall, never his tongue
    l,k=N.label(hard); edge=set(np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]))-{0}; sz=N.sum(hard,l,range(k+1))
    bg=np.isin(l,[i for i in range(1,k+1) if i in edge or sz[i]>90])|np.isin(L,list(E))   # holes between arm and body too
    d=N.distance_transform_edt(~bg); rim=d<=3.2
    al=np.where(bg,0,1.0); al=np.where(rim&~bg,np.minimum(1-np.clip((q-.12)/.5,0,1),np.clip(d-.6,0,1)),al)
    sp=np.where(d<7,np.clip(m-6,0,None),0); c=a.copy(); c[...,0]-=sp; c[...,2]-=sp*.85
    l,k=N.label(al>.25); z=N.sum(al>.25,l,range(k+1)); al[np.isin(l,[j for j in range(1,k+1) if z[j]<60])]=0
    x=np.arange(al.shape[1]); al=al*np.clip(np.minimum(x,al.shape[1]-1-x)/34,0,1)   # a slash that leaves the picture thins out, never a straight cut
    al*=np.clip(np.arange(al.shape[0])/24,0,1)[:,None]
    return Image.fromarray(np.dstack([np.clip(c,0,255),al*255]).astype(np.uint8),'RGBA')
