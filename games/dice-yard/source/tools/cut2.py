from lib import *
S=q('53fdtu','9ryj1o','o8bnju','a4ppee'); K=key(S); cut(K,4,3,['wheel','nest','egg','broken','hen1','hen2','hen3','hen4','golden','chick','sign','barrow'],'prop',same=.98)
# the light rays inside the wheel are holes already; hen frames share one scale
cv2.imwrite('night.png',q('2a0bxz','qyqhqc','im39tk','hrmj3y'))
G=key(np.vstack([L('f2gqfm'),L('yfcyng')])); a=G[...,3]>20; y,x=np.nonzero(a); G=G[y.min():y.max()+1,x.min():x.max()+1]; print(G.shape); s=min(1190/G.shape[1],590/G.shape[0]); G=rs(G,s)
c=np.zeros((600,1200,4),np.float32); yy,xx=(600-G.shape[0])//2,(1200-G.shape[1])//2; c[yy:yy+G.shape[0],xx:xx+G.shape[1]]=G; cv2.imwrite('logo.png',c.astype(np.uint8))
