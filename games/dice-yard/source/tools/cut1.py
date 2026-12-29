from lib import *
cv2.imwrite('scene.png',q('haopyp','ykigd9','meqgdd','ra9f00'))
S=q('p357a5','hqjwez','51goz2','s2is0i'); cut(key(S),4,3,['H1','H2','H3','H4','L1','L2','L3','L4','L5','W','S','C'],'sym')
im=np.vstack([L('0fpjqe'),L('p3yo3o')]); h,w=im.shape[:2]; ff=np.zeros((h+2,w+2),np.uint8); t=im.copy()
for p in [(2,2),(w-3,3),(3,h-3),(w-3,h-3),(500,h-60),(465,1350)]: cv2.floodFill(t,ff,p,(0,0,0),(16,)*3,(16,)*3,cv2.FLOODFILL_FIXED_RANGE|4|(255<<8)|cv2.FLOODFILL_MASK_ONLY)
bg=(ff[1:-1,1:-1]>0).astype(np.uint8); bg=cv2.morphologyEx(bg,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); near=cv2.dilate(bg,np.ones((5,5),np.uint8))>0
g=im.astype(np.float32); a=np.where(bg>0,0,1.); e=near&(bg==0); a[e]=np.clip((255-g.min(2)[e])/200,0,1); o=g.copy()
for c in range(3): o[...,c][e]=np.clip((g[...,c][e]-(1-a[e])*253)/np.maximum(a[e],.08),0,255)
cv2.imwrite('dad_cut.png',np.dstack([o,a*255]).astype(np.uint8))
