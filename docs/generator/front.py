"""Front lines of the plots along a street, from the cadastre: a station s runs along the street, side 'L' or 'R' seen in its direction.
F=Front('Erlenstrasse',(-150,85),(94,134)); F('R',12.5) -> x,z on the plot line"""
import os,pickle,sys
from base import *
from pack import ground
CACHE=DATA+'parcels.pkl'
def parcels_():
    if not os.path.exists(CACHE):
        sys.path.insert(0,ROOT+'zone')
        from photos import parcels
        pickle.dump(parcels(),open(CACHE,'wb'))
    return [np.asarray(q,float) for n,R in pickle.load(open(CACHE,'rb')) for q in R]
def _key(n):return n.lower().replace('ß','ss').replace('ä','ae').replace('ö','oe').replace('ü','ue').replace('str.','strasse')
_E=None
def edges():
    global _E
    if _E is None:
        A=[];B=[]
        for q in parcels_():A.append(q);B.append(np.roll(q,-1,0))
        _E=(np.concatenate(A),np.concatenate(B))
    return _E
def line(name,a,b):
    """centre line of the street between two places"""
    import heapq
    G={}
    for g,w,k,n,i in roads():
        if n and _key(n)==_key(name):
            g=np.asarray(g,float)
            for p,q in zip(g[:-1],g[1:]):
                p,q=tuple(p.round(2)),tuple(q.round(2));d=math.dist(p,q);G.setdefault(p,{})[q]=d;G.setdefault(q,{})[p]=d
    N=list(G);s=min(N,key=lambda p:math.dist(p,a));e=min(N,key=lambda p:math.dist(p,b));D={s:0};pr={};h=[(0,s)]
    while h:
        d,p=heapq.heappop(h)
        if p==e:break
        if d>D[p]:continue
        for q,l in G[p].items():
            if d+l<D.get(q,1e9):D[q]=d+l;pr[q]=p;heapq.heappush(h,(d+l,q))
    o=[e]
    while o[-1]!=s:o.append(pr[o[-1]])
    return np.array(o[::-1])
class Front:
    def __init__(s,name=None,a=None,b=None,pts=None,lo=2.2,hi=16.,near={}):
        g=np.asarray(pts,float) if pts is not None else line(name,a,b);d=np.r_[0,np.cumsum(np.hypot(*np.diff(g,axis=0).T))];s.L=d[-1];s.g,s.d=g,d;s.S=np.arange(0,s.L+.01,.25);s.C=np.c_[np.interp(s.S,d,g[:,0]),np.interp(s.S,d,g[:,1])];k=np.exp(-.5*(np.arange(-16,17)/8)**2);k/=k.sum()
        t=np.gradient(np.c_[[np.convolve(np.pad(s.C[:,i],16,'edge')+0,k,'valid') for i in(0,1)]].T,axis=0);t/=np.hypot(*t.T)[:,None]+1e-9;s.t=t;s.o={};A,B=edges();m=(np.minimum(A,B)<s.C.max(0)+hi).all(1)&(np.maximum(A,B)>s.C.min(0)-hi).all(1);A,B=A[m],B[m];W=B-A
        for sd,sg in(('L',-1),('R',1)):
            n=np.c_[t[:,1],-t[:,0]]*sg;o=np.full(len(s.S),np.nan)
            for i,(c,v) in enumerate(zip(s.C,n)):
                k=v[0]*W[:,1]-v[1]*W[:,0];ok=np.abs(k)>.3*np.hypot(*W.T);kk=np.where(ok,k,1);q=A-c;r=(q[:,0]*W[:,1]-q[:,1]*W[:,0])/kk;u=(q[:,0]*v[1]-q[:,1]*v[0])/kk;h=r[ok&(u>=0)&(u<=1)&(r>lo)&(r<hi)]
                if len(h):o[i]=h.min()
            s.o[sd]=o
        s.n={'L':np.c_[-t[:,1],t[:,0]],'R':np.c_[t[:,1],-t[:,0]]}
    def __call__(s,sd,u,off=0.):
        """point on the plot line; off>0 = further away from the street"""
        o=s.o[sd];k=np.flatnonzero(~np.isnan(o));d=np.interp(u,s.S[k],o[k]) if len(k) else 5.
        i=int(np.clip(round(u/.25),0,len(s.S)-1));return s.C[i]+s.t[i]*(u-s.S[i])+s.n[sd][i]*(d+off)
    def at(s,x,z):
        """station and side of a place"""
        i=int(np.argmin(np.hypot(*(s.C-(x,z)).T)));v=np.array((x,z))-s.C[i];return s.S[i]+float(v@s.t[i]),'R' if v@s.n['R'][i]>0 else 'L',abs(float(v@s.n['R'][i]))
    def poly(s,sd,u0,u1,off=0.,tol=.12):
        """plot line between two stations as few straight pieces"""
        S=np.unique(np.r_[u0,s.S[(s.S>u0)&(s.S<u1)],u1]);P=np.array([s(sd,u,off) for u in S])
        def rdp(i,j):
            if j-i<2:return [j]
            v=P[j]-P[i];l=np.hypot(*v)+1e-9;d=np.abs((P[i+1:j]-P[i])@np.array((-v[1],v[0]))/l);k=int(d.argmax())
            return [j] if d[k]<tol else rdp(i,i+1+k)+rdp(i+1+k,j)
        return P[[0]+rdp(0,len(P)-1)]
