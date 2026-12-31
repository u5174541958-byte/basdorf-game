# surface kinds of the game at 0.6 m: 1 carriageway, 2 rail or special, 3 paved footway, 4 path, 5 forest floor
import numpy as np,json,collections
from game import *
n=256;K=np.zeros((3412,3412),np.uint8);S=json.load(open(D+'streets.json'))
for k in parts:
    p=Part(k);a=p.get('mk').reshape(4,-1).astype(np.uint8).copy() if p.get('mk').size==262144 else None
    s=p.get('ms').reshape(2,128,128)
    f=a.reshape(-1)
    for d in(M['eastFixes'],M['detailFixes']):
        for ch,at,v in d.get(k,[]):o=ch*n*n+at;f[o:o+len(v)]=np.maximum(f[o:o+len(v)],v)
    for at,v in M['surfaceFixes'].get(k,[]):o=2*n*n+at;f[o:o+len(v)]=np.maximum(f[o:o+len(v)],v)
    for ch,at,v in M['roadPass'].get(k,[]):o=ch*n*n+at;f[o:o+len(v)]=v
    a=f.reshape(4,n,n);fo=np.repeat(np.repeat(s[0],2,0),2,1)
    kd=np.where(a[0]>128,1,np.where(a[3]>128,2,np.where(a[1]>128,3,np.where(a[2]>128,4,np.where(fo>140,5,0))))).astype(np.uint8)
    i,j=map(int,k.split(','));X=i*PS;Zt=(j+1)*PS          # west and north edge
    c0=round((X+523.2)/.6);r0=round((1523.4-Zt)/.6);r1,c1=max(0,r0),max(0,c0);q=kd[r1-r0:,c1-c0:];h=min(q.shape[0],K.shape[0]-r1);w=min(q.shape[1],K.shape[1]-c1)
    if h>0 and w>0:K[r1:r1+h,c1:c1+w]=q[:h,:w]
np.save('kind.npy',K);print(collections.Counter(K.ravel().tolist()))
