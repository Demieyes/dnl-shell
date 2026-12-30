"""Gives flat inked art round, lit shapes, free: every inked area is blown up like a balloon (height from its distance to the ink) and lit from the
upper left with the dice's lamp. light(img BGR(A), r) -> same size. r: how far the rounding reaches in, in px."""
import cv2, numpy as np
def light(im, r=46, power=1.0, ink=70, spec=1.0, scale=1.0, big=1.0, dot=.014):
    if scale!=1:
        small=cv2.resize(im,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA); m,sp=maps(small,r*scale,ink,big,dot); m=cv2.resize(m,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC); sp=cv2.resize(sp,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)
    else: m,sp=maps(im,r,ink,big,dot)
    st=lambda e,x,w=.035: np.clip((x-e+w)/(2*w),0,1)
    f=im[...,:3].astype(np.float32)/255; k=(m*power); k=(-.62*(1-st(-.20,k))+.38*st(.125,k))[...,None]; sp=st(.50,sp,.06)*.62
    dark=np.array([.50,.40,.46],np.float32); lite=np.array([1.0,1.0,1.0],np.float32)
    pale=np.clip((f.min(2)-.55)/.35,0,1)[...,None]; lo=f*(1-np.clip(-k,0,1)*(1-(np.array([.62,.50,.56],np.float32)*(1-pale)+np.array([.80,.70,.70],np.float32)*pale)))            # shade: cooler and deeper, never grey
    hi=lo+(1-lo)*np.clip(k,0,1)*np.array([.24,.34,.38],np.float32)*(.45+.55*f.max(2)[...,None])
    out=hi+(1-hi)*np.clip(sp*spec,0,1)[...,None]*.62*np.clip(f.max(2)*1.3-.25,0,1)[...,None]
    o=im.copy(); o[...,:3]=np.clip(out*255+.5,0,255).astype(np.uint8); return o
def maps(im,r,ink,big,dot):
    f=im[...,:3].astype(np.float32); lum=f@np.array([.11,.59,.30],np.float32); a=im[...,3] if im.shape[2]==4 else np.full(lum.shape,255,np.uint8)
    solid=((lum>ink)&(a>128)).astype(np.uint8)
    solid=cv2.morphologyEx(solid,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    # dots, brows and other loose ink lie on a surface, they do not split it
    n,lab,st,_=cv2.connectedComponentsWithStats(((1-solid)&(a>128)).astype(np.uint8)); loose=np.array([0]+[1 if st[i,4]<dot*solid.sum() else 0 for i in range(1,n)],np.uint8)[lab]
    edge=cv2.dilate((a<=128).astype(np.uint8),np.ones((5,5),np.uint8)); t=np.unique(lab[(edge>0)&(loose>0)]); loose[np.isin(lab,t)&(loose>0)]=0; surf=np.maximum(solid,loose); surf=cv2.morphologyEx(surf,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)) if loose.any() else surf
    skin=solid; solid=surf
    # sky, hill and ground are not balloons
    calm=np.ones(solid.shape,np.float32)
    if big<1:
        n,lab,st,_=cv2.connectedComponentsWithStats(solid,connectivity=4); calm=np.array([0]+[0. if st[i,4]>big*solid.size else 1. for i in range(1,n)],np.float32)[lab]
    d=cv2.distanceTransform(cv2.copyMakeBorder(solid,1,1,1,1,cv2.BORDER_REPLICATE if im.shape[2]==3 else cv2.BORDER_CONSTANT),cv2.DIST_L2,5)[1:-1,1:-1]
    sh=np.zeros_like(d); sp=np.zeros_like(d); L=np.array([-.48,-.62,.62],np.float32); L/=np.linalg.norm(L); H=L+np.array([0,0,1]); H/=np.linalg.norm(H)
    for R,w in ((r,.62),(r*2.6,.38)):
        t=np.clip(d/R,0,1); h=np.sqrt(np.clip(1-(1-t)**2,0,1))*R*.9; s=max(1.2,R*.19)
        W=cv2.GaussianBlur(solid.astype(np.float32),(0,0),s)+1e-3; h=cv2.GaussianBlur(h*solid,(0,0),s)/W
        gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=5)/128; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=5)/128; n=np.sqrt(gx*gx+gy*gy+1); nx,ny,nz=-gx/n,-gy/n,1/n
        sh+=w*(nx*L[0]+ny*L[1]+nz*L[2]-L[2])*1.7; sp+=w*np.clip(nx*H[0]+ny*H[1]+nz*H[2],0,1)**38*np.clip((1-nz)*6,0,1)
    m=cv2.GaussianBlur(skin.astype(np.float32),(0,0),1.0)*calm; return sh*m, sp*m
