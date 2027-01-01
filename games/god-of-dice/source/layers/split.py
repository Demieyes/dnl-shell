"""God of Dice symbols as layers: the loose parts are the ORIGINAL pixels, what lies behind them comes from the bare sheets
(source/layers/bare/*.png, GPT Image 2.6, 1 Jan 2027: 19.3 credits for three sheets). Run: python3 split.py <folder with sheets> <out>"""
import sys,os,json,numpy as np,cv2
S,O=sys.argv[1]+'/',sys.argv[2]+'/'; U=512; rd=lambda f:cv2.imread(S+f,cv2.IMREAD_COLOR).astype(np.float32); GRAY=np.float32([0x98,0x8f,0x8a])
def cell(im,i,cols,c): y,x=i//cols*c,i%cols*c; return im[y:y+c,x:x+c]
def key(c):
    """alpha of a thing on the gray ground: everything the ground does not reach from the edge; ink edges unmixed"""
    d=np.abs(c-np.median(c[:30,:30].reshape(-1,3),0)).max(2); g=(d<20).astype(np.uint8); n,lab=cv2.connectedComponents(g,connectivity=4); edge=set(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]])-{0}
    sizes=np.bincount(lab.ravel()); out=np.isin(lab,[k for k in range(1,n) if k in edge or sizes[k]>500 and np.abs(c[lab==k].mean(0)-GRAY).max()<7]); a=1-out.astype(np.float32); a=cv2.GaussianBlur(a,(0,0),.8); rim=cv2.dilate(out.astype(np.uint8),np.ones((3,3),np.uint8))>0
    f=c.copy(); m=rim&~out; f[m]=np.minimum(f[m],f[m]*.35); return np.dstack([f,a*255])
def diff(a,b,k):
    """how far a is from anything b has within a few pixels: a line redrawn a pixel aside is no difference"""
    a=cv2.GaussianBlur(a,(0,0),.8); b=cv2.GaussianBlur(b,(0,0),.8); e=np.ones((k,k),np.uint8); return np.maximum(a-cv2.dilate(b,e),cv2.erode(b,e)-a).clip(0).max(2)
def over(b,t): a=t[...,3:]/255; ba=b[...,3:]/255; oa=a+ba*(1-a); return np.dstack([np.where(oa>0,(t[...,:3]*a+b[...,:3]*ba*(1-a))/np.maximum(oa,1e-4),0),oa*255])
def poly(pts,c): m=np.zeros((c,c),np.uint8); cv2.fillPoly(m,[np.int32((.03+.94*np.float32(pts))*c)],1); return m>0
def fit(im,c):
    """cell -> the symbol's 512 canvas (the sheets hold it at 94%)"""
    k=U/(int(c*.94)); o=(c-int(c*.94))//2; q=im.copy(); q[...,:3]*=q[...,3:]/255; q=cv2.warpAffine(q,np.float32([[k,0,-o*k],[0,k,-o*k]]),(U,U),flags=cv2.INTER_AREA if k>.99 else cv2.INTER_AREA); return q
# (warpAffine has no area filter: shrink in one go with resize instead)
def fit(im,c):
    w=int(c*.94); o=(c-w)//2; q=im[o:o+w,o:o+w].copy(); q[...,:3]*=q[...,3:]/255; q=cv2.resize(q,(U,U),interpolation=cv2.INTER_AREA); a=q[...,3:]/255; return np.dstack([np.where(a>.004,q[...,:3]/np.maximum(a,.004),0),q[...,3]]).clip(0,255)
