import numpy as np, subprocess; from PIL import Image; from functools import lru_cache
bg=np.asarray(Image.open('stage.png').convert('RGB')).astype(np.float32); plain=np.full_like(bg,0); plain[:]=(70,44,38)
@lru_cache(900)
def sym(s,i,z): return np.asarray(Image.open(f'/tmp/sy{s}/{i:05d}.png').convert('RGBa').resize((z,z),Image.LANCZOS)).astype(np.float32)
def dad(i): return np.asarray(Image.open(f'/tmp/dadf/{i:05d}.png').convert('RGBa')).astype(np.float32)
def put(d,im,x,y,k=1.0,clip=None):
    h,w=im.shape[:2]; x,y=int(round(x)),int(round(y)); t=max(y,0 if clip is None else clip[0]); b=min(y+h,d.shape[0] if clip is None else clip[1]); l=max(x,0); r=min(x+w,d.shape[1])
    if t>=b or l>=r: return
    p=im[t-y:b-y,l-x:r-x]; d[t:b,l:r]=d[t:b,l:r]*(1-p[...,3:]/255)+p[...,:3]*k
import glob
n0=min(int(f[-9:-4]) for f in glob.glob('/tmp/dadf/[0-9]*.png')); s0=min(int(f[-9:-4]) for f in glob.glob('/tmp/syH1/[0-9]*.png'))
def idx(c): return {'land':(0,30),'win':(36,102),'pass':(144,144)}[c]
D=dict(idle=(0,300),win=(300,168),bigwin=(468,204),tease=(672,240),letdown=(912,216))
acts=['idle','win','idle','tease','bigwin','idle','letdown']; dl=[D[a][0]+i for a in acts for i in range(D[a][1])]
H,B,P='H1','L1','L3'
# start, when each column lands, the board row by row, winning row, when
R=[(50,(84,94,104),[[P,B,P],[H,H,H],[B,P,B]],1,300),(500,(534,544,554),[[B,P,H],[P,H,B],[H,B,P]],None,0),(740,(774,784,1004),[[H,P,P],[P,H,H],[B,B,B]],2,1016),(1235,(1269,1279,1289),[[P,H,B],[B,P,P],[H,B,H]],None,0),(1440,(1474,1484,1514),[[H,H,P],[B,P,H],[P,B,B]],None,0)]
FALL=20; Z=400
def cell(c,r): return 88+c*301+150-Z/2, 88+r*301+150-Z/2+4
def board(d,f):
    k=max([i for i,r in enumerate(R) if f>=r[0]],default=-1)
    jobs=[]
    for j in (k-1,k):
        if j<0: continue
        st,ld,g,wr,wt=R[j]
        for c in range(3):
            for r in range(3):
                x,y=cell(c,r)
                if j==k-1:
                    t=f-R[k][0]-c*4-(2-r)*2
                    if t>22: continue
                    jobs.append((0,g[r][c],s0+35,x,y+(0 if t<0 else t*t*2.6),1)); continue
                t=f-ld[c]+(r-2)*-3-6
                if t<-FALL: continue
                if t<0: jobs.append((0,g[r][c],s0,x,y-((-t)/FALL)**1*1050*(0.55+0.45*(-t/FALL)),1)); continue
                q=35; dim=1; top=0
                if t<36: q=min(t,35)
                elif wr is not None and wt<=f<wt+104:
                    if r==wr: q=36+min(max(f-wt-c*5,0),107); top=1
                    else: dim=1-0.5*min((f-wt)/8,1,(wt+104-f)/8)
                else:
                    ps=ld[c]+70+((c*2+r*3)%5)*34
                    if ps<=f<ps+146 and not(wr is not None and f>wt-160 and wt-ps<150): q=144+(f-ps)
                jobs.append((top,g[r][c],s0+min(q,293),x,y,dim))
    for top,s,i,x,y,dm in sorted(jobs,key=lambda a:a[0]): put(d,sym(s,i,Z),x,y,dm,None if top else (88,992))
N=len(dl); E=[(H,0),(B,1),(P,2)]; TAIL=3*190
ff=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -movflags +faststart /tmp/Dice-Yard-new-look-sample.mp4'.split(),stdin=subprocess.PIPE)
for f in range(N+TAIL):
    if f<N: d=bg.copy(); board(d,f); put(d,dad(n0+dl[f]),1010,-70)
    else:
        d=plain.copy(); t=f-N; w=t//190; t%=190
        for s,c in E:
            on=c==w; i=0 if (w==0 and t==0) else 35
            if on: i=min(t,35) if t<36 else 36+min(t-50,107) if 50<=t<158 else 35
            put(d,sym(s,s0+i,640),c*600+40,230,1 if on else .6)
    ff.stdin.write(np.clip(d,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print(N,TAIL)
