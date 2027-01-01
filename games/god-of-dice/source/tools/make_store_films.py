"""The three store films, cut from frames of tools/film-game.mjs (dev server on 3001, NO_MONEY=1). Run in the folder that holds the frames:
hb / vb: "Hand of God" 46380 0.2 18 / 17 (1280x720 / 720x1280); bonus: "Olympus Rolls" 47098 3.5 13.2; roll: WAIT_FOR=.roll.on SKIP=4 "Olympus Rolls" 45111 0 10; card.png, cardv.png from make_store_art.py <dir>.
Look at every film: now and then one comes out with a frozen board at its start and the round rushed (the recorder's fault, not the game's): film it again."""
import subprocess, sys
A='/home/claude/demieyes/dnl-shell/games/god-of-dice/assets/audio/'; F=24; X=.3
def build(out,parts,size,crf,sounds=(),music=(),rate='4M'):
    inp=[];fc=[];t=0;st=[]
    for i,(s,a,b) in enumerate(parts):
        d=(b-a)/F; inp+=['-loop','1','-framerate',str(F),'-t',str(d),'-i',s] if s.endswith('.png') else ['-framerate',str(F),'-start_number',str(a),'-t',str(d),'-i',s+'/%04d.png']
        fc.append(f'[{i}:v]scale={size},setsar=1,fps={F},format=yuv420p,settb=1/{F}[v{i}]'); st.append(t); t+=d-X
    total=t+X; last='v0'
    for i in range(1,len(parts)): fc.append(f'[{last}][v{i}]xfade=transition=fade:duration={X}:offset={st[i]:.4f}[x{i}]'); last=f'x{i}'
    k=len(parts); mix=[]
    for m,a,b in music:
        t0=st[a]; d=st[b]+(parts[b][2]-parts[b][1])/F-t0; inp+=['-stream_loop','-1','-t',f'{d:.3f}','-i',A+m]; fc.append(f'[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.25,afade=t=out:st={d-.5:.3f}:d=0.5,volume=0.6,adelay={int(t0*1000)}:all=1[a{k}]'); mix.append(f'[a{k}]'); k+=1
    for s,p,f,v in sounds:
        inp+=['-i',A+s+'.mp3']; fc.append(f'[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={int((st[p]+(f-parts[p][1])/F)*1000)}:all=1[a{k}]'); mix.append(f'[a{k}]'); k+=1
    if mix: fc.append(''.join(mix)+f'amix=inputs={len(mix)}:normalize=0,alimiter=limit=0.85,atrim=0:{total:.3f},afade=t=out:st={total-1.2:.3f}:d=1.2[aud]')
    subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(fc),'-map',f'[{last}]']+(['-map','[aud]','-c:a','aac','-b:a','160k'] if mix else ['-an'])+['-c:v','libx264','-preset','medium','-crf',str(crf),'-maxrate',rate,'-bufsize','10M','-pix_fmt','yuv420p','-r',str(F),'-movflags','+faststart',out],check=True); print(out,round(total,2))
R=int(sys.argv[1]) # the frame of hb and vb where the hand comes down (0.3.1: 151, 0.4.0: 142)
def hand(p,r,dice): return [('power',p,r,.9),('strike',p,r+23,.9),('throw',p,r+36,.9)]+[('dieland',p,f,.8) for f in dice]
H=hand(1,R,[R+62+5*i for i in range(6)])+[('multup',1,R+98,1),('pop',1,75,.7),('pop',1,125,.7),('stinger-bigwin',1,R+137,.9)]
V=[(s,0,f,v) for s,_,f,v in H]
build('God-Of-Dice-Trailer.mp4',[('card.png',0,44),('hb',0,430),('bonus',28,316),('roll',0,236),('card.png',0,64)],'1920:1080',20,H+[('tease',2,28,.8),('sfx-bonustrigger',2,58,.8),('pop',2,226,.7),('grab',2,256,.9)]+hand(3,22,[82,88,95,102,109,118,133])+[('multup',3,141,1),('stinger-bigwin',3,212,.8)],[('music-base.mp3',0,1),('music-bonus.mp3',2,4)],'3400k')
build('God-Of-Dice-Vertical.mp4',[('vb',0,409),('cardv.png',0,52)],'1080:1920',20,V,[('music-base.mp3',0,1)],'3200k')
build('God-Of-Dice-Animated-Thumbnail.mp4',[('hb',28,300)],'1920:1080',21,rate='3500k')
