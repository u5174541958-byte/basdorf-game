# top view of everything the game draws higher than 1.6 m above the ground (0.2 m raster, cm), with material of the top
import numpy as np,numba as nb,pickle,json
from game import *
N=10200
@nb.njit
def ras(T,mt,H,K):
    for i in range(T.shape[0]):
        t=T[i];x0,y0,z0,x1,y1,z1,x2,y2,z2=t
        a=(x0+520)*5-.5;b=(1520-z0)*5-.5;c=(x1+520)*5-.5;d=(1520-z1)*5-.5;e=(x2+520)*5-.5;f=(1520-z2)*5-.5
        D=(c-a)*(f-b)-(e-a)*(d-b)
        if abs(D)<1e-6:continue
        i0=max(0,int(np.ceil(min(b,d,f)-.01)));i1=min(H.shape[0]-1,int(np.floor(max(b,d,f)+.01)));j0=max(0,int(np.ceil(min(a,c,e)-.01)));j1=min(H.shape[1]-1,int(np.floor(max(a,c,e)+.01)))
        for r in range(i0,i1+1):
            for q in range(j0,j1+1):
                u=((q-a)*(f-b)-(e-a)*(r-b))/D;v=((c-a)*(r-b)-(q-a)*(d-b))/D
                if u>=-1e-4 and v>=-1e-4 and u+v<=1.0002:
                    y=y0+(y1-y0)*u+(y2-y0)*v
                    if y>H[r,q]:H[r,q]=y;K[r,q]=mt[i]
H=np.full((N,N),-99,np.float32);K=np.zeros((N,N),np.uint8);nt=0
for k in parts:
    p=Part(k);m=p.mesh()
    if m:
        P,Nn,mt,uv,col,ix=m;t=mt[ix[:,0]];ok=(t!=74)&(t!=75);T=P[ix[ok]].reshape(-1,9);ras(T,t[ok].astype(np.uint8),H,K);nt+=len(T)
    for h in M['surveyBuildings'].get(k,[]):
        q=np.array([t[7:16] for t in h['tri']],float)
        if len(q):ras(q,np.array([t[0] for t in h['tri']],np.uint8),H,K);nt+=len(q)
print('triangles',nt)
g=np.zeros((N,N),np.float32)
xs=np.arange(N)*.2-520+.1
for i in range(0,N,600):
    r=1520-(np.arange(i,min(N,i+600))*.2+.1);x,z=np.meshgrid(xs,r);q=ground(x.ravel(),z.ravel()).reshape(x.shape);g[i:i+600]=np.nan_to_num(q,nan=0)
np.save('gground.npy',g)
o=np.where(H>-90,np.clip((H-g)*100,-200,6000),-999).astype(np.int16);np.save('gtop.npy',o);np.save('gmat.npy',K)
print('covered >1.6 m, m2',float((o>160).sum()*.04))
