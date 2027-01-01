"""The second hand (1 Jan 2027, after the review's "Poor animations": the same film on every roll): it punches up out of the clouds and bursts open. Cut from
source/film/hand-up.mp4 (MiniMax H3 Max through Layer, first frame art/fistup.png, last art/openup.png) to the same clock as dice/hand.mp4: strike 0.96 s, open 1.06 s,
2.2 s long. Right hand from the palm side: thumb on the right, pads not nails. Run from the repo root."""
import subprocess, random, math, tempfile, numpy as np
from PIL import Image, ImageDraw, ImageFilter
G='games/god-of-dice/'; W,H=1280,720; T=tempfile.mkdtemp()
subprocess.run(['ffmpeg','-v','error','-i',G+'source/film/hand-up.mp4','-vf',f'scale={W*3//2}:-1',T+'/%03d.png'],check=True)
eo=lambda x:1-(1-min(1,max(0,x)))**3
def hand(i,z=1,sx=0,sy=0,py=.40):
    p=Image.open(f'{T}/{i:03d}.png').convert('RGB'); w,h=int(W*z),int(H*z); p=p.resize((w,h),Image.LANCZOS); x=max(0,min(w-W,int((w-W)*.49+sx))); y=max(0,min(h-H,int((h-H)*py+sy))); return p.crop((x,y,x+W,y+H))
def lines(o,cx,cy,k,col=(255,255,255)):
    d=ImageDraw.Draw(o,'RGBA'); R=random.Random(k)
    for _ in range(46):
        a=R.uniform(0,6.283); r0=R.uniform(370,600); w=R.uniform(.004,.016); d.polygon([(cx+r0*math.cos(a),cy+r0*math.sin(a)),(cx+1600*math.cos(a-w),cy+1600*math.sin(a-w)),(cx+1600*math.cos(a+w),cy+1600*math.sin(a+w))],fill=col+(210,))
def ink(i,inv):
    g=np.array(hand(i,1.08).convert('L').filter(ImageFilter.GaussianBlur(1.2))); m=g>118; m=~m if inv else m
    o=Image.fromarray(np.where(m[...,None],np.array((255,255,255)),np.array((24,4,20))).astype(np.uint8)); lines(o,W*.49,H*.4,i,(24,4,20) if inv else (255,255,255)); return o
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','slow','-crf','24','-g','8','-pix_fmt','yuv420p','-movflags','+faststart',G+'assets/dice/hand-up.mp4'],stdin=subprocess.PIPE)
def up(f,t):
    # the punch: the whole picture is thrown up from under the edge in a fifth of a second, with the smear of it
    k=t/.96; R=random.Random(f); s=(5+16*k)*.67; z=1.5-.44*eo(t/.3)+.07*k; o=hand(int(8+k*67),z,R.uniform(-s,s)*2,R.uniform(-s,s),py=.40*eo(t/.26))
    drop=int(H*.62*(1-eo(t/.2)))
    if drop>3:
        a=np.array(o); low=np.array(hand(int(8+k*67),z,py=1))[-drop:]; top=np.zeros_like(a); top[drop:]=a[:H-drop]; sky=np.array(Image.fromarray(a[:60]).resize((W,drop)).filter(ImageFilter.GaussianBlur(18))); top[:drop]=sky; n=min(90,H-drop); m=np.linspace(0,1,n)[:,None,None]; top[drop:drop+n]=(top[drop:drop+n]*m+sky[-1:]*(1-m)).astype(np.uint8); q=Image.fromarray(top)
        o=Image.blend(q,Image.fromarray(np.roll(top,-26,0)),.35)
    return o
for f in range(66):
    t=f/30; R=random.Random(f)
    if t<.96: o=up(f,t)
    elif t<1.06: o=ink(75 if t<1.01 else 77,t<1.01)
    else: u=t-1.06; s=13*(1-min(1,u/.5)); o=hand(min(122,int(77+u*26)),1.03+.12*(1-eo(u/.5)),R.uniform(-s,s),R.uniform(-s,s))
    p.stdin.write(o.tobytes())
p.stdin.close(); p.wait()
