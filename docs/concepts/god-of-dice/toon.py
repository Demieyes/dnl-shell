"""Inked cartoon colour from Blender's plain passes: three hard-edged tones and one hard highlight, as the farm is drawn."""
import OpenEXR, numpy as np, cv2
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
def chan(f):
    d={k.split('.',1)[1]:v.pixels.astype(np.float32) for p in OpenEXR.File(f,separate_channels=True).parts for k,v in p.channels.items()}
    return (lambda n,s='RGB': np.dstack([d[f'{n}.{q}'] for q in s])),d
def toon(f,out,sun,down=2):
    g,d=chan(f); col=g('Diffuse Color'); lit=g('Diffuse Direct'); em=g('Emission'); N=g('Normal','XYZ'); A=d['Combined.A']
    L=lit.max(2)/1.0; L=L/np.maximum(np.percentile(L[A>.5],99.5),1e-3)
    n0=N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-3); nl=np.clip((n0*np.array(sun)).sum(2),0,1); nl=nl/max(np.percentile(nl[A>.5],99.5),1e-3); cast=cv2.GaussianBlur((L<nl*.45-.02).astype(np.float32),(0,0),1.6)>.5; L=np.where(cast&(nl>.27),np.minimum(L,.2),nl)
    a=np.maximum(A,1e-3)[...,None]; base=srgb(col/a); s=lambda e0,e1,x: np.clip((x-e0)/(e1-e0),0,1)
    warm=base.max(2,keepdims=True)-base.min(2,keepdims=True)
    dark=base*np.array([.66,.55,.66],np.float32); pale=np.clip((base.min(2,keepdims=True)-.6)/.3,0,1); dark=dark*(1-pale)+base*np.array([.74,.74,.84],np.float32)*pale
    light=base+(1-base)*np.array([.34,.34,.22],np.float32)*(.35+.65*base.max(2,keepdims=True))
    k1=s(.30,.34,L)[...,None]; k2=s(.86,.88,L)[...,None]; o=dark*(1-k1)+base*k1; o=o*(1-k2)+light*k2
    V=np.array([.316,-.905,.283]); V/=np.linalg.norm(V); H=np.array(sun)+V+np.array([-.50,0,.35]); H/=np.linalg.norm(H); n=N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-3); sp=(n*H).sum(2)
    hi=(s(.984,.987,sp)*(L>.2)*np.clip(base.max(2)*1.6-.35,0,1))[...,None]; o=o*(1-hi*.88)+hi*.88
    o=o*(1-(em.max(2,keepdims=True)>.5))+(em.max(2,keepdims=True)>.5)
    rgba=np.dstack([o*a,A]); h,w=A.shape; rgba=cv2.resize(rgba,(w//down,h//down),interpolation=cv2.INTER_AREA); al=np.maximum(rgba[...,3:],1e-3); o=np.dstack([rgba[...,:3]/al,rgba[...,3]]); o=(np.clip(o,0,1)*255+.5).astype(np.uint8)
    if out: cv2.imwrite(out,cv2.cvtColor(o,cv2.COLOR_RGBA2BGRA))
    return o