def clean(im,soft):
    """one filmed frame: no green left from the screen, and a smeared one gets its edge and its ink back"""
    f=im.astype(np.float32); b,g,r=f[...,0],f[...,1],f[...,2]; lim=np.maximum(r,b); gr=((g>lim+22)&(im[...,3]>0)).astype(np.uint8); far=cv2.dilate(gr,np.ones((3,3),np.uint8))
    f[...,1]=np.where(far>0,np.minimum(g,lim*.92),g); 
    big=(g>lim+45)&(im[...,3]>0); f[...,:3][big]*=.35
    if soft:
        a=cv2.GaussianBlur(f[...,3],(0,0),2.2); on=(a>118).astype(np.uint8); n,lab,st_,_=cv2.connectedComponentsWithStats(on)
        for i in range(1,n):
            if st_[i,4]<900: on[lab==i]=0
        on=cv2.medianBlur(on*255,9); ins=(on>127).astype(np.uint8); d=cv2.distanceTransform(ins,cv2.DIST_L2,5); w=im.shape[0]/1344*5.2
        c=f[...,:3]; bl=cv2.bilateralFilter(c.astype(np.uint8),9,40,7).astype(np.float32); c=np.clip(bl+1.1*(bl-cv2.GaussianBlur(bl,(0,0),4)),0,255); k=np.clip(d-w+.5,0,1)[...,None]; f[...,:3]=c*k+np.array([12,14,22])*(1-k); f[...,3]=cv2.GaussianBlur(ins.astype(np.float32)*255,(0,0),.9)
    return f.clip(0,255).astype(np.uint8)
def scene(im, sun=None, big=.02, night=False):
    """a whole painted scene: objects rounded, and the big flat sky, hill and ground given depth of their own"""
    h,w=im.shape[:2]; o=light(im,r=w/60 if w>h else h/60,big=big,dot=0).astype(np.float32)/255; lum=im.astype(np.float32)@np.array([.11,.59,.30],np.float32)
    solid=cv2.morphologyEx((lum>70).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(solid,connectivity=4)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); objs=np.ones((h,w),np.float32)
    B=[i for i in range(1,n) if st[i,4]>big*h*w]
    for i in B: objs[lab==i]=0
    s=w/2560 if w>h else h/2560; sh=(cv2.GaussianBlur(np.roll(np.roll(objs,int(26*s),0),int(18*s),1),(0,0),9*s)>.5).astype(np.float32); sh=cv2.GaussianBlur(sh,(0,0),1.2)
    for i in B:
        x,y,bw,bh,_=st[i]; m=cv2.GaussianBlur((lab==i).astype(np.float32),(0,0),1.0)[...,None]; top=y<h*.12
        if top and sun:
            d=np.hypot(xx-sun[0]*w,yy-sun[1]*h)/w; g=np.round(np.clip(1-(d-.10)/.36,0,1)**1.4*4)/4; k=np.round(np.clip((d-.30)/.45,0,1)*3)/3; c=o*(1-k[...,None]*np.array([.10,.26,.13],np.float32)); c=c+(1-c)*g[...,None]*np.array([.30,.46,.30],np.float32)
        else:
            t=np.clip((yy-y)/bh,0,1); l=(t<.10+.02*np.sin(xx/w*19))*.55; t=np.select([t<.38+.03*np.sin(xx/w*14),t<.72+.03*np.sin(xx/w*11+2)],[0,.45],.85); c=o*(1-(t**1.3)[...,None]*np.array([.34,.30,.26],np.float32)*(.8 if not top else .3)); c=c+(1-c)*l[...,None]*np.array([.10,.24,.22],np.float32)
            if not top: c=c*(1-(sh*.42)[...,None]*np.array([.75,.85,.8],np.float32))
        o=o*(1-m)+c*m
    return np.clip(o*255+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    A='/home/claude/demieyes/dnl-shell/games/dice-yard/source/art/'
    s=cv2.imread(A+'scene.png'); d=cv2.imread(A+'dad_cut.png',-1); print(s.shape,d.shape)
    import time; t=time.time(); S=scene(s,sun=(.53,.2)); print(time.time()-t); D=light(d,r=d.shape[0]/26); 
    cv2.imwrite('S.jpg',S); cv2.imwrite('D.png',D)
    S=cv2.resize(S,(1600,round(1600*S.shape[0]/S.shape[1])),interpolation=cv2.INTER_AREA)
    def put(o,im,x,h):
        ys,xs=np.nonzero(im[...,3]>20); im=im[ys.min():ys.max(),xs.min():xs.max()]; im=cv2.resize(im,None,fx=h/im.shape[0],fy=h/im.shape[0],interpolation=cv2.INTER_AREA); y=o.shape[0]-h; al=im[...,3:]/255; o[y:,x:x+im.shape[1]]=(o[y:,x:x+im.shape[1]]*(1-al)+im[...,:3]*al).astype(np.uint8)
    put(S,d,560,760); put(S,D,980,760); N=cv2.imread(A+'night.png'); N=scene(N); N=cv2.resize(N,(1600,900),interpolation=cv2.INTER_AREA); cv2.imwrite('/tmp/s.jpg',np.vstack([S,N]))
