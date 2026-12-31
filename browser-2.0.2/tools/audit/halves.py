# grey half panels in front of printed fence screens (material 35): one triangle of a panel each, left over in the old town mesh -> halves.pkl {part: [triangles]}
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import pickle,collections
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
from scipy.spatial import cKDTree
R={};n=0;c=collections.Counter()
for k in parts('n'):
    d=load(k,'n');M=d['M'][d['I'][:,0]];C=d['C'][d['I'][:,0]][:,:3];s=np.flatnonzero((M>=33)&(M<=39));t=np.flatnonzero((M==64)&(C==(122,124,126)).all(1)&(d['P']<2))
    if not len(s) or not len(t):continue
    T=d['V'][d['I']].astype(np.float64);K=cKDTree(T[s].reshape(-1,3));g=np.cross(T[t,1]-T[t,0],T[t,2]-T[t,0]);a=np.linalg.norm(g,axis=1)/2;q=K.query(T[t].reshape(-1,3))[0].reshape(-1,3).max(1)
    h=np.flatnonzero((q<.05)&(a>.4))
    if len(h):   # only where a printed face with the same facing lies right behind: the grey back of a sign is right and stays
        S=T[s];gs=np.cross(S[:,1]-S[:,0],S[:,2]-S[:,0]);gs/=np.linalg.norm(gs,axis=1)[:,None]+1e-12;ok=[]
        for i in h:
            nt=g[i]/(2*a[i]);c_=T[t[i]].mean(0);m=(gs@nt>.95);Q=S[m];pd=((c_-Q[:,0])*gs[m]).sum(1) if m.any() else np.zeros(0);m2=(pd>-.004)&(pd<.05);good=False
            for A in Q[m2]:
                e1,e2,w=A[1]-A[0],A[2]-A[0],c_-A[0];M2=np.array([[e1@e1,e1@e2],[e1@e2,e2@e2]]);u,v=np.linalg.solve(M2,[w@e1,w@e2])
                if u>-.02 and v>-.02 and u+v<1.02:good=True;break
            ok.append(good)
        h=t[h[np.array(ok)]]
    if len(h):R[k]=[int(v) for v in h];n+=len(h);c.update([k]*len(h))
print('grey half panels',n,'parts',len(R),c.most_common(6));pickle.dump(R,open('halves.pkl','wb'))
