import sys,numpy as np;sys.path.insert(0,'/home/claude/rd');from net import *;from white import *
A=np.load('l100in.npy');T=tangents(A);N=np.c_[T[:,1],-T[:,0]];n=len(A);u=np.arange(n)
def prof(o0,o1,t0=0,t1=None,st=.2):
    t=np.arange(t0,t1 or n-1,st);out=np.zeros(len(t));I=lambda c:np.interp(t,u,c);P=np.c_[I(A[:,0]),I(A[:,1])];M=np.c_[I(N[:,0]),I(N[:,1])]
    for a in range(0,len(t),300):
        s=slice(a,a+300);x,z=P[s].min(0)-6;X,Z=P[s].max(0)+6;w,o=wmap(x,z,X,Z);V=np.array([at(w,o,P[s,0]+M[s,0]*d,P[s,1]+M[s,1]*d) for d in np.arange(o0,o1+.01,.1)]);out[s]=V.max(0)
    return t,out
def runs(t,v,th,gap=.7,mn=.6):
    on=v>th;R=[];a=None
    for i in range(len(t)):
        if on[i]:
            if a is None:a=t[i]
            b=t[i]
        elif a is not None and t[i]-b>gap:R.append((round(float(a),1),round(float(b),1)));a=None
    if a is not None:R.append((round(float(a),1),round(float(b),1)))
    return [r for r in R if r[1]-r[0]>=mn]
if __name__=='__main__':
    for nm,o0,o1 in(('centre',-.5,.6),('left',-3.6,-2.6),('right',2.8,3.6)):
        t,v=prof(o0,o1);print(nm,runs(t,v,16))
