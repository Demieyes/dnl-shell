"""The god's hand, cut from its film (source/film/hand.mp4, MiniMax H3 Max through Layer, first frame art/fs2.png, last art/openA.png).
Frames 45-69 power up, two ink frames, 75-103 the hand opens and throws, with the camera's push and shake baked in. Run from the repo root.
The grip is right in every frame (thumb across the front of the index and middle fingers), and the open hand shows its palm: every fingertip
its pad, no nail, the thumb up and out (DiceDad's game, Dylan, 31 Dec 2026: "thumb facing the wrong way on release"). Keep both in any new take."""
import subprocess, random, math, tempfile, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
G='games/god-of-dice/'; W,H=1280,720; T=tempfile.mkdtemp()
subprocess.run(['ffmpeg','-v','error','-y','-i',G+'source/film/hand.mp4','-vf',f'scale={W}:{H}',T+'/%03d.png'],check=True)
eo=lambda x:1-(1-min(1,max(0,x)))**3
def hand(i,z=1,sx=0,sy=0):
    p=Image.open(f'{T}/{i:03d}.png').convert('RGB'); w,h=int(W*z),int(H*z); p=p.resize((w,h),Image.BICUBIC); x=int((w-W)*.46+sx); y=int((h-H)*.55+sy); x=max(0,min(w-W,x)); y=max(0,min(h-H,y)); return p.crop((x,y,x+W,y+H))
def lines(o,cx,cy,k,col=(255,255,255)):
    d=ImageDraw.Draw(o,'RGBA'); R=random.Random(k)
    for _ in range(46):
        a=R.uniform(0,6.283); r0=R.uniform(370,600); w=R.uniform(.004,.016); d.polygon([(cx+r0*math.cos(a),cy+r0*math.sin(a)),(cx+1600*math.cos(a-w),cy+1600*math.sin(a-w)),(cx+1600*math.cos(a+w),cy+1600*math.sin(a+w))],fill=col+(210,))
def ink(i,inv):
    g=np.array(hand(i,1.08).convert('L').filter(ImageFilter.GaussianBlur(1.2))); m=g>118; m=~m if inv else m
    o=Image.fromarray(np.where(m[...,None],np.array((255,255,255)),np.array((24,4,20))).astype(np.uint8)); lines(o,W*.45,H*.6,i,(24,4,20) if inv else (255,255,255)); return o
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','slow','-crf','24','-g','8','-pix_fmt','yuv420p','-movflags','+faststart',G+'assets/dice/hand.mp4'],stdin=subprocess.PIPE)
for f in range(66):
    t=f/30; R=random.Random(f)
    if t<.96: k=t/.96; s=(5+16*k)*.67; o=hand(int(45+k*24),1.34-.30*eo(t/.3)+.05*k,R.uniform(-s,s)*2,R.uniform(-s,s))
    elif t<1.06: o=ink(70 if t<1.01 else 74,t<1.01)
    else:
        u=t-1.06; s=12*(1-min(1,u/.5)); o=hand(min(120,int(75+u*27)),1.03+.10*(1-eo(u/.5)),R.uniform(-s,s),R.uniform(-s,s))
        if .14<u<.49: lines(o,W*.46,H*.58,f)
    p.stdin.write(o.tobytes())
p.stdin.close(); p.wait()
