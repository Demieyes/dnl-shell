"""Takes the lag out of a filmed character (1 Jan 2027, Dylan: "a ton of lag between animations ... the movements need to feel natural").
  python3 tools/between.py <film.mp4 on a green ground> <out.mp4> [--store <folder>]
Three things made our characters lag, none of them the computer: films that hold each drawing for two frames (12 moves a second next to clips of 24), clips that stand
still before and after the move (up to 1.8 s), and dead stops inside. So: the frame between two drawings is drawn (RIFE v4.6, free, on the processor) in place of a
held one; where it smears (score SMEAR and up) the held one is left out and the move snaps; still ends go; a stop inside lasts half a second at most.
--store writes the in-between frames and their scores only (God of Dice's key_dad.py puts them in by itself).
Needs: pip install rife-ncnn-vulkan-python-tntwise, and models/ of github.com/nihui/rife-ncnn-vulkan (RIFE_MODEL=<...>/rife-v4.6). tools/check-flow.py <game> is the check."""
import sys, os, subprocess, json, numpy as np, cv2
SMEAR, EDGE, BACK, STOP, NEAR = .25, 2.2, 3.0, 12, 1.6
for k_ in ('BACK','NEAR'): globals()[k_]=float(os.environ.get(k_,globals()[k_]))  # a film whose stand or stop drifts a little needs 4 to 5
def film(p):
    w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',p]).decode().strip().split(',')[:2])
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE).stdout,np.uint8).reshape(-1,h,w,3)
def write(p,F,crf='8'):
    h,w=F[0].shape[:2]; o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libx264','-crf',crf,'-pix_fmt','yuv444p',p],stdin=subprocess.PIPE)
    for f in F: o.stdin.write(f.tobytes())
    o.stdin.close(); o.wait()
def between(F):
    from rife_ncnn_vulkan_python.rife_ncnn_vulkan import Rife
    R=Rife(-1,os.environ.get('RIFE_MODEL','/home/claude/rife/nih/models/rife-v4.6'),num_threads=2); lap=lambda a: cv2.boxFilter(np.abs(cv2.Laplacian(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),cv2.CV_32F)),-1,(48,48))
    d=np.array([0]+[np.abs(F[i].astype(np.int16)-F[i-1]).mean() for i in range(1,len(F))]); pk=np.percentile(d,90); M={}; S=[]
    for i in range(1,len(F)-1):
        if d[i]<.35*d[i+1] and d[i+1]>.08*pk:
            A,B=F[i-1],F[i+1]; m=R.process_cv2(A.copy(),B.copy(),.5); ref=np.minimum(lap(A),lap(B)); mv=cv2.boxFilter(np.abs(A.astype(np.float32)-B).mean(2),-1,(48,48)); on=mv>6
            M[i]=m; S.append((i,round(float(d[i+1]),1),round(float(np.percentile(((ref-lap(m))/(ref+4))[on],97)),2) if on.sum()>500 else 0.))
    return M,S
def small(F): return [cv2.GaussianBlur(cv2.resize(f,(192,336),interpolation=cv2.INTER_AREA),(0,0),2).astype(np.float32) for f in F]
def flow(F,M,S):
    bad={i for i,_,s in S if s>=SMEAR}; out=[M.get(i,F[i]) for i in range(len(F)) if i not in bad]; s=small(out); on=(np.abs(s[0]-s[0][2,2]).sum(2)>90).mean(); far=lambda a,b: np.abs(a-b).mean()/on
    a=max(0,next(k for k in range(len(out)) if far(s[k],s[0])>EDGE)-1); b=next(k for k in range(len(out)-1,-1,-1) if far(s[k],s[-1])>BACK)
    end=out[b+1:] if len(out)-b<=8 else out[b+1:b+4]+out[-4:]; body=out[a:b+1]; s=s[a:b+1]; keep=[]; k=0
    while k<len(body):
        e=k
        while e+1<len(body) and far(s[e+1],s[k])<NEAR: e+=1
        keep+=list(range(k,e+1)) if e-k<STOP else list(range(k,k+STOP-4))+list(range(e-3,e+1)); k=e+1
    print(f'{len(F)} frames in, {len(M)} held: {len(M)-len(bad)} drawn between, {len(bad)} left out; still {a/24:.2f} s at the start, {(len(out)-1-b-len(end))/24:.2f} s at the end, {(len(body)-len(keep))/24:.2f} s inside, gone; {len(keep)+len(end)} out',flush=True)
    return [body[i] for i in keep]+end
if __name__=='__main__':
    F=film(sys.argv[1]); M,S=between(F)
    if '--store' in sys.argv:
        o=sys.argv[sys.argv.index('--store')+1]; n=os.path.basename(sys.argv[1])[:-4]; p=o+'/scores.json'; q=json.load(open(p)) if os.path.exists(p) else {}; q[n]=S; json.dump(q,open(p,'w')); write(f'{o}/{n}.mkv',[M[i] for i in sorted(M)])
    else: write(sys.argv[2],flow(F,M,S),'10')
