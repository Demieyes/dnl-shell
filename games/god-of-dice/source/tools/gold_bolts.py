"""The painted lightning in his gold (1 Jan 2027, Dylan: "It should be epic looking and match the Yellow"): the pink bolts in the bonus sky, on the cards, on the
INSANE WIN title and in the hand's film. A bolt is a thin bright pink line: its core is found against the picture around it, and it and its glow are laid on a gold ramp.
  python3 games/god-of-dice/source/tools/gold_bolts.py <in> <out> [core contrast] [glow reach] [x0,y0,x1,y1 as parts] [brightness]      pictures and mp4 films; run on the pink originals (git: 486b44b)"""
import sys, subprocess, numpy as np, cv2
RAMP=np.float32([[14,4,22],[20,40,110],[6,110,225],[20,178,255],[90,225,255],[205,250,255],[255,255,255]])   # BGR, dark to white hot
def gold(im,cut,reach,box=(0,0,1,1),lift=1.12):
    f=im[...,:3].astype(np.float32); B,G,R=f[...,0],f[...,1],f[...,2]; k=im.shape[1]/1600 if im.shape[1]>500 else .5
    lum=.3*R+.45*G+.25*B; near=cv2.GaussianBlur(lum,(0,0),9*k); pink=(B>G+14)&(B>120)&(R>130)&(B>R*.62)
    if im.shape[2]==4: pink&=im[...,3]>60
    core=((lum-near>cut)&pink).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(core,np.ones((3,3),np.uint8)))
    keep=np.zeros(n,bool)
    for i in range(1,n): keep[i]=max(st[i][2],st[i][3])>18*k and st[i][4]<.5*st[i][2]*st[i][3]+40
    c=keep[lab].astype(np.float32)
    d=cv2.distanceTransform((c<.5).astype(np.uint8),cv2.DIST_L2,5); w=np.clip(1-(d-2*k)/(reach*k),0,1)**1.2
    w*=np.clip((B-G+4)/22,0,1)                                    # what is gold or flesh already stays
    H,W=lum.shape; m=np.zeros((H,W),np.float32); m[int(box[1]*H):int(box[3]*H)+1,int(box[0]*W):int(box[2]*W)+1]=1; w*=m
    t=np.clip(np.maximum(lum*lift,(R+B)/2*.8*lift/1.12)/255,0,1)**.9*(len(RAMP)-1); i=np.minimum(t.astype(int),len(RAMP)-2); q=(t-i)[...,None]; g=RAMP[i]*(1-q)+RAMP[i+1]*q
    out=im.copy(); out[...,:3]=(f*(1-w[...,None])+g*w[...,None]).clip(0,255); return out
if __name__=='__main__':
    a,b=sys.argv[1:3]; cut=float(sys.argv[3]) if len(sys.argv)>3 else 26; reach=float(sys.argv[4]) if len(sys.argv)>4 else 26; box=tuple(map(float,sys.argv[5].split(','))) if len(sys.argv)>5 else (0,0,1,1); lift=float(sys.argv[6]) if len(sys.argv)>6 else 1.12
    if a.endswith('.mp4'):
        c=cv2.VideoCapture(a); W,H,fps=int(c.get(3)),int(c.get(4)),c.get(5)
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-preset','slow','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',b],stdin=subprocess.PIPE)
        while True:
            ok,f=c.read()
            if not ok: break
            p.stdin.write(gold(f,cut,reach,box,lift).tobytes())
        p.stdin.close(); p.wait()
    else: cv2.imwrite(b,gold(cv2.imread(a,cv2.IMREAD_UNCHANGED),cut,reach,box,lift),[cv2.IMWRITE_JPEG_QUALITY,92] if b.endswith('.jpg') else [])
