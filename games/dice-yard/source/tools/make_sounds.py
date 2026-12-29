"""Dice Yard's stand-in effects, made from scratch here (noise, thumps, clacks; no chimes, no twang). To be replaced by picked sounds:
the Soundza takes made for the game are listed in source/SOUNDS.md. Run from the repo root."""
import numpy as np, subprocess
SR=44100; O='games/dice-yard/assets/audio/'; R=np.random.default_rng(3)
def z(s): return np.zeros(int(s*SR))
def add(a,b,at,g=1):
    i=int(at*SR); n=min(len(b),len(a)-i)
    if n>0: a[i:i+n]+=b[:n]*g
    return a
def lp(x,f): 
    X=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(q/f)**4),len(x))
def hp(x,f): return x-lp(x,f)
def noise(s): return R.standard_normal(int(s*SR))
def env(n,d,a=.002): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def thump(f=70,d=.09,s=.4,drop=2.2): t=np.arange(int(s*SR))/SR; ph=2*np.pi*np.cumsum(f*(1+drop*np.exp(-t/.018)))/SR; return np.sin(ph)*env(len(t),d)
def wood(f=420,d=.022,s=.16): t=np.arange(int(s*SR))/SR; return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.31*t)+.35*np.sin(2*np.pi*f*3.9*t))*env(len(t),d)*.5+lp(noise(s),3500)*env(len(t),.006)*.5
def clap(s=.2): x=hp(lp(noise(s),4500),700); e=sum(env(len(x),.006 if k<3 else .045)*0+np.where(np.arange(len(x))>int(k*.011*SR),np.exp(-(np.arange(len(x))/SR-k*.011)/(.005 if k<3 else .04)),0) for k in range(4)); return x*e*.5
def straw(s=.18): x=hp(lp(noise(s),6500),1600); g=lp(np.abs(noise(s)),60); return x*g*env(len(x),.05,.01)*.8
def stomp(): return add(add(z(.45),thump(62,.1),0,1),lp(noise(.1),900)*env(int(.1*SR),.02),0,.5)
def cluck(f=520,s=.11,up=1.5):
    t=np.arange(int(s*SR))/SR; p=f*(1+(up-1)*np.sin(np.pi*np.minimum(1,t/s))); ph=2*np.pi*np.cumsum(p)/SR; x=sum(np.sin(k*ph)/k**.8 for k in range(1,9)); return lp(x*(1+.5*np.sin(2*np.pi*62*t)),3200)*np.sin(np.pi*t/s)**.7*.3
def out(name,x,peak,web=True):
    x=x-x.mean(); n=min(len(x),int(.012*SR)); x[-n:]*=np.linspace(1,0,n); x=(np.tanh(x/np.abs(x).max()*1.3)/np.tanh(1.3)*peak).astype(np.float32)
    for e,c in (('mp3',['libmp3lame','-b:a','128k']),)+((('webm',['libopus','-b:a','96k']),) if web else ()): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-c:a',*c,O+name+'.'+e],input=x.tobytes(),check=True)
out('sfx-reelstop',add(add(z(.2),wood(300,.02),0),thump(90,.04,.15),0,.5),.22,False)
out('sfx-click',wood(700,.012,.08),.3,False); out('sfx-confirm',add(add(z(.3),wood(420),0),wood(560),.07),.45,False)
w=z(.75); [add(w,stomp(),t,g) for t,g in ((0,1),(.24,.9))]; [add(w,clap(),t,.8) for t in (.12,.36)]; out('sfx-win',w,.6,False)
b=add(add(z(.5),thump(95,.09),0),straw(.3),.01,.7); add(b,cluck(560),.09,.7); out('sfx-bonusland',b,.55,False)
out('sfx-wildland',add(add(z(.5),stomp(),0),straw(.3),.02,.7),.6,False)
t=z(1.9); [add(t,stomp(),k*.15*(1-.03*k),.5+.05*k) for k in range(10)]; [add(t,clap(),.075+k*.15*(1-.03*k),.3+.05*k) for k in range(10)]; add(t,stomp(),1.36,1.6); add(t,cluck(480,.3,1.9),1.4,1.2); out('sfx-bonustrigger',t,.75,False)
def herd(s,seed):
    r=np.random.default_rng(seed); x=z(s); 
    for k in range(int(s*34)): u=r.uniform(0,s-.1); g=np.sin(np.pi*u/s)**1.3; add(x,thump(r.uniform(80,130),.03,.12),u,.5*g); add(x,straw(.12),u,.6*g)
    for k in range(int(s*8)): u=r.uniform(.05,s-.3); g=np.sin(np.pi*u/s); add(x,cluck(r.uniform(430,760),r.uniform(.07,.2),r.uniform(1.3,1.9)),u,.95*g)
    return x
