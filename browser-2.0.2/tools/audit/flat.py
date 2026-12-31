# flat plates of the old town mesh that lie on the ground: material, size, place
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import collections,pickle
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
OUT=[]
for k in parts():
    d=load(k);Q=d['V'][d['I']].astype(np.float64);g=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);a=np.linalg.norm(g,axis=1);c=Q.mean(1);h=c[:,1]-ground(c[:,0],c[:,2]);m=(a>1e-6)&(g[:,1]/(a+1e-12)>.95)&(h<.14)&(h>-.06)&(d['P']!=3);t=np.flatnonzero(m)
    if not len(t):continue
    M=d['M'][d['I'][t,0]];K=np.rint(d['V'][d['I'][t]]*50).astype(np.int64);n=len(t);kk=np.concatenate([np.c_[K[:,i],M] for i in range(3)]);_,g_=np.unique(kk,axis=0,return_inverse=True);g_=g_.ravel();o=np.argsort(g_,kind='stable');tr=np.tile(np.arange(n),3)[o];gg=g_[o];s=gg[1:]==gg[:-1];x,y=tr[1:][s],tr[:-1][s];l=connected_components(coo_matrix((np.ones(len(x)),(x,y)),shape=(n,n)),directed=False)[1];A=np.bincount(l,a[t]/2)
    for q in np.flatnonzero(A>1.2):
        i=t[l==q];v0=d['I'][i,0];OUT.append((float(A[q]),k,int(d['M'][v0[0]]),tuple(int(v) for v in d['C'][v0[0]][:3]),int(d['P'][i[0]]),c[i].mean(0).round(1).tolist(),float(h[i].mean()),i.tolist(),int(d['I'][i[0],0]>=d['base'])))
OUT.sort(key=lambda r:-r[0]);pickle.dump(OUT,open('/home/claude/au/flat.pkl','wb'));C=collections.defaultdict(lambda:[0,0.])
for r in OUT:C[(r[2],r[4])][0]+=1;C[(r[2],r[4])][1]+=r[0]
print(len(OUT));print(sorted(((k,v[0],round(v[1])) for k,v in C.items()),key=lambda q:-q[2])[:40])
for r in OUT[:60]:print(round(r[0],1),r[1:7],r[8])
