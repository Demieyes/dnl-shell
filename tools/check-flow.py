"""Does he lag?   python3 tools/check-flow.py <game>   (1 Jan 2027, Dylan: "a ton of lag between animations")
Every character clip, as the game shows it:
  held   how many pictures of a move only repeat the one before: a film that holds each drawing for two frames moves 12 times a second and looks like a slow computer. 20% at most.
  start, end   how long he stands still before and after the move: 0.5 s and 0.7 s at most (God of Dice's win stood still for 1.8 s).
tools/between.py mends all three, free."""
import subprocess,glob,os,sys,numpy as np
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad=0
for p in sorted(glob.glob(f'{root}/games/{sys.argv[1]}/assets/character/*.webm')):
    a,b=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().split(',')[:2]); h=round(216*b/a/2)*2
    f=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-c:v','libvpx-vp9','-i',p,'-vf',f'scale=216:{h}:flags=area','-pix_fmt','rgba','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout,np.uint8).reshape(-1,h,216,4).astype(np.float32)
    al=f[...,3:]/255; f=f[...,:3]*al+90*(1-al); k=al.mean(); d=np.array([np.abs(f[i]-f[i-1]).mean()/k for i in range(1,len(f))]); pk=np.percentile(d,90)
    mv=[i for i in range(1,len(d)-1) if max(d[i-1:i+2])>pk*.25]; held=100*sum(d[i]<.25*max(d[i-1],d[i+1]) for i in mv)/max(1,len(mv))
    s=np.array([d[max(0,i-1):i+1].max() for i in range(len(d))])<max(.35,pk*.12); st=next((i for i,x in enumerate(s) if not x),len(s))/24; en=next((i for i,x in enumerate(s[::-1]) if not x),len(s))/24
    w=held>20 or st>.5 or en>.7; bad+=w; print(f"{'FAIL' if w else 'ok  '} {os.path.basename(p)[:-5]:16s} {len(f)/24:4.1f} s  held {held:3.0f}%  still {st:4.2f} s before, {en:4.2f} s after")
print('FLOW','FAIL' if bad else 'PASS'); sys.exit(bool(bad))
