"""His clips, cut out of their green films (source/film/<name>.mp4, MiniMax H3 Max 768p through Layer) onto one canvas, 864 x 1512.
Clips filmed from art/dad_room.png (he is 80% as tall there, room for a raised arm) are drawn 1.25x, so he never changes size.
  python3 games/god-of-dice/source/tools/key_dad.py [name...]"""
import subprocess, sys, numpy as np, cv2, os
from PIL import Image
G='games/god-of-dice/'; W,H=768,1344; OW,OH=864,1512; WANT=None; ROOM={'boom','bigwin','dance','bonus','throw','whirl'}
# frames kept: the arm goes up twice as fast (the board waits for it)
KEEP={'throw':lambda n:list(range(10,48,2))+list(range(48,62))+list(range(62,94,2))+[94],'whirl':lambda n:list(range(6,30,2))+list(range(30,50))+list(range(50,86,2))+[86],'boom':lambda n:list(range(0,28,2))+list(range(28,n)),'idle':lambda n:list(range(0,116)),'grab':lambda n:list(range(0,12,3))+list(range(12,58)),'idle3':lambda n:list(range(0,46)),'idle4':lambda n:list(range(0,56))}
# his straps blow past the film's right edge: there they run out to a point of nothing instead of a straight cut
RUNOUT=np.ones((H,W),np.float32); RUNOUT[:,-34:]=np.linspace(1,0,34)**.8
os.makedirs(G+'assets/character',exist_ok=True)
def key(f):
    f=f.astype(np.float32); B,Gr,R=f[...,0],f[...,1],f[...,2]; lim=np.maximum(R,B); ex=Gr-lim
    a=1-np.clip((ex-30)/130,0,1); a[ex<30]=1
    n,lab,st,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8))
    for k in range(1,n):
        if st[k][4]<140: a[lab==k]=0
    # white or yellow streaks over the green are half green themselves: they go
    pale=((ex>14)&(B+R>170)&(a>.12)).astype(np.uint8); body=cv2.morphologyEx((a>.95).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); near=cv2.dilate(body,np.ones((5,5),np.uint8))>0; a[(pale>0)&~near]=0
    edge=cv2.dilate((ex>90).astype(np.uint8),np.ones((7,7),np.uint8))>0; Gn=np.where(edge,np.minimum(Gr,lim+2),Gr); o=np.dstack([B,Gn,R]); m=a[...,None]; e=(a<1)&(a>0); o[e]*=np.minimum(1,a[e])[:,None]; a=a*RUNOUT; m=a[...,None]
    return np.dstack([o*m,a*255]).clip(0,255)      # premultiplied
def fine(im):
    a=im[...,3]>128; g=im[...,:3].mean(2); l=np.abs(cv2.Laplacian(g,cv2.CV_32F)); return float(l[a].mean())
def crisp(im,want):
    # the film goes soft wherever he moves: each frame is sharpened until its lines are as fine as the first one's
    im=im.astype(np.float32); d=im-cv2.GaussianBlur(im,(0,0),1.3); best=im
    for k in (0,.3,.6,.9,1.2,1.5):
        best=np.clip(im+d*k,0,255); best[...,3]=im[...,3]; best[...,:3]=np.minimum(best[...,:3],best[...,3:])
        if fine(best)>=want: break
    return best
def run(name):
    global WANT
    rd=subprocess.run(['ffmpeg','-v','error','-i',f'{G}source/film/{name}.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE).stdout
    F=np.frombuffer(rd,np.uint8).reshape(-1,H,W,3); idx=KEEP.get(name,lambda n:list(range(n)))(len(F))
    if name=='idle': idx=idx[:-1]
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{OW}x{OH}','-r','24','-i','-','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','23' if name=='idle' else '26','-deadline','good','-cpu-used','4','-row-mt','1','-auto-alt-ref','0','-an',f'{G}assets/character/{name}.webm'],stdin=subprocess.PIPE)
    k=1.25 if name in ROOM else 1; small=[]
    for j,i in enumerate(idx):
        o=key(F[i]); q=cv2.warpAffine(o,np.float32([[k,0,(OW-W*k)/2],[0,k,OH-H*k]]),(OW,OH),flags=cv2.INTER_CUBIC).clip(0,255)
        if name=='whirl': # his coat flares past the canvas: it runs out there too
            e=np.ones(OW,np.float32); e[-40:]=np.linspace(1,0,40)**.8; e[:40]=np.linspace(0,1,40)**.8; q=q*e[None,:,None]
        if WANT is None: WANT=fine(q.astype(np.float32))
        q=crisp(q,WANT); al=q[...,3:]/255
        q=np.dstack([np.where(al>.004,q[...,:3]/np.maximum(al,.004),0),q[...,3]]).clip(0,255).astype(np.uint8); wr.stdin.write(q.tobytes())
        if j==0 and name=='idle': Image.fromarray(cv2.cvtColor(q,cv2.COLOR_BGRA2RGBA)).save(G+'assets/character/poster.png')
        if j%2==0: small.append(Image.fromarray(cv2.cvtColor(cv2.resize(q,(OW//2,OH//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGRA2RGBA)))
    wr.stdin.close(); wr.wait(); small[0].save(f'{G}assets/character/{name}.webp',save_all=True,append_images=small[1:],duration=83,loop=0,quality=72,method=2)
    ms=round(len(idx)/24*1000); print(name,len(idx),ms,'edge',flush=True); return ms
names=['idle']+[n for n in sys.argv[1:] if n!='idle'] if sys.argv[1:] else ['idle']+[f[:-4] for f in sorted(os.listdir(G+'source/film')) if f.endswith('.mp4') and f not in('hand.mp4','idle-calm.mp4','idle.mp4')]
L={n:run(n) for n in names}; print('clipLengths',L)
