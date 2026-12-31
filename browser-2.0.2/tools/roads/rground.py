# height of the ground exactly as it is drawn (near mesh of the map), 0.2 m raster
import sys,os;sys.path.insert(0,'/home/claude/yd');os.chdir('/home/claude/yd')
import numpy as np,numba as nb
from game import *
N=10200
@nb.njit
def ras(V,I,H):
    for t in range(I.shape[0]):
        x0,y0,z0=V[I[t,0]];x1,y1,z1=V[I[t,1]];x2,y2,z2=V[I[t,2]]
        a=(x0+520)*5-.5;b=(1520-z0)*5-.5;c=(x1+520)*5-.5;d=(1520-z1)*5-.5;e=(x2+520)*5-.5;f=(1520-z2)*5-.5
        D=(c-a)*(f-b)-(e-a)*(d-b)
        if abs(D)<1e-6:continue
        i0=max(0,int(np.ceil(min(b,d,f)-.01)));i1=min(H.shape[0]-1,int(np.floor(max(b,d,f)+.01)));j0=max(0,int(np.ceil(min(a,c,e)-.01)));j1=min(H.shape[1]-1,int(np.floor(max(a,c,e)+.01)))
        for r in range(i0,i1+1):
            for q in range(j0,j1+1):
                u=((q-a)*(f-b)-(e-a)*(r-b))/D;v=((c-a)*(r-b)-(q-a)*(d-b))/D
                if u>=-1e-4 and v>=-1e-4 and u+v<=1.0002:
                    y=y0+(y1-y0)*u+(y2-y0)*v
                    if y>H[r,q]:H[r,q]=y
H=np.full((N,N),-99,np.float32)
for k in parts:
    p=Part(k);g=p.get('gp').astype(float);V=np.c_[g[:,0]*.02+p.x,g[:,1]*.002+p.y,g[:,2]*.02+p.z];ras(V,p.get('gi').reshape(-1,3).astype(np.int64),H)
g=np.load('gground.npy');miss=H<-90;print('no ground drawn',miss.mean());H[miss]=g[miss];d=H-g;print('drawn minus old table',np.percentile(d,[0,1,5,50,95,99,100]).round(3));np.save('/home/claude/rd/rground.npy',H)
