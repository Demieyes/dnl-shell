import cv2,numpy as np,glob,os
def L(s): return cv2.imread(glob.glob(f'raw/*{s}*.png')[0])
q=lambda a,b,c,d: np.vstack([np.hstack([L(a),L(b)]),np.hstack([L(c),L(d)])])
def key(im):
    f=im.astype(np.float32); b,g,r=f[...,0],f[...,1],f[...,2]
    bg=((g>200)&(r<90)&(b<90)).astype(np.uint8); near=cv2.dilate(bg,np.ones((7,7),np.uint8))>0
    a=np.ones(g.shape,np.float32); ex=np.clip((g-np.maximum(r,b))/255,0,1); a[near]=1-ex[near]; a[bg>0]=0; a=np.clip((a-.06)/.88,0,1)
    out=f.copy(); m=near&(a>0)
    for c,v in ((0,0),(1,255),(2,0)): out[...,c][m]=np.clip((f[...,c][m]-(1-a[m])*v)/np.maximum(a[m],.05),0,255)
    out[...,1][near]=np.minimum(out[...,1][near],np.maximum(out[...,0][near],out[...,2][near])+8)
    return np.dstack([out,a*255]).astype(np.uint8)
def rs(im,s):
    im=im.astype(np.float32); im[...,:3]*=im[...,3:]/255; im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    al=np.maximum(im[...,3:],1e-3); im[...,:3]=im[...,:3]/al*255; return np.clip(im,0,255)
def cut(K,cols,rows,names,out,size=512,fill=.97,grow=7,same=None):
    A=(K[...,3]>40).astype(np.uint8); H,W=A.shape; os.makedirs(out,exist_ok=True)
    n,lab,st,cen=cv2.connectedComponentsWithStats(cv2.dilate(A,np.ones((grow,grow),np.uint8)))
    for i,nm in enumerate(names):
        cx,cy=(i%cols+.5)*W/cols,(i//cols+.5)*H/rows; mask=np.zeros_like(A)
        for k in range(1,n):
            x,y=cen[k]
            if st[k][4]>=300 and abs(x-cx)<W/cols/2 and abs(y-cy)<H/rows/2: mask|=(lab==k).astype(np.uint8)
        im=K.copy(); im[mask==0]=0; ys,xs=np.nonzero(im[...,3]>20)
        if not len(ys): print('EMPTY',nm); continue
        im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]; s=(same or size*fill/max(im.shape[:2])); im=rs(im,s)
        c=np.zeros((size,size,4),np.float32); y,x=(size-im.shape[0])//2,(size-im.shape[1])//2; c[y:y+im.shape[0],x:x+im.shape[1]]=im; cv2.imwrite(f'{out}/{nm}.png',c.astype(np.uint8))
