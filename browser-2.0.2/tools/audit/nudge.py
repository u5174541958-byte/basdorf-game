# moves thin panels out of the surface they lie in: nudge.py [n|f] -> nudge_<kind>.pkl  {part: (vertex count, [vertex], [[dx,dy,dz] in 5 mm])}
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import pickle,collections,time
import coplanar as CO
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
KIND=sys.argv[1] if len(sys.argv)>1 else 'n';NEAR=.0025 if KIND=='n' else .004;GAP=.0125 if KIND=='n' else .035
CO.MM=NEAR*1000
def comps(d,t,look,N):
    """triangles of one plane, one look, sharing corners"""
    V=np.rint(d['V'][d['I'][t]]*200).astype(np.int64);n=len(t);nq=np.rint(N*60).astype(np.int64);pl=np.rint((N*d['V'][d['I'][t,0]]).sum(1)*60).astype(np.int64)
    K=np.concatenate([np.c_[V[:,i],nq,look] for i in range(3)]);_,g=np.unique(K,axis=0,return_inverse=True);g=g.ravel();o=np.argsort(g,kind='stable');tr=np.tile(np.arange(n),3)[o];gg=g[o];s=gg[1:]==gg[:-1];a,b=tr[1:][s],tr[:-1][s];return connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n)),directed=False)[1]
if __name__=='__main__':
    t0=time.time();OUT={};stat=collections.Counter()
    def area(X,d,t,look,M,C):
        T=X[d['I'][t]];g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);a=np.linalg.norm(g,axis=1)+1e-12;p=[p for p in CO.cop(T,g/a[:,None],look,MM=NEAR*1000) if p[2]*p[3]>=.002 and (M[p[0]]!=M[p[1]] or np.abs(C[p[0]]-C[p[1]]).sum()>14)];return sum(q[2]*q[3] for q in p),p
    tot=[0,0]
    for k in parts(KIND):
        d=load(k,KIND);X=d['V'].astype(np.float64);X0=X.copy();Q=X[d['I']];g=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);a=np.linalg.norm(g,axis=1);t=np.flatnonzero((d['P']<2)&(a>1e-6));v0=d['I'][t,0];M=d['M'][v0].astype(np.int64);C=d['C'][v0][:,:3].astype(np.int64);look=((M<<24)|(C[:,0]>>3<<16)|(C[:,1]>>3<<8)|(C[:,2]>>3));best,prs=area(X,d,t,look,M,C);first=best
        for p in prs:stat[('m',*sorted((int(M[p[0]]),int(M[p[1]]))))]+=p[2]*p[3]
        if best<.002:continue
        tot[0]+=first
        for it in range(8):
            T=X[d['I'][t]];g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);a=np.linalg.norm(g,axis=1)+1e-12;N=g/a[:,None];A=a/2;gap=GAP*(1 if it<4 else (.8,1.5,.6,2.)[it-4])
            cp=comps(dict(V=X,I=d['I']),t,look,N);ar=np.bincount(cp,A);E={}
            for i,j,s,_ in prs:
                a_,b_=cp[i],cp[j]
                if a_==b_:continue
                top,low_,ti,li=(a_,b_,i,j) if (ar[a_],a_)<(ar[b_],b_) else (b_,a_,j,i);sep=float(((T[ti].mean(0)-T[li][0])*N[li]).sum());E[(top,low_)]=min(E.get((top,low_),1e9),sep)
            off=collections.defaultdict(float)
            for _ in range(12):
                ch=False
                for (u,l),sep in E.items():
                    w=off[l]+gap-sep
                    if w>off[u]+1e-6 and w<.09:off[u]=w;ch=True
                if not ch:break
            mv={c:o for c,o in off.items() if o>.002}
            if not mv:break
            D={};Vq=np.rint(T*200).astype(np.int64);low=collections.defaultdict(set)
            for (u,l) in E:low[u].add(l)
            ct=collections.defaultdict(list)
            for i,c in enumerate(cp):
                if c in mv:ct[c].append(i)
            byp=collections.defaultdict(list);need={tuple(Vq[i,j]) for c in ct for i in ct[c] for j in range(3)}
            for j in range(3):
                for i,q in enumerate(map(tuple,Vq[:,j])):
                    if q in need:byp[q].append((i,j))
            for c,l in ct.items():
                n=N[l[0]];o=n*mv[c]
                for i in l:
                    for j in range(3):
                        D[(i,j)]=o.copy()
                        for i2,j2 in byp[tuple(Vq[i,j])]:
                            if i2==i or cp[i2]==c or cp[i2] in low[c]:continue
                            if abs((N[i2]*n).sum())<.35 and M[i2]==M[i]:q=D.get((i2,j2),np.zeros(3));e=o-(q*n).sum()*n;D[(i2,j2)]=q+(e if (e*n).sum()>0 else 0)
            Y=X.copy();vi={int(d['I'][t[i],j]):o for (i,j),o in D.items()};ix=np.array(list(vi));Y[ix]=np.rint((Y[ix]+np.array([vi[v] for v in ix]))*200)/200;now,p2=area(Y,d,t,look,M,C)
            if now<best-.0005:X=Y;best=now;prs=p2;stat['things']+=len(mv)
            elif it<4:continue
            if best<.002:break
        tot[1]+=best;dq=np.rint((X-X0)*200).astype(int);ix=np.flatnonzero(np.abs(dq).sum(1));dq=dq[ix]
        if len(ix):OUT[k]=(len(d['V']),ix,dq);stat['parts']+=1;stat['vertices']+=len(ix)
    print('area before',round(float(tot[0]),1),'after',round(float(tot[1]),1),'m2')
    pickle.dump(OUT,open(f'nudge_{KIND}.pkl','wb'));print(KIND,{k:round(float(v),1) for k,v in stat.most_common(34)},round(time.time()-t0),'s')
