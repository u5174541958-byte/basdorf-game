"""halves of rectangles: a right-angled triangle whose long side touches nothing"""
import sys,pickle,ctypes,numpy as np
from scipy.spatial import cKDTree
W=pickle.load(open('/home/claude/v10/data/world.pkl','rb'));C=ctypes.CDLL('/home/claude/v10/audit/a.so');f4=np.ctypeslib.ndpointer(np.float32,flags='C');i4=np.ctypeslib.ndpointer(np.int32,flags='C');C.nearest.argtypes=[f4,ctypes.c_int,f4,ctypes.c_int,f4,i4];R=[]
for n,k,s,ok,col,tri in W:
    if k in('marking','rail','cars'):continue
    v=[t.reshape(-1) for t in tri if t is not None and len(t)]
    if not v:continue
    P=np.concatenate([a['p'][:len(a)//3*3].reshape(-1,3,3) for a in v]).astype(np.float32);M=np.concatenate([a['m'][:len(a)//3*3].reshape(-1,3)[:,0] for a in v]);e=P[:,[1,2,0]]-P;l=np.linalg.norm(e,axis=2);j=l.argmax(1);q=np.arange(len(P));L=l[q,j];a,b=l[q,(j+1)%3],l[q,(j+2)%3];area=np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)/2
    m=np.nonzero((np.abs(a*a+b*b-L*L)<.05*L*L)&(np.minimum(a,b)>.35)&(area>.25))[0]
    if not len(m):continue
    mid=(P[m,j[m]]+P[m,(j[m]+1)%3])/2;t=cKDTree(P.mean(1));bad=[]
    # partner with the same long side first, exact distance for the rest
    key=lambda p,q_:tuple(sorted((tuple(np.round(p*50).astype(int)),tuple(np.round(q_*50).astype(int)))))
    S={}
    for i in range(len(P)):
        for h in range(3):S.setdefault(key(P[i,h],P[i,(h+1)%3]),[]).append(i)
    for x,i in enumerate(m):
        if len(S[key(P[i,j[i]],P[i,(j[i]+1)%3])])>1:continue
        g=P[np.arange(len(P))!=i];d=np.zeros(3,np.float32);w=np.zeros(3,np.int32);p0,p1=P[i,j[i]],P[i,(j[i]+1)%3];Q=np.array([p0+(p1-p0)*f for f in(.3,.5,.7)],np.float32);C.nearest(np.ascontiguousarray(g).ravel(),len(g),Q.ravel(),3,d,w)
        if (d>.06).all():bad.append(i)
    if bad:c=P[bad].mean((0,1));R.append((n,len(bad),round(float(area[bad].sum()),1),c.round(1).tolist(),sorted(set(M[bad].tolist()))))
R=[r for r in R if max(abs(r[3][0]),abs(r[3][2]))<560];R.sort(key=lambda r:-r[2]);print(len(R))
for r in R[:60]:print(*r)
