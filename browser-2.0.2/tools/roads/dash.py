# centre line of the main road: phase and period of the dashes piece by piece
import sys,numpy as np;sys.path.insert(0,'/home/claude/rd');from net import *;from white import *
A=np.load('l100in.npy');T=tangents(A);N=np.c_[T[:,1],-T[:,0]];R=[]
for a in range(0,len(A)-40,40):
    q=A[a:a+61];x0,z0=q.min(0)-6;x1,z1=q.max(0)+6;w,o=wmap(x0,z0,x1,z1);t=np.arange(a,min(a+60,len(A)-1),.1);P=np.c_[np.interp(t,np.arange(len(A)),A[:,0]),np.interp(t,np.arange(len(A)),A[:,1])];n=np.c_[np.interp(t,np.arange(len(A)),N[:,0]),np.interp(t,np.arange(len(A)),N[:,1])];O=np.arange(-1.5,1.51,.1);V=np.array([at(w,o,P[:,0]+n[:,0]*d,P[:,1]+n[:,1]*d) for d in O]).clip(0,40);m=V.mean(1);k=int(m.argmax());v=V[max(0,k-1):k+2].mean(0);best=(0,)
    for per in(9.,12.,6.,4.5):
        for ph in np.arange(0,per,.1):
            on=((t-ph)%per)<per/3;s=v[on].mean()-v[~on].mean()
            if s>best[0]:best=(float(s),per,round(float(ph),1))
    R.append((a,round(float(O[k]),1),round(float(m[k]),1),*[round(b,1) for b in best]))
    # edge lines
    E=[]
    for lo,hi in((-4.2,-2.2),(2.2,4.2)):
        O2=np.arange(lo,hi,.1);V2=np.array([at(w,o,P[:,0]+n[:,0]*d,P[:,1]+n[:,1]*d) for d in O2]).clip(0,40);j=int(V2.mean(1).argmax());E+=[round(float(O2[j]),1),round(float(V2.mean(1)[j]),1)]
    print(R[-1],'edges',E)
