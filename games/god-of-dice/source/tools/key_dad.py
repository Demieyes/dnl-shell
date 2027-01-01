"""His clips, cut out of their green films (source/film/<name>.mp4, MiniMax H3 Max 768p through Layer) onto one canvas, 864 x 1512.
Clips filmed from art/dad_room.png (he is 80% as tall there, room for a raised arm) are drawn 1.25x, so he never changes size.
  python3 games/god-of-dice/source/tools/key_dad.py [name...]"""
import subprocess, sys, numpy as np, cv2, os
from PIL import Image
G='games/god-of-dice/'; W,H=768,1344; OW,OH=864,1512; WANT=None; ROOM={'boom','bigwin','dance','bonus','throw','whirl','tease'}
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
    n,lab,st,_=cv2.connectedComponentsWithStats((a>.12).astype(np.uint8)); big=1+int(np.argmax(st[1:,4])) if n>1 else 0
    for k in range(1,n): # (speed lines drawn on the green left thin dark threads in the air)
        if k!=big and (st[k][4]<700 or a[lab==k].mean()<.6): a[lab==k]=0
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
# ON EVERY FRAME (1 Jan 2027, Dylan: "a ton of lag between animations"): ten of his films hold each drawing for two frames, 12 moves a second against the
# 24 of his rest clip, and stand still for up to 1.8 s before and after the move. tools/between.py draws the frame between two drawings (RIFE, free) in
# place of the held one; where that one smears (score .25 and up) the held frame is left out, so the move snaps. The still ends go.
# SIX CLIPS, LIKE GOAT'S (1 Jan 2027, Dylan: "still bad and lagging with after affects ... the same amount of animations as GOAT"): idle, win, bigwin, bonus,
# letdown, tease. His rest is now two quiet films one after the other (the coat blowing, then a toss of the dice; both start and end in his rest pose):
# 2 of movement a frame, as Goat's, where the old rest had 6.9. The throw and the whirl at every spin were blurred in the films themselves: gone.
# HIS REST AND HIS TEASE (1 Jan 2027, later: "he has no idle animation, he should have like a cool breathing animation ... bouncing up and down like getting ready
# for a fight. No tease animation either?"). His tease is a power-up in a low stance with the coat blown up round him (tease.mp4, MiniMax H3 Max from dad_room.png;
# the old lean-in is tease-lean.mp4). A filmed bounce was "to much, and the necklace chain is break off from the logo", so his bounce is put on his two quiet films
# here (bob): his knees give and spring back BEATS times, DROP of his height deep, his feet stay, his chest fills, the head and the floating dice follow a moment late.
# (the tease has a key frame every second: the game goes back from 3.5 s to 2.0 s in it for as long as the tease lasts, character.teaseHold)
# BLUR: drawings the film itself smeared; the move snaps over them. SIX: what is made when no name is given.
import json
SIX=['idle','win','bigwin','bonus','letdown','tease']; REST=[('idle-calm',0,88),('idle2',1,108)]; BEATS,DROP=10,.030; BLUR={'bigwin':(18,19),'bonus':(18,19),'tease':(14,15,104,105)}
SCORE=json.load(open(G+'source/between/scores.json')); SMEAR=.25; EDGE=2.2
def flow(name,F,idx):
    mid={i:s for i,_,s in SCORE.get(name,[])}; out=[]; M={}
    if mid:
        cap=cv2.VideoCapture(f'{G}source/between/{name}.mkv'); order=sorted(mid)
        for i in order: ok,m=cap.read(); assert ok; M[i]=m
    for i in idx:
        if i in BLUR.get(name,()): continue
        if i not in mid: out.append(F[i])
        elif mid[i]<SMEAR: out.append(M[i])
    if name=='idle' or name in ('throw','whirl'): return out
    # still = the picture (blurred, so film grain does not count) has not left his first pose yet, or is back in his last one
    small=[cv2.GaussianBlur(cv2.resize(f,(192,336),interpolation=cv2.INTER_AREA),(0,0),2).astype(np.float32) for f in out]; on=(np.abs(small[0]-np.float32([0,240,0])).sum(2)>90).mean()
    if '--all' in sys.argv: print(name,'d1',' '.join(f'{np.abs(f-small[-1]).mean()/on:.1f}' for f in small[-46:]),'d0',' '.join(f'{np.abs(f-small[0]).mean()/on:.1f}' for f in small[:14]))
    far=lambda p: np.array([np.abs(f-p).mean()/on for f in small]); d0,d1=far(small[0]),far(small[-1]); a=next(k for k in range(len(out)) if d0[k]>EDGE); b=next(k for k in range(len(out)-1,-1,-1) if d1[k]>4.2)
    # he stands as good as still from b on, then settles the last hair over the last few frames: the stand goes, the settling stays
    end=out[b+1:] if len(out)-b<=8 else out[b+1:b+4]+out[-4:]; a=max(0,a-1)
    print(name,'start',round(a/24,2),'end',round((len(out)-1-b-len(end))/24,2),'s cut',flush=True)
    return out[a:b+1]+end
