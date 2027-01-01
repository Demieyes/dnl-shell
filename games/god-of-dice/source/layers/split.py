"""God of Dice symbols as layers: the loose parts are the ORIGINAL pixels, what lies behind them comes from the bare sheets
(source/layers/bare/*.png, GPT Image 2.6, 1 Jan 2027: 19.3 credits for three sheets). Run: python3 split.py <folder with sheets> <out>"""
import sys,os,json,numpy as np,cv2
S,O=sys.argv[1]+'/',sys.argv[2]+'/'; U=512; rd=lambda f:cv2.imread(S+f,cv2.IMREAD_COLOR).astype(np.float32); GRAY=np.float32([0x98,0x8f,0x8a])
def cell(im,i,cols,c): y,x=i//cols*c,i%cols*c; return im[y:y+c,x:x+c]
def key(c,holes=True):
    """alpha of a thing on the gray ground: everything the ground does not reach from the edge; ink edges unmixed"""
    d=np.abs(c-np.median(c[:30,:30].reshape(-1,3),0)).max(2); g=(d<20).astype(np.uint8); n,lab=cv2.connectedComponents(g,connectivity=4); edge=set(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]])-{0}
    sizes=np.bincount(lab.ravel()); out=np.isin(lab,[k for k in range(1,n) if k in edge or holes and sizes[k]>500 and np.abs(c[lab==k].mean(0)-GRAY).max()<7]); a=1-out.astype(np.float32); a=cv2.GaussianBlur(a,(0,0),.8); rim=cv2.dilate(out.astype(np.uint8),np.ones((3,3),np.uint8))>0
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
    h=n in HI; c=1024 if h else 768; i=(HI if h else LO).index(n); k=2 if h else 3; A,B=cell(hi if h else lo,i,k,c),cell(hb if h else lb,i,k,c); body=key(B,False); orig=key(A)
    d=diff(A,B,9); m=(d>22).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    allow=np.zeros((c,c),bool); own={}
    for name,spec_ in P.PARTS[n].items(): own[name]=poly(spec_['area'],c); allow|=own[name]
    # ink-bound patches of the painting: a patch belongs to a part when most of it is not in the bare sheet (blind readers saw the
    # ragged edges of a cut by difference alone); its ink line goes with it, and so does all that stands outside the bare body
    lum=A.max(2); ink=(lum<70); cn,lab,st,_=cv2.connectedComponentsWithStats(((~ink)&(orig[...,3]>128)).astype(np.uint8),connectivity=4); share=np.bincount(lab.ravel(),(diff(A,B,5)>26).ravel(),cn)/np.maximum(np.bincount(lab.ravel(),minlength=cn),1)
    bare=cv2.dilate((body[...,3]>128).astype(np.uint8),np.ones((5,5),np.uint8))>0; outside=(orig[...,3]>128)&~bare; EL=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2); taken=np.zeros((c,c),bool); layers=[]; left=np.zeros(1)
    for name,spec_ in P.PARTS[n].items():
        ar=own[name]
        if spec_.get('behind'): q=outside&ar&~taken
        else:
            ids=[j for j in range(1,cn) if st[j,4]>12 and share[j]>spec_.get('share',.45) and (ar&(lab==j)).sum()>.6*st[j,4]]; f=np.isin(lab,ids)
            if spec_.get('color'): f&=spec_['color'](A)|(~spec_.get('only',False))
            r=spec_.get('ink',9); q=f|(cv2.dilate(f.astype(np.uint8),EL(r))>0)&ink; q=q|(outside&ar&spec_.get('outside',True))|((m>0)&ar&~spec_['diff'](A) if spec_.get('diff') else np.zeros_like(ar)); q=cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_CLOSE,EL(spec_.get('close',4)))>0
            q&=~taken
        q=cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_OPEN,EL(spec_.get('open',1))); n2,l2,s2,_=cv2.connectedComponentsWithStats(q); big=sorted(range(1,n2),key=lambda j:-s2[j,4]); q=np.isin(l2,[j for j in big[:spec_.get('keep',1)] if s2[j,4]>c*c*.0001])
        inv=np.pad((~q).astype(np.uint8),1,constant_values=1); n2,l2,s2,_=cv2.connectedComponentsWithStats(inv,connectivity=4)   # small holes in it are its own
        for j in range(2,n2):
            if s2[j,4]<c*c*spec_.get('hole',.0015): reg=(l2==j)[1:-1,1:-1]; q|=reg&(orig[...,3]>128)
        taken|=q; a=np.minimum(cv2.GaussianBlur(q.astype(np.float32),(0,0),.8),orig[...,3]/255); im=np.dstack([orig[...,:3],a*255]); spec_['mask']=q.copy()
        if spec_.get('clean'): im[...,3][spec_['clean'](A)&ar]=0
        if spec_.get('under'):   # it goes on a little under the body, so that turning it opens no gap
            gr=int(spec_['under']*c); near=cv2.dilate((body[...,3]>128).astype(np.uint8),EL(spec_.get('inset',0)))>0; hard=cv2.erode((a>.9).astype(np.uint8),np.ones((5,5),np.uint8)); hard=(hard&~near&(lum>spec_.get('bright',0))).astype(np.uint8)
            zone=cv2.dilate(bare.astype(np.uint8),EL(4))>0 if spec_.get('behind') else poly(spec_['into'],c); rimmed=q&~(cv2.erode(q.astype(np.uint8),EL(9))>0)&(lum<120); hard[rimmed&zone&bool(spec_.get('into'))]=0; ext=(cv2.dilate(hard,EL(gr))>0)&((zone&((a<.95)|(rimmed&bool(spec_.get('into')))))|(near&(a>.05)&bool(spec_.get('inset'))))
            for e_ in spec_.get('extra',[]): ext|=(cv2.dilate(hard,EL(int(.07*c)))>0)&poly(e_,c)&(a<.95)
            if spec_.get('low'): ext&=np.arange(c)[:,None]<spec_['low']*c
            idx=cv2.distanceTransformWithLabels(1-hard,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1]; ys,xs=np.where(hard>0); look=np.zeros(idx.max()+1,np.int64); look[idx[ys,xs]]=ys*c+xs; fill=orig[...,:3].reshape(-1,3)[look[idx]]; fill=cv2.GaussianBlur(fill,(0,0),2.5); im[...,:3][ext]=fill[ext]; im[...,3][ext]=255
            if spec_.get('edge'):   # the die's own lower edge, hidden by the collar: its ink line drawn on
                ln=np.zeros((c,c),np.float32); p0,p1=[tuple(int((.03+.94*v)*c) for v in e_) for e_ in spec_['edge']]; cv2.line(ln,p0,p1,1,int(.013*c),cv2.LINE_AA); w=(ln*(~cv2.erode(q.astype(np.uint8),EL(3)).astype(bool)|rimmed))[...,None]; im[...,:3]=im[...,:3]*(1-w)+np.float32([14,10,16])*w; im[...,3]=np.maximum(im[...,3],w[...,0]*255)
        if spec_.get('back'):   # a part that comes round from behind: the same picture once more behind the body, going on under it
            hard=cv2.erode((im[...,3]>230).astype(np.uint8),np.ones((5,5),np.uint8)); idx=cv2.distanceTransformWithLabels(1-hard,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1]; ys,xs=np.where(hard>0); look=np.zeros(idx.max()+1,np.int64); look[idx[ys,xs]]=ys*c+xs; fill=cv2.GaussianBlur(orig[...,:3].reshape(-1,3)[look[idx]],(0,0),2.5)
            bk=im.copy(); ext=(cv2.dilate(hard,EL(int(spec_['back']*c)))>0)&(cv2.dilate(bare.astype(np.uint8),EL(4))>0)&(im[...,3]<245)&poly(spec_['round'],c); bk[...,:3][ext]=fill[ext]; bk[...,3][ext]=255; layers.append((name+'_back',bk,{'behind':True,'mask':q.copy()}))
        layers.append((name,im,spec_))
    # the body: the original wherever no part lies, the bare sheet only behind the parts
    cover=np.zeros((c,c),np.float32)
    for _,im,sp in layers: cover=np.maximum(cover,(sp['mask']).astype(np.float32))
    cover=cv2.GaussianBlur(cv2.dilate(cover,EL(int(c*.03))),(0,0),4)[...,None]; pm=lambda x:np.dstack([x[...,:3]*x[...,3:]/255,x[...,3]]); bp=pm(orig)*(1-cover)+pm(body)*cover; ba=bp[...,3:]/255; body=np.dstack([np.where(ba>.004,bp[...,:3]/np.maximum(ba,.004),0),bp[...,3]])
    for (x,y),(w,h_) in P.PATCH.get(n,[]):
        pt=lambda v:int((.03+.94*v)*c); pm=np.zeros((c,c),np.uint8); cv2.ellipse(pm,(pt(x),pt(y)),(int(w*c),int(h_*c)),0,0,360,1,-1); pm=cv2.dilate((pm>0).astype(np.uint8)*(body[...,:3].max(2)<95).astype(np.uint8),EL(4)); body[...,:3]=cv2.inpaint(body[...,:3].clip(0,255).astype(np.uint8),pm,7,cv2.INPAINT_TELEA)
    if n in P.BARE: body=key(B,False)
    eyes=[]
    if n in P.EYES:
        C=cell(hs,i,2,c); dd=diff(C,A,11)+diff(A,C,11)
        for e,pts in P.EYES[n].items():
            q=poly(pts,c)&(dd>30); q=cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); cn,lab,st_,_=cv2.connectedComponentsWithStats(q); q=np.isin(lab,[j for j in range(1,cn) if st_[j,4]>c*c*.003]).astype(np.uint8); q=cv2.dilate(q,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); a=cv2.GaussianBlur(q.astype(np.float32),(0,0),2.2); a=np.minimum(a,cv2.GaussianBlur(cv2.erode((body[...,3]>200).astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32),(0,0),1)); eyes.append((e,np.dstack([C,a*255])))
    front=[]
    if n in P.FRONT:   # what of the body stands before a part (the coat's collar before the head)
        f=P.FRONT[n]; bl=B.max(2); cn,lab,st,_=cv2.connectedComponentsWithStats((f['color'](B)&(body[...,3]>128)&poly(f['area'],c)).astype(np.uint8),connectivity=4); q=np.isin(lab,[j for j in range(1,cn) if st[j,4]>c*c*.0006]); q=cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_CLOSE,EL(14)); cs,_h=cv2.findContours(q,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[-2:]; cv2.drawContours(q,cs,-1,1,-1); q=q>0; q|=(cv2.dilate(q.astype(np.uint8),EL(6))>0)&(bl<75)
        front=[('front',np.dstack([body[...,:3],cv2.GaussianBlur(q.astype(np.float32),(0,0),.8)*body[...,3]]),{})]
    os.makedirs(O+n,exist_ok=True); [os.remove(O+n+'/'+f) for f in os.listdir(O+n)]
    order=[l for l in layers if l[2].get('behind')]+[('body',body,{})]+[l for l in layers if not l[2].get('behind')]+front; J=[]; st=np.zeros((c,c,4),np.float32)
    for z,(name,im,_) in enumerate(order,1): cv2.imwrite(f'{O}{n}/{z:02d}_{name}.png',fit(im,c).round().astype(np.uint8)); J.append({'file':f'{z:02d}_{name}.png','name':name,'hidden':False}); st=over(st,im)
    for e,im in eyes: z=len(J)+1; cv2.imwrite(f'{O}{n}/{z:02d}_{e}.png',fit(im,c).round().astype(np.uint8)); J.append({'file':f'{z:02d}_{e}.png','name':e,'hidden':False,'rest':'not drawn'})
    R=cv2.imread(f'/home/claude/demieyes/dnl-shell/games/god-of-dice/assets/symbols/{n}.png',-1).astype(np.float32); T=fit(st,c); pr=lambda x:x[...,:3]*x[...,3:]/255; e=np.abs(pr(T)-pr(R)).max(2); on=R[...,3]>128
    json.dump({'width':U,'height':U,'from':f'games/god-of-dice/assets/symbols/{n}.png','fit':{'mean':round(float(e[on].mean()),2),'worst':round(float(np.percentile(e,99.5)),1)},'layers':J},open(f'{O}{n}/layers.json','w'),indent=1); print(n,'fit mean',round(float(e[on].mean()),2),'99.5%',round(float(np.percentile(e,99.5)),1),[x['name'] for x in J],'left over',int(left.sum()))
