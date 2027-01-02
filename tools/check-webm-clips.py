#!/usr/bin/env python3
"""Studio rule 28 for characters filmed as see-through clips (assets/character/*.webm): jumps, held pictures, cut-off limbs, and whether each starts and ends in his resting pose.
    python3 tools/check-webm-clips.py <game id>      (check-clips.py is the same for character/film/*.mp4)"""
import glob, json, os, subprocess, sys
import numpy as np
D=f'games/{sys.argv[1]}/assets/character/'; W,H=180,320; bad=0
ZOOM=json.loads(subprocess.run(['node','-e',f"import('./games/{sys.argv[1]}/game.js').then(m=>console.log(JSON.stringify(m.default.character.clipZoom??{{}})))"],capture_output=True,text=True).stdout)
def read(f):
    k=ZOOM.get(os.path.basename(f)[:-5],1)   # (stored closer in, shown this much larger from his feet)
    vf=f'format=rgba,scale={round(W*k/2)*2}:{round(H*k/2)*2}:flags=area'+(f',crop={W}:{H}:(iw-{W})/2:ih-{H}' if k>1 else f',pad={W}:{H}:(ow-iw)/2:oh-ih:black@0' if k<1 else '')
    r=subprocess.run(['ffmpeg','-v','error','-c:v','libvpx-vp9','-i',f,'-vf',vf,'-f','rawvideo','-pix_fmt','rgba','-'],capture_output=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,H,W,4).astype(np.float32); return np.concatenate([a[...,:3]*a[...,3:]/255,a[...,3:]],3)
home=read(D+'idle.webm')[0]; diff=lambda a,b: float(np.abs(a-b).mean())
for f in sorted(glob.glob(D+'*.webm')):
    n=os.path.basename(f)[:-5]; s=read(f); d=np.array([diff(a,b) for a,b in zip(s,s[1:])]); say=[]
    near=np.array([np.median(np.sort(d[max(0,i-4):i+5])[-4:]) for i in range(len(d))]); j=[i for i in range(len(d)) if d[i]>8 and d[i]>2.2*near[i]]
    if j: say.append(f'jumps at pictures {j}')
    t=sum(1 for i in range(1,len(d)-1) if d[i]<.12 and d[i-1]>.9 and d[i+1]>.9)
    if t>3: say.append(f'{t} pictures held twice while he moves')
    side=0 if ZOOM.get(n,1)>1 else max(float((s[...,k,3]>128).sum(1).max()) for k in (0,W-1))*100/H   # (a zoomed clip reaches past this frame by design)
    if side>2: say.append(f'{side:.0f}% of his height runs out at the side')
    a,z=diff(s[0],home),diff(s[-1],home)
    if a>6: say.append(f'starts {a:.1f} away from rest')
    if z>max(4,1.1*d.max() if n=='idle' else 5): say.append(f'ends {z:.1f} away from rest')
    print(f'{n:8s} {len(s):3d} pictures, largest step {d.max():.1f}, middle {np.median(d):.1f}','- '+'; '.join(say) if say else 'ok'); bad+=bool(say)
print('CLIPS','FAIL' if bad else 'PASS'); sys.exit(bool(bad))