YY,XX=np.mgrid[0:OH,0:OW].astype(np.float32)
def bob(q,t):
    # every row of him drops by what his knees give; the higher the row, the later it follows
    v=YY/OH; late=np.clip((.56-v)/.56,0,1)*.11+np.clip((v-.45)/.2,0,1)*np.clip((.66-v)/.1,0,1)*.05
    ph=(t*BEATS-late)%1; down=np.where(ph<.58,(1-np.cos(np.pi*ph/.58))/2,(1+np.cos(np.pi*(ph-.58)/.42))/2)   # gives slowly, springs back quicker
    on=min(1,t*BEATS/.6,(1-t)*BEATS/.6); down=down*on
    legs=np.clip((.955-v)/.42,0,1); dy=DROP*OH*down*legs**.9                      # nothing at his shoes, all of it from the hips up
    bend=np.maximum(0,np.sin(np.pi*np.clip((v-.56)/.38,0,1)))**1.4*down; mid=OW*.455; side=np.tanh((XX-mid)/(OW*.07)); dx=bend*side*OW*.016   # the knees go out
    air=np.exp(-((v-.29)/.1)**2)*down; dx=dx+air*(XX-OW*.47)*.016*(1)              # and the chest fills as he drops
    return cv2.remap(q,XX-dx.astype(np.float32),YY-dy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT).clip(0,255)
def run(name):
    global WANT
    rd=subprocess.run(['ffmpeg','-v','error','-i',f'{G}source/film/{name}.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE).stdout
    if name=='idle': rd=b''.join(subprocess.run(['ffmpeg','-v','error','-i',f'{G}source/film/{n}.mp4','-vf',f'trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE).stdout for n,a,b in REST)
    F=np.frombuffer(rd,np.uint8).reshape(-1,H,W,3); idx=(lambda n:list(range(n))) if name=='idle' else None; idx=(idx or KEEP.get(name,lambda n:list(range(n))))(len(F))
    F=flow(name,F,idx); idx=range(len(F))
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{OW}x{OH}','-r','24','-i','-','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','23' if name=='idle' else '26','-deadline','good','-cpu-used','4','-row-mt','1','-auto-alt-ref','0',*(['-g','24'] if name=='tease' else []),'-an',f'{G}assets/character/{name}.webm'],stdin=subprocess.PIPE)
    k=1.25 if name in ROOM else 1; small=[]
    for j,i in enumerate(idx):
        o=key(F[i]); M_=np.float32([[k,0,(OW-W*k)/2],[0,k,OH-H*k]])
        q=cv2.warpAffine(o,M_,(OW,OH),flags=cv2.INTER_CUBIC).clip(0,255)
        if name=='idle': q=bob(q,j/len(idx))
        if name=='whirl': # his coat flares past the canvas: it runs out there too
            e=np.ones(OW,np.float32); e[-40:]=np.linspace(1,0,40)**.8; e[:40]=np.linspace(0,1,40)**.8; q=q*e[None,:,None]
        if WANT is None: WANT=fine(q.astype(np.float32))
        q=crisp(q,WANT); al=q[...,3:]/255
        q=np.dstack([np.where(al>.004,q[...,:3]/np.maximum(al,.004),0),q[...,3]]).clip(0,255).astype(np.uint8); wr.stdin.write(q.tobytes())
        if j==0 and name=='idle': Image.fromarray(cv2.cvtColor(q,cv2.COLOR_BGRA2RGBA)).save(G+'assets/character/poster.png')
        if j%2==0: small.append(Image.fromarray(cv2.cvtColor(cv2.resize(q,(OW//2,OH//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGRA2RGBA)))
    wr.stdin.close(); wr.wait(); small[0].save(f'{G}assets/character/{name}.webp',save_all=True,append_images=small[1:],duration=83,loop=0,quality=72,method=2)
    ms=round(len(idx)/24*1000); print(name,len(idx),ms,'edge',flush=True); return ms
if '--ends' in sys.argv:
    for n in SCORE:
        rd=subprocess.run(['ffmpeg','-v','error','-i',f'{G}source/film/{n}.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE).stdout; F=np.frombuffer(rd,np.uint8).reshape(-1,H,W,3); print(len(flow(n,F,KEEP.get(n,lambda n:list(range(n)))(len(F)))))
    sys.exit()
names=['idle']+[n for n in sys.argv[1:] if n!='idle'] if sys.argv[1:] else SIX
L={n:run(n) for n in names}; print('clipLengths',L)
