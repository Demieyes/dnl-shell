#!/usr/bin/env python3
"""Two pops between poses, eased with his own clean drawings: he dips out of the first pose and springs up (or settles) into the next. Same length, free.
(DNL studio rule 28, "no jump inside a clip"; RIFE broke the egg and the arms on both, 1 Jan 2027.)   python3 tools/ease-pops.py <dice-yard/tease|god-of-dice/bigwin|god-of-dice/tease>
Run once on a freshly made clip; tools/check-webm-clips.py is the check."""
import subprocess, sys, numpy as np, cv2
from PIL import Image
key=sys.argv[1]; g=key.split('/')[0]; D=f'games/{g}/assets/character/'
# clip, size, still size, {picture: (drawing used, height from his feet, width, lean of his top in parts of the width)}
name,W,H,small,EASE=dict([('dice-yard/tease',('tease',768,1344,(366,640),{2:(2,.985,1.008,.004),3:(3,.945,1.02,.022),4:(4,1.05,.985,-.03),5:(5,1.018,.995,-.01)})),
 # (the egg smeared to a yellow comet and the hen to a brown one: 2 Jan 2027, found in the store films)
 ('dice-yard/win',('win',768,1344,(366,640),{35:(34,.91,1.02,0),36:(40,1.13,.95,0),37:(40,1.04,.985,0),38:(40,.97,1.012,0),71:(70,.91,1.02,0),72:(74,1.13,.95,0),73:(74,1.03,.985,0),
   80:(77,1,1,0),81:(76,1,1,0),82:(75,1,1,0),83:(74,1,1,0),88:(85,1,1,0),89:(76,1,1,0),90:(75,1,1,0),91:(92,1,1,0)})),
 ('dice-yard/bigwin',('bigwin',768,1344,(366,640),{9:(8,.95,1.02,0),10:(11,.86,1.06,0),13:(16,.95,1.01,0),14:(16,.98,1,0),38:(37,1.02,.90,0),42:(-41,1,1,0),44:(45,1.06,.86,0),93:(92,.95,1.02,0),94:(96,1.10,.96,0),95:(96,1.03,.985,0)})),
 ('god-of-dice/bigwin',('bigwin',864,1512,(432,756),{16:(16,.985,1.01,0),17:(17,.945,1.03,0),18:(20,.80,1.07,-.01),19:(20,.93,1.02,-.004),20:(20,1.025,.99,0),21:(21,1.01,.996,0)})),
 ('god-of-dice/tease',('tease',864,1512,(432,756),{12:(12,.985,1.005,0),13:(13,.93,1.03,0),14:(14,1.10,.93,0),15:(15,1.03,.98,0),16:(16,.985,1.01,0),99:(99,1.02,.99,0),100:(100,1.08,.96,0),101:(101,.90,1.05,0),102:(102,.97,1.015,0),103:(103,1.012,.994,0)}))])[key]
W,H=map(int,subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height','-of','csv=p=0',D+name+'.webm'],capture_output=True,text=True).stdout.strip().split(',')[:2]); small=Image.open(D+name+'.webp').size
r=subprocess.run(['ffmpeg','-v','error','-c:v','libvpx-vp9','-i',D+name+'.webm','-f','rawvideo','-pix_fmt','bgra','-'],capture_output=True).stdout
F=np.frombuffer(r,np.uint8).reshape(-1,H,W,4).copy()
def pre(f): f=f.astype(np.float32); f[...,:3]*=f[...,3:]/255; return f
def clean(f):   # specks in the air: thin or half-clear bits that do not touch him, and small loose ones
    a=f[...,3]; n,lab,st,_=cv2.connectedComponentsWithStats((a>90).astype(np.uint8)); keep=np.zeros(a.shape,np.uint8)
    for k in range(1,n):
        if st[k][4]>900: keep[lab==k]=1
    f=f.copy(); f[cv2.dilate(keep,np.ones((5,5),np.uint8))==0]=0; return f
if key.endswith('bigwin'): F=np.stack([clean(f) for f in F])
S=F.copy()
foot=int(np.nonzero((S[0][...,3]>128).any(1))[0].max()); cx=float(np.nonzero((S[0][foot-60:foot,:,3]>128).any(0))[0].mean())
for i,(j,sy,sx,lean) in EASE.items():
    if j<0: m=S[-j]; x=np.nonzero((m[...,3]>128).any(0))[0]; w=cv2.warpAffine(pre(m),np.float32([[-1,0,x.min()+x.max()],[0,1,0]]),(W,H)); a=w[...,3:]/255; S[i]=np.dstack([np.where(a>.004,w[...,:3]/np.maximum(a,.004),0),w[...,3]]).clip(0,255).astype(np.uint8); j=i   # (the same turn seen mirrored)
    M=np.float32([[sx,-lean*W/foot,cx-sx*cx+lean*W],[0,sy,foot-sy*foot]]); q=cv2.warpAffine(pre(S[j]),M,(W,H),flags=cv2.INTER_CUBIC).clip(0,255); a=q[...,3:]/255
    F[i]=np.dstack([np.where(a>.004,q[...,:3]/np.maximum(a,.004),0),q[...,3]]).clip(0,255).astype(np.uint8)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','17','-deadline','good','-cpu-used','4','-row-mt','1','-auto-alt-ref','0',*(['-g','24'] if key=='god-of-dice/tease' else []),'-an',D+name+'.webm'],stdin=subprocess.PIPE)
for f in F: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
w=[Image.fromarray(cv2.cvtColor(cv2.resize(f,small,interpolation=cv2.INTER_AREA),cv2.COLOR_BGRA2RGBA)) for f in F[::2]]
w[0].save(D+name+'.webp',save_all=True,append_images=w[1:],duration=83,loop=0,quality=72,method=3)
