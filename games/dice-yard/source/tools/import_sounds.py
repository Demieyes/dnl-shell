"""Puts the Soundza takes into the game over the stand-ins of make_sounds.py (run that first): trims, levels, timing to the picture.
  python3 games/dice-yard/source/tools/import_sounds.py <folder of the downloaded WAVs> <bonus song: bonusStomp | bonusFunk | bonusFiddle>
The wheel, egg roll, coin stop and pay keep the made ones: they are timed to their own animations."""
import numpy as np, subprocess, sys, re
S,song=sys.argv[1]+'/',sys.argv[2]; O='games/dice-yard/assets/audio/'; SR=44100
def load(n,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',S+n+'.wav','-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
def save(n,x,exts):
    for e in exts: subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac',str(x.shape[1]),'-ar',str(SR),'-i','-',*(['-c:a','libopus','-b:a','128k'] if e=='webm' else ['-c:a','libmp3lame','-b:a','160k']),O+n+'.'+e],input=x.astype(np.float32).tobytes(),check=True)
def fade(x,a=.003,b=.03): i,j=int(a*SR),int(b*SR); x=x.copy(); x[:i]*=np.linspace(0,1,i)[:,None]; x[-j:]*=np.linspace(1,0,j)[:,None]; return x
cut=lambda x,a,b=None: x[int(a*SR):None if b is None else int(b*SR)]
def fx(n,x,peak,exts=('mp3',)): x=fade(x); save(n,np.clip(x/np.abs(x).max()*peak,-1,1),exts)
def mix(*p): n=max(int(t*SR)+len(x) for x,t,_ in p); o=np.zeros((n,1),np.float32); [o.__setitem__(slice(int(t*SR),int(t*SR)+len(x)),o[int(t*SR):int(t*SR)+len(x)]+x*g) for x,t,g in p]; return o
both=('mp3','webm'); thud,hen=load('thud'),load('hen')
c=load('crack'); k=int(np.argmax(np.abs(c[:,0])))/SR; fx('crack',cut(c,max(0,k-.012)),.55,both); print('crack from',round(k,3))
fx('eggland',cut(load('eggland'),.008,.45),.5,both); fx('coins',load('coins'),.45,both); fx('sfx-transition',load('stampede'),.75)
b=load('barrow'); r=cut(b,.12,.6); fx('barrow',mix((fade(r,.04,.08),0,.7),(fade(r,.08,.08),.4,.9),(b,.72,1)),.6,both)
fx('sfx-reelstop',thud,.2); fx('sfx-wildland',mix((thud,0,1),(cut(load('eggland'),.01,.3),.02,.5)),.6); fx('sfx-bonusland',mix((thud,0,.8),(cut(hen,0,.09),.07,.8)),.55); fx('sfx-win',load('stompclap'),.6)
fx('sfx-bonustrigger',load('rooster'),.75); w=load('bigwin'); fx('stinger-bigwin',w,.75); fx('stinger-maxwin',mix((load('rooster'),0,.9),(w,1.9,1)),.8)
for n,o in (('musicA','music-base'),(song,'music-bonus')):
    x=load(n,2); t=subprocess.run(['ffmpeg','-nostats','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','ebur128=framelog=quiet','-f','null','-'],input=x.tobytes(),capture_output=True).stderr.decode(); l=float(re.findall(r'I:\s+(-[\d.]+) LUFS',t)[-1]); x*=10**((-16-l)/20); print(n,l,'-> -16, peak',round(float(np.abs(x).max()),2)); save(o,x,both)
