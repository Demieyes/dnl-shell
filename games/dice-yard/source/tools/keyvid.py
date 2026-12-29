import subprocess,sys,numpy as np,cv2,os
from PIL import Image
W,H=768,1344; name=sys.argv[1]; A='/home/claude/demieyes/dnl-shell/games/dice-yard/assets/character/'; os.makedirs(A,exist_ok=True)
rd=subprocess.Popen(['ffmpeg','-v','error','-i',f'clips/{name}.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','30','-deadline','good','-cpu-used','4','-row-mt','1','-auto-alt-ref','0','-an',A+name+'.webm'],stdin=subprocess.PIPE)
small=[]; k3=np.ones((3,3),np.uint8); i=0; edge=0
while True:
    b=rd.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32); B,G,R=f[...,0],f[...,1],f[...,2]
    ex=G-np.maximum(R,B)                                   # how much greener than anything else
    a=1-np.clip((ex-40)/150,0,1)
    near=cv2.dilate((ex>120).astype(np.uint8),np.ones((9,9),np.uint8))>0
    a[~near]=1
    m=a.astype(np.float32); core=(m>.9).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats((m>.15).astype(np.uint8))
    for k in range(1,n):
        if st[k][4]<60: m[lab==k]=0
        # a loose feather or straw that touches the picture's edge would be sliced by it: left out
        elif st[k][4]<9000 and (st[k][0]<4 or st[k][1]<4 or st[k][0]+st[k][2]>W-4): m[lab==k]=0  # (hero- clips: the cards and the max win)
    lim=np.maximum(R,B); Gn=np.where(near,np.minimum(G,lim+4),G)
    out=np.dstack([B,Gn,R]); e=near&(m>0)&(m<1)
    # un-mix the green left in half-clear pixels: they are ink
    for c in range(3): ch=out[...,c]; ch[e]=ch[e]*m[e]
    o=np.dstack([out*m[...,None],m*255]).clip(0,255).astype(np.float32)
    k_={'anticipate':.92,'dance':.92}.get(name,1)
    if k_!=1: o=cv2.warpAffine(o,np.float32([[k_,0,W*(1-k_)/2],[0,k_,H*(1-k_)]]),(W,H),flags=cv2.INTER_AREA)
    al=o[...,3:]/255; o=np.dstack([np.where(al>.004,o[...,:3]/np.maximum(al,.004),0),o[...,3]]).clip(0,255).astype(np.uint8); wr.stdin.write(o.tobytes())
    edge=max(edge,(m[:, :2]>.5).sum(),(m[:, -2:]>.5).sum(),(m[:2]>.5).sum())
    if i==0 and name=='idle': cv2.imwrite(A+'poster.png',o)
    if i%2==0: small.append(Image.fromarray(cv2.cvtColor(cv2.resize(o,(366,640),interpolation=cv2.INTER_AREA),cv2.COLOR_BGRA2RGBA)))
    i+=1
wr.stdin.close(); wr.wait(); small[0].save(A+name+'.webp',save_all=True,append_images=small[1:],duration=83,loop=0,quality=72,method=3); print(name,i,'edge',edge,os.path.getsize(A+name+'.webm')//1024,'KB',os.path.getsize(A+name+'.webp')//1024,'KB')