HI=['H1','H2','H3','H4']; LO=['L1','L2','L3','L4','L5','S']
hi,hb,hs=rd('high-in.png'),rd('high-bare.png'),rd('high-shut.png'); lo,lb=rd('low-in.png'),rd('low-bare.png')
import importlib.util; spec=importlib.util.spec_from_file_location('parts',os.path.dirname(os.path.abspath(__file__))+'/parts.py'); P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
for n in HI+LO:
    h=n in HI; c=1024 if h else 768; i=(HI if h else LO).index(n); k=2 if h else 3; A,B=cell(hi if h else lo,i,k,c),cell(hb if h else lb,i,k,c); body=key(B); orig=key(A)
    d=diff(A,B,9); m=(d>22).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    allow=np.zeros((c,c),bool); own={}
    for name,spec_ in P.PARTS[n].items(): own[name]=poly(spec_['area'],c); allow|=own[name]
    layers=[]; left=m.copy(); left[~allow]=0
    for name,spec_ in P.PARTS[n].items():
        q=(left>0)&own[name]; left[q]=0
        if spec_.get('not'): # the body's own colour inside the cut is body
            b_,g_,r_=[A[...,j] for j in range(3)]; bad=(r_>110)&(g_<100)&(b_>60)&(r_>b_) if spec_['not']=='pink' else (b_>70)&(g_<90)&(b_>g_*1.5)&(r_<215); q&=~(cv2.morphologyEx(bad.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0)
        cn,lab,st,_=cv2.connectedComponentsWithStats(q.astype(np.uint8)); big=sorted(range(1,cn),key=lambda j:-st[j,4]); q=np.isin(lab,[j for j in big[:spec_.get('keep',1)] if st[j,4]>c*c*.0003])
        # holes in it that are not ground belong to it
        ff=np.pad(q.astype(np.uint8),1); inv=(1-ff).astype(np.uint8); cn,lab,st,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
        for j in range(2,cn):
            reg=(lab==j)[1:-1,1:-1]
            if reg.any() and orig[reg,3].mean()>140: q|=reg
        q=cv2.dilate(q.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(spec_.get('grow',7 if spec_.get('not') else 11),)*2))>0; a=np.minimum(cv2.GaussianBlur(q.astype(np.float32),(0,0),1.0),orig[...,3]/255)
        im=np.dstack([orig[...,:3],a*255]); spec_['mask']=q.copy()
        if spec_.get('under'):   # it goes on a little under the body, so that turning it opens no gap
            gr=int(spec_['under']*c); hard=(a>.9).astype(np.uint8); near=cv2.dilate((body[...,3]>128).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*spec_.get('inset',0)+1,)*2))>0; lum=orig[...,:3].max(2); hard=cv2.erode(hard,np.ones((7,7),np.uint8)); hard=(hard&~near&(lum>spec_.get('bright',0))).astype(np.uint8); ext=(cv2.dilate(hard,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*gr+1,)*2))>0)&(((body[...,3]>200)&(a<.95))|(near&(a>.05)&bool(spec_.get('inset'))))
            if spec_.get('low'): ext&=np.arange(c)[:,None]<spec_['low']*c
            idx=cv2.distanceTransformWithLabels(1-hard,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1]; ys,xs=np.where(hard>0); look=np.zeros(idx.max()+1,np.int64); look[idx[ys,xs]]=ys*c+xs; src=look[idx]; fill=orig[...,:3].reshape(-1,3)[src]; fill=cv2.GaussianBlur(fill,(0,0),5)
            im[...,:3][ext]=fill[ext]; im[...,3][ext]=255
        layers.append((name,im,spec_))
    # the body: the original wherever no part lies, the bare sheet only behind the parts
    cover=np.zeros((c,c),np.float32)
    for _,im,sp in layers: cover=np.maximum(cover,(sp['mask']).astype(np.float32))
    cover=cv2.GaussianBlur(cv2.dilate(cover,np.ones((9,9),np.uint8)),(0,0),2)[...,None]; pm=lambda x:np.dstack([x[...,:3]*x[...,3:]/255,x[...,3]]); bp=pm(orig)*(1-cover)+pm(body)*cover; ba=bp[...,3:]/255; body=np.dstack([np.where(ba>.004,bp[...,:3]/np.maximum(ba,.004),0),bp[...,3]])
    eyes=[]
    if n in P.EYES:
        C=cell(hs,i,2,c); dd=diff(C,A,11)+diff(A,C,11)
        for e,pts in P.EYES[n].items():
            q=poly(pts,c)&(dd>30); q=cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); cn,lab,st_,_=cv2.connectedComponentsWithStats(q); q=np.isin(lab,[j for j in range(1,cn) if st_[j,4]>c*c*.003]).astype(np.uint8); q=cv2.dilate(q,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); a=cv2.GaussianBlur(q.astype(np.float32),(0,0),2.2); a=np.minimum(a,cv2.GaussianBlur(cv2.erode((body[...,3]>200).astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32),(0,0),1)); eyes.append((e,np.dstack([C,a*255])))
    os.makedirs(O+n,exist_ok=True); [os.remove(O+n+'/'+f) for f in os.listdir(O+n)]
    order=[l for l in layers if l[2].get('behind')]+[('body',body,{})]+[l for l in layers if not l[2].get('behind')]; J=[]; st=np.zeros((c,c,4),np.float32)
    for z,(name,im,_) in enumerate(order,1): cv2.imwrite(f'{O}{n}/{z:02d}_{name}.png',fit(im,c).round().astype(np.uint8)); J.append({'file':f'{z:02d}_{name}.png','name':name,'hidden':False}); st=over(st,im)
    for e,im in eyes: z=len(J)+1; cv2.imwrite(f'{O}{n}/{z:02d}_{e}.png',fit(im,c).round().astype(np.uint8)); J.append({'file':f'{z:02d}_{e}.png','name':e,'hidden':False,'rest':'not drawn'})
    R=cv2.imread(f'/home/claude/demieyes/dnl-shell/games/god-of-dice/assets/symbols/{n}.png',-1).astype(np.float32); T=fit(st,c); pr=lambda x:x[...,:3]*x[...,3:]/255; e=np.abs(pr(T)-pr(R)).max(2); on=R[...,3]>128
    json.dump({'width':U,'height':U,'from':f'games/god-of-dice/assets/symbols/{n}.png','fit':{'mean':round(float(e[on].mean()),2),'worst':round(float(np.percentile(e,99.5)),1)},'layers':J},open(f'{O}{n}/layers.json','w'),indent=1); print(n,'fit mean',round(float(e[on].mean()),2),'99.5%',round(float(np.percentile(e,99.5)),1),[x['name'] for x in J],'left over',int(left.sum()))
