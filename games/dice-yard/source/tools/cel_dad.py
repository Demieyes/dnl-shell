"""Dice Dad's clips in the dice's crisp tones, free: python3 cel_dad.py <folder with the clips as they were> [clip ...]
Every frame loses its green specks, the smeared turns get their edge and ink back (cel.clean), then cel.light shades him. Same frames, same size, same lengths."""
import subprocess, sys, glob, os, numpy as np, cv2
from PIL import Image
from cel import light, clean
src=sys.argv[1]; A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/character/')
# frames the video model turned to mush: the clean pose beside them is held instead
HOLD={}  # (done on the film now: recut_smears.py)
names=sys.argv[2:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(src+'/*.webm'))
def crisp(im):
    im=cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); a=cv2.erode((im[...,3]>200).astype(np.uint8),np.ones((5,5)))>0; x=cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32); return np.percentile(np.hypot(cv2.Sobel(x,5,1,0),cv2.Sobel(x,5,0,1))[a],96)
for n in names:
    w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f'{src}/{n}.webm']).decode().strip().split(',')[:2])
    rd=subprocess.Popen(['ffmpeg','-v','error','-c:v','libvpx-vp9','-i',f'{src}/{n}.webm','-f','rawvideo','-pix_fmt','bgra','-'],stdout=subprocess.PIPE)
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','30','-deadline','good','-cpu-used','4','-row-mt','1','-auto-alt-ref','0','-an',A+n+'.webm'],stdin=subprocess.PIPE)
    small=[]; i=0; ref=None; soft=0; swap=HOLD.get(n,{}); raw=[]
    while True:
        b=rd.stdout.read(w*h*4)
        if len(b)<w*h*4: break
        raw.append(b)
    for b in [raw[swap.get(q,q)] for q in range(len(raw))]:
        f=np.frombuffer(b,np.uint8).reshape(h,w,4); c=crisp(f); ref=ref or c; s=c<.80*ref; soft+=s
        o=light(clean(f,s),r=h/26*(1344/h if w==912 and 0 else 1)); wr.stdin.write(o.tobytes())
        if i==0 and n=='idle': cv2.imwrite(A+'poster.png',o)
        if i%2==0: small.append(Image.fromarray(cv2.cvtColor(cv2.resize(o,(366,640),interpolation=cv2.INTER_AREA),cv2.COLOR_BGRA2RGBA)))
        i+=1
    wr.stdin.close(); wr.wait(); small[0].save(A+n+'.webp',save_all=True,append_images=small[1:],duration=83,loop=0,quality=72,method=3); print(n,i,'frames,',soft,'re-inked',os.path.getsize(A+n+'.webm')//1024,'KB',flush=True)
