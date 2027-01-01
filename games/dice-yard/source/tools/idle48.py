"""The dice's waiting acts on 48 pictures instead of 36 (13 a second looked choppy), drawn in between by RIFE: python idle48.py <live folder> [out folder]"""
import sys,os,glob,numpy as np,cv2
from PIL import Image
from rife_ncnn_vulkan_python.rife_ncnn_vulkan import Rife
R=Rife(-1,os.environ.get('RIFE_MODEL','/home/claude/rife/nih/models/rife-v4.6'),num_threads=2); N=48; S=232; P=512
src,out=sys.argv[1],sys.argv[2]
def mid(a,b,t):
    if t<.02: return a
    if t>.98: return b
    res=[]
    for g in (0,255):
        q=[]
        for f in (a,b):
            al=f[...,3:].astype(np.float32)/255; c=f[...,:3]*al+g*(1-al); c=cv2.resize(c,(2*S,2*S),interpolation=cv2.INTER_CUBIC).clip(0,255).astype(np.uint8); z=np.full((P,P,3),g,np.uint8); z[24:24+2*S,24:24+2*S]=c; q.append(z)
        res.append(cv2.resize(R.process_cv2(q[0],q[1],float(t))[24:24+2*S,24:24+2*S],(S,S),interpolation=cv2.INTER_AREA).astype(np.float32))
    al=1-((res[1]-res[0]).mean(2)/255).clip(0,1); al[al<.03]=0; c=np.where(al[...,None]>.03,res[0]/np.maximum(al[...,None],.03),0).clip(0,255); return np.dstack([c,al*255]).round().astype(np.uint8)
for p in sorted([f for f in glob.glob(src+'/*2.webp') if os.path.basename(f) not in ('H2.webp','L2.webp')]):
    im=np.asarray(Image.open(p).convert('RGBA')); F=[im[r*S:r*S+S,c*S:c*S+S] for r in range(6) for c in range(6)]; sh=np.zeros((8*S,6*S,4),np.uint8)
    for k in range(N):
        x=k*36/N; i=int(x); sh[k//6*S:k//6*S+S,k%6*S:k%6*S+S]=mid(F[i],F[(i+1)%36],x-i)
    Image.fromarray(sh).save(f'{out}/{os.path.basename(p)}',quality=84,method=6); print(os.path.basename(p),os.path.getsize(p)//1024,'->',os.path.getsize(f'{out}/{os.path.basename(p)}')//1024,'KB',flush=True)
