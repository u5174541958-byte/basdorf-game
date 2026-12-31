# loose objects of the old map near a place: comps.py x z r [min height] ; prints size, place, colours, triangle count
import sys,os;sys.path.insert(0,'/home/claude/yd');os.chdir('/home/claude/yd')
import numpy as np,collections,pickle
from game import Part,parts,ground,M
os.chdir('/home/claude/rd')
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
_c={}
def part(k):
    if k not in _c:_c[k]=Part(k).mesh()
    return _c[k]
def objects(x,z,r,mats=(64,65,66,33,36,37,68,69),gap=.12):
    O=[]
    for i in range(int(np.floor((x-r)/153.6)),int(np.floor((x+r)/153.6))+1):
        for j in range(int(np.floor((z-r)/153.6)),int(np.floor((z+r)/153.6))+1):
            k=f'{i},{j}'
            if k not in M['chunks']:continue
            h=part(k)
            if h is None:continue
            V,N,mt,uv,col,ix=h;c=V[ix].mean(1);m=mt[ix[:,0]];s=np.flatnonzero((np.hypot(c[:,0]-x,c[:,2]-z)<r)&np.isin(m,mats))
            if not len(s):continue
            v=np.unique(ix[s]);q=np.round(V[v]/gap).astype(np.int64);_,g=np.unique(q,axis=0,return_inverse=True);g=g.ravel();mp=np.full(len(V),-1);mp[v]=g;t=mp[ix[s]];n=g.max()+1
            C=coo_matrix((np.ones(2*len(t)),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n));_,lb=connected_components(C,False);l=lb[t[:,0]]
            for a in np.unique(l):
                w=s[l==a];P=V[ix[w]].reshape(-1,3);lo,hi=P.min(0),P.max(0);y=ground((lo[0]+hi[0])/2,(lo[2]+hi[2])/2)[0];K=collections.Counter(map(tuple,col[ix[w][:,0]][:,:3].tolist()));O.append(dict(k=k,t=w,c=(lo+hi)/2,s=hi-lo,b=lo[1]-y,h=hi[1]-y,K=K,m=sorted(set(m[w].tolist()))))
    return O
if __name__=='__main__':
    x,z,r=map(float,sys.argv[1:4]);mh=float(sys.argv[4]) if len(sys.argv)>4 else .3
    for o in sorted(objects(x,z,r),key=lambda o:-o['h']):
        if o['h']>mh and max(o['s'][0],o['s'][2])<9:print(o['k'],'at',o['c'][[0,2]].round(2),'size',o['s'].round(2),'y %.2f..%.2f'%(o['b'],o['h']),'n',len(o['t']),'mat',o['m'],o['K'].most_common(3))
