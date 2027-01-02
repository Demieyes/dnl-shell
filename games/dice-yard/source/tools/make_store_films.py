"""The three store films (trailer, vertical clip, animated thumbnail), cut from frames of tools/film-game.mjs. Run in the folder that holds the frames (jobs.sh below)."""
# frames:
#   WAIT_FOR=.cart node $T crop "Bumper Crop" 26531 0 19 0 0 1280 720 
#   node $T st "Hen Stampede" 32527 1 12.5 0 0 1280 720 
#   SKIP=4 WAIT_FOR=.coin.rolling node $T pay "Super Egg Bonus" 47606 0 13 0 0 1280 720 
#   WAIT_FOR=.cart node $T vert "Bumper Crop" 26531 0 17 0 0 720 1280 720 1280 
#   node $T bonus "Super Egg Bonus" 47606 0.5 24.5 0 0 1280 720 
import subprocess
A='../demieyes/dnl-shell/games/dice-yard/assets/audio/';F=24;X=0.3
def build(out,parts,size,crf,sounds=None,music=None,rate='6M'):
    # parts: (folder or picture, first, last frame) ; sounds: (file, part, frame in the footage, volume)
    inp=[];fc=[];t=0;starts=[];n=0
    for i,(s,a,b) in enumerate(parts):
        d=(b-a)/F
        inp+=(['-loop','1','-framerate',str(F),'-t',str(d),'-i',s] if s.endswith('.png') else ['-framerate',str(F),'-start_number',str(a),'-t',str(d),'-i',s+'/%04d.png'])
        fc.append(f'[{i}:v]scale={size},setsar=1,fps={F},format=yuv420p,settb=1/{F}[v{i}]'); starts.append(t); t+=d-X
    total=t+X; last='v0'
    for i in range(1,len(parts)): fc.append(f'[{last}][v{i}]xfade=transition=fade:duration={X}:offset={starts[i]:.4f}[x{i}]'); last=f'x{i}'
    k=len(parts); mix=[]
    if music:
        for m,a,b in music:
            t0=starts[a]; t1=starts[b]+(parts[b][2]-parts[b][1])/F; d=t1-t0
            inp+=['-stream_loop','-1','-t',f'{d:.3f}','-i',A+m]; fc.append(f'[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.25,afade=t=out:st={d-0.5:.3f}:d=0.5,volume=0.7,adelay={int(t0*1000)}:all=1[a{k}]'); mix.append(f'[a{k}]'); k+=1
        for s,p,f,v in sounds:
            at=starts[p]+(f-parts[p][1])/F; inp+=['-i',A+s]; fc.append(f'[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={int(at*1000)}:all=1[a{k}]'); mix.append(f'[a{k}]'); k+=1
        fc.append(''.join(mix)+f'amix=inputs={len(mix)}:normalize=0,alimiter=limit=0.85,atrim=0:{total:.3f},afade=t=out:st={total-1.2:.3f}:d=1.2[aud]')
    cmd=['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(fc),'-map',f'[{last}]']+(['-map','[aud]','-c:a','aac','-b:a','160k'] if music else ['-an'])+['-c:v','libx264','-preset','medium','-crf',str(crf),'-maxrate',rate,'-bufsize','12M','-pix_fmt','yuv420p','-r',str(F),'-movflags','+faststart',out]
    subprocess.run(cmd,check=True); print(out,round(total,2),[round(s,2) for s in starts])
B='music-base.mp3';N='music-bonus.mp3'
build('Dice-Yard-Trailer-V20.mp4',[('../film5/card.png',0,44),('st',36,252),('bonus',60,236),('bonus',300,560),('pay',60,308),('crop',0,440),('../film/card.png',0,64)],'1920:1080',19,
  [('stinger-bigwin.mp3',1,178,.8),('sfx-bonustrigger.mp3',2,142,.8),('sfx-transition.mp3',2,212,.8),('barrow.mp3',3,300,.8),('stinger-bigwin.mp3',4,252,.8),('barrow.mp3',5,0,.9),('stinger-bigwin.mp3',5,224,.9)],[(B,0,1),(N,2,4),(B,5,6)],'3400k')
build('Dice-Yard-Vertical-V20.mp4',[('vert',0,408),('../film5/cardv.png',0,52)],'1080:1920',19,[('barrow.mp3',0,0,.9),('stinger-bigwin.mp3',0,332,.9)],[(B,0,1)],'4M')
build('Dice-Yard-Animated-Thumbnail-V20.mp4',[('st',36,244)],'1920:1080',19,rate='5M')
