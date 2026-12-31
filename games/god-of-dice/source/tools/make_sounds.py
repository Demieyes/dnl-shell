"""The roll's effects, levelled against each other: silence cut off the front, a loudness of their own, a short fade at the end. From the repo root."""
import subprocess, numpy as np
G='games/god-of-dice/'; SR=44100
for n,peak in dict(power=.55,strike=.9,throw=.6,dieland=.85,multup=.8,tease=.6,pop=.4,grab=.7).items():
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{G}source/audio/{n}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy(); m=np.abs(x).max(1); a=int(np.argmax(m>m.max()*.04)); b=len(m)-int(np.argmax(m[::-1]>m.max()*.01)); x=x[a:b]*peak/m.max(); f=min(len(x)//3,int(.05*SR)); x[-f:]*=np.linspace(1,0,f)[:,None]
    for e,c in (('mp3',['-c:a','libmp3lame','-b:a','128k']),('webm',['-c:a','libopus','-b:a','96k'])): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',*c,f'{G}assets/audio/{n}.{e}'],input=x.astype(np.float32).tobytes(),check=True)
    print(n,round(len(x)/SR,2),'s, first cut',round(a/SR,3))
