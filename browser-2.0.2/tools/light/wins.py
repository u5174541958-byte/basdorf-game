# every window of the map in the order in which the game reads it: groups of corners that belong to one opening -> wins.pkl
import sys,os;sys.path.insert(0,'/home/claude/yd');os.chdir('/home/claude/yd')
import numpy as np,pickle
from game import Part,parts,ground
def groups(p):
    h=p.mesh()
    if h is None:return []
    V,N,mt,uv,col,ix=h;w=np.flatnonzero(mt==32)
    if not len(w):return []
    P=V[w]-np.array([p.x,p.y,p.z]);n=N[w];c=col[w].astype(float);u=uv[w];n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    T=np.stack([-n[:,2],np.zeros(len(w)),n[:,0]],1);l=np.linalg.norm(T,axis=1,keepdims=True);T=T/np.maximum(l,1e-9)          # cross(N,up)
    B=np.cross(T,n);B*=np.where(B[:,1:2]<0,-1,1);W=c[:,0]/255*6;H=c[:,1]/255*6;O=P-T*(u[:,:1]*W[:,None])-B*(u[:,1:2]*H[:,None])
    out=[];last=None
    for i in range(len(w)):
        k=(int(c[i,0]),int(c[i,1]),int(c[i,2]))
        if last is None or k!=last[1] or ((O[i]-last[0])**2).sum()>.01:out.append(dict(o=O[i]+np.array([p.x,p.y,p.z]),n=n[i],t=T[i],b=B[i],w=W[i],h=H[i],cell=k[2],q=1));last=(O[i],k)
        else:out[-1]['q']+=1
    return out
if __name__=='__main__':
    R={}
    for k in parts:
        for f in(0,1):R[k,f]=groups(Part(k,bool(f)))
    pickle.dump(R,open('/home/claude/lt/wins.pkl','wb'));import collections
    for f in(0,1):print('far' if f else 'near','windows',sum(len(v) for (k,g),v in R.items() if g==f),collections.Counter(min(q['q'],9) for (k,g),v in R.items() if g==f for q in v).most_common(6))
