import numpy as np, cv2, json, os, sys
from PIL import Image
N=1024
def load(p): return np.asarray(Image.open(p).convert("RGBA")).copy()
def place_ref(img, box=820):
    a=img[...,3]>20; ys,xs=np.where(a); c=img[ys.min():ys.max()+1, xs.min():xs.max()+1]
    k=box/max(c.shape[:2]); c=cv2.resize(c,(round(c.shape[1]*k),round(c.shape[0]*k)),interpolation=cv2.INTER_AREA)
    out=np.zeros((N,N,4),np.uint8); y=(N-c.shape[0])//2; x=(N-c.shape[1])//2; out[y:y+c.shape[0],x:x+c.shape[1]]=c; return out,k
def premul(img): 
    f=img[...,:3].astype(np.float32)*(img[...,3:4].astype(np.float32)/255); return f
def register(ref, part, s0, scales, region=None, avoid=()):
    R=cv2.resize(premul(ref),(N//2,N//2),interpolation=cv2.INTER_AREA)
    best=(-1,1,0,0)
    for s in scales:
        k=s0*s*0.5; w=max(4,round(part.shape[1]*k)); h=max(4,round(part.shape[0]*k))
        if w>=N//2 or h>=N//2: continue
        P=cv2.resize(part,(w,h),interpolation=cv2.INTER_AREA); T=premul(P); M=(P[...,3]>128).astype(np.float32); M3=np.dstack([M]*3)
        if M.sum()<20: continue
        res=cv2.matchTemplate(R,T,cv2.TM_CCORR_NORMED,mask=M3); res[~np.isfinite(res)]=0
        yy,xx=np.mgrid[0:res.shape[0],0:res.shape[1]]; cx=(xx+w/2)*2/N; cy=(yy+h/2)*2/N
        if region is not None:
            x0,y0,x1,y1=region; res[(cx<x0)|(cx>x1)|(cy<y0)|(cy>y1)]=0
        for (ax,ay,ar) in avoid:
            res[((xx+w/2)*2-ax)**2+((yy+h/2)*2-ay)**2<ar*ar]=0
        _,mx,_,loc=cv2.minMaxLoc(res)
        if mx>best[0]: best=(mx,s,loc[0]*2,loc[1]*2)
    return best
def layer(part,k,x,y):
    w=round(part.shape[1]*k); h=round(part.shape[0]*k); P=cv2.resize(part,(w,h),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    out=np.zeros((N,N,4),np.uint8); x0,y0=max(0,x),max(0,y); x1,y1=min(N,x+w),min(N,y+h)
    out[y0:y1,x0:x1]=P[y0-y:y1-y,x0-x:x1-x]; return out
def comp(layers):
    acc=np.zeros((N,N,4),np.float32)
    for L in layers:
        a=L[...,3:4].astype(np.float32)/255; acc[...,:3]=acc[...,:3]*(1-a)+L[...,:3]*a; acc[...,3:4]=acc[...,3:4]*(1-a)+255*a
    return acc.astype(np.uint8)
def build(name, refpath, parts):
    ref,k=place_ref(load(refpath)); d=f"layers/{name}"; os.makedirs(d,exist_ok=True)
    for f in os.listdir(d): os.remove(f"{d}/{f}")
    man={"width":N,"height":N,"layers":[]}; Ls=[]; rep=[]; avoid={}
    for i,(ln,p,o) in enumerate(parts):
        P=load(p); hidden=False
        if "at" in o:
            cx,cy,kk=o["at"]; w=P.shape[1]*kk; h=P.shape[0]*kk; L=layer(P,kk,round(cx-w/2),round(cy-h/2)); hidden=o.get("hidden",True)
        elif "box" in o:   # fit part bbox to a ref box (x0,y0,x1,y1 px), keep aspect by width, align given anchor
            x0,y0,x1,y1=o["box"]; kk=(x1-x0)/P.shape[1]; h=P.shape[0]*kk
            y=round(y1-h) if o.get("anchor","bottom")=="bottom" else round(y0); L=layer(P,kk,round(x0),y); rep.append((ln,"box",round(kk,3)))
        else:
            g=o.get("group",ln); sc,s,x,y=register(ref,P,1.0,o.get("scales",np.arange(0.4,2.4,0.04)),o.get("region"),avoid.get(g,()))
            w=P.shape[1]*s; h=P.shape[0]*s; avoid.setdefault(g,[]).append((x+w/2,y+h/2,min(w,h)*0.6))
            rep.append((ln,round(float(sc),3),round(float(s),2))); L=layer(P,s,x,y)
        fn=f"{i+1:02d}_{ln}.png"; Image.fromarray(L).save(f"{d}/{fn}"); man["layers"].append({"file":fn,"name":ln,"hidden":hidden})
        if not hidden: Ls.append(L)
    json.dump(man,open(f"{d}/layers.json","w"),indent=1)
    c=comp(Ls); Image.fromarray(ref).save(f"layers/{name}_ref.png"); Image.fromarray(c).save(f"layers/{name}_comp.png")
    print(name,rep)
# green box of the scatter ref
ref,_=place_ref(load("art/scatter.png")); r,g,b,a=[ref[...,i].astype(int) for i in range(4)]
gm=(g>r+30)&(g>b+20)&(a>200); ys,xs=np.where(gm); print("scatter green bbox",xs.min(),ys.min(),xs.max(),ys.max())
low=gm.copy(); low[:N//2]=False; ys2,xs2=np.where(low); gb=(xs2.min(),ys.min(),xs2.max(),ys.max())
bodybox=(xs2.min()-8, 0, xs2.max()+8, ys.max()+30)
P="parts/"
pp={"scales":np.arange(0.5,1.2,0.02),"group":"pep"}
build("pizza","art/pizza.png",[("slice",P+"pizza_0.png",{}),("pepperoni_a",P+"pizza_3.png",pp),("pepperoni_b",P+"pizza_2.png",pp),("pepperoni_c",P+"pizza_1.png",pp),("drip",P+"pizza_5.png",{"region":(0,0.6,1,1)})])
build("fish",P+"fish_0.png",[("spine",P+"fish_2.png",{"scales":np.arange(1.2,1.8,0.03)}),("tail",P+"fish_3.png",{"region":(0.5,0.5,1,1)}),("head",P+"fish_1.png",{"region":(0,0,0.6,0.6)})])
sp={"group":"spr","scales":np.arange(1.5,2.4,0.05)}
build("donut",P+"donut_0.png",[("dough",P+"donut_1.png",{"scales":np.arange(1.5,2.4,0.03)}),("icing",P+"donut_2.png",{"scales":np.arange(1.5,2.4,0.03)}),("sprinkle_a",P+"donut_3.png",sp),("sprinkle_b",P+"donut_4.png",sp),("sprinkle_c",P+"donut_5.png",sp)])
build("bin",P+"bin_0.png",[("body",P+"bin_1.png",{"region":(0,0.5,1,1)}),("lid",P+"bin_2.png",{"region":(0,0.15,1,0.6)}),("crown",P+"bin_3.png",{"region":(0,0,1,0.3)}),("sparkle_a",P+"bin_4.png",{"at":(230,300,1.0)}),("sparkle_b",P+"bin_5.png",{"at":(800,430,1.0)})])
build("mult",P+"mult_0.png",[("flame",P+"mult_2.png",{"region":(0,0,1,0.5)}),("can",P+"mult_1.png",{"region":(0,0.4,1,1)}),("ember_a",P+"mult_3.png",{"at":(380,300,0.9)}),("ember_b",P+"mult_4.png",{"at":(760,200,0.9)})])
build("scatter","art/scatter.png",[("lid",P+"scatter_2.png",{"region":(0.45,0,1,0.45),"scales":np.arange(0.8,1.1,0.03)}),("flames",P+"scatter_1.png",{"region":(0,0,1,0.55)}),("body",P+"scatter_0.png",{"box":bodybox}),("sign",P+"scatter_3.png",{"region":(0,0.5,1,1)}),("ember_a",P+"scatter_4.png",{"at":(200,220,0.7)}),("ember_b",P+"scatter_5.png",{"at":(840,160,0.7)})])
names=["pizza","fish","donut","bin","mult","scatter"]
sh=Image.new("RGB",(6*300,620),(24,30,44))
for i,n in enumerate(names):
    for j,t in enumerate(["ref","comp"]):
        im=Image.open(f"layers/{n}_{t}.png").resize((300,300)); sh.paste(im,(i*300,j*310),im)
sh.save("layers/check.jpg",quality=90)