out('sfx-transition',herd(2.3,1),.7,False)
def big(s,end):
    x=z(s); k=0; u=0
    while u<end: add(x,stomp(),u,1); add(x,clap(),u+.18,.9); add(x,wood(260+40*(k%4)),u+.27,.5); u+=.36; k+=1
    [add(x,stomp(),end+j*.1,.7+.15*j) for j in range(5)]; add(x,stomp(),end+.55,1.7); add(x,clap(),end+.55,1.4); add(x,cluck(500,.42,2.1),end+.66,1.2); return x
out('stinger-bigwin',big(3.4,2.1),.75,False); out('stinger-maxwin',big(5.2,3.9),.8,False)
out('eggland',add(add(z(.35),thump(105,.05,.2),0),straw(.2),.005,.9),.45)
c=z(.3); [add(c,hp(noise(.02),1800)*env(int(.02*SR),.003),u,g) for u,g in ((0,1),(.021,.7),(.037,.9),(.07,.5))]; add(c,wood(900,.008,.06),0,.7); add(c,thump(150,.03,.12),.01,.5); out('crack',c,.5)
r=z(.9); [add(r,straw(.12),u,.6) for u in np.linspace(0,.7,9)]; [add(r,thump(75,.03,.1),u,.35) for u in np.linspace(0,.72,12)]; out('roll',r,.25)
out('extra',add(add(add(z(.6),stomp(),0),clap(),.13),stomp(),.26,1.2),.6)
# the wheel's pegs, timed to its own turn (cubic-bezier .2 .55 .12 1 over 2.75 s, from .42 s)
wh=z(3.4); u=np.linspace(0,1,4000); bx=3*(1-u)**2*u*.2+3*(1-u)*u**2*.12+u**3; by=3*(1-u)**2*u*.55+3*(1-u)*u**2*1+u**3; add(wh,stomp(),.12,.6)
for k in range(1,41): add(wh,wood(330+(k%2)*40,.02),.42+2.75*np.interp(k/41,by,bx),.45+.4*k/41)
add(wh,stomp(),3.2,.8); out('wheel',wh,.55)
co=z(1.4); [add(co,wood(R.uniform(500,950),.01,.07),u,.3+.4*R.random()) for u in np.sort(R.uniform(0,1.2,34))]; out('coins',co,.42)
out('coinstop',add(add(z(.2),wood(620,.018),0),thump(140,.03,.12),0,.6),.4); out('coinpay',add(add(z(.35),stomp(),0,.9),clap(),.02,.55),.5)
ba=z(2.0); [add(ba,thump(70+R.uniform(-12,12),.03,.1),u,.5) for u in np.arange(0,1.3,.045)]; [add(ba,straw(.12),u,.5) for u in np.arange(0,1.3,.07)]; [add(ba,cluck(1150,.09,1.15),u,.22) for u in np.arange(.1,1.2,.22)]; sk=hp(lp(noise(.4),3800),900)*np.sin(np.pi*np.linspace(0,1,int(.4*SR))); add(ba,sk,1.05,.5); add(ba,stomp(),1.48,1.5); add(ba,wood(260,.04,.25),1.48,1.2); out('barrow',ba,.6)
an=z(3.0); [add(an,stomp(),q,.35+.12*q) for q in np.arange(0,2.9,.3)]; [add(an,wood(300),q+.15,.25) for q in np.arange(0,2.8,.3)]; out('tease',an,.4)
