# which walls and roofs of the official models have no visible surface in the game: cover.py -> cover.pkl
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import pickle,collections,time
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
import mapbox_earcut as earcut
B=pickle.load(open('/home/claude/au/lod2.pkl','rb'));t0=time.time()
def scene(GEO='n',skip=()):
    T=[];N=[];M=[];C=[];K=[]
    for k in parts(GEO):
        if k in skip:continue
        d=load(k,GEO);Q=d['V'][d['I']];g=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);a=np.linalg.norm(g,axis=1);m=(d['P']<2)&(a>1e-7);t=np.flatnonzero(m);T.append(Q[t].astype(np.float32));N.append((g[t]/a[t,None]).astype(np.float32));M.append(d['M'][d['I'][t,0]]);C.append(d['C'][d['I'][t,0]][:,:3]);K+=[(k,len(t),t)]
    T=np.concatenate(T);sc=rtcs.EmbreeScene();TriangleMesh(sc,T);return sc,T,np.concatenate(N),np.concatenate(M),np.concatenate(C),K
def plane(P):
    n=np.zeros(3);c=P.mean(0)
    for a,b in zip(P,np.roll(P,-1,0)):n+=np.cross(a-c,b-c)
    l=np.linalg.norm(n);return n/l if l>1e-9 else n,l/2
def tri(R):
    """triangles of a polygon with holes in 3D"""
    n,a=plane(R[0]);ax=int(np.argmax(np.abs(n)));ij=[i for i in range(3) if i!=ax];V=np.concatenate(R);e=np.cumsum([len(r) for r in R]).astype(np.uint32);t=earcut.triangulate_float64(V[:,ij].astype(np.float64),e).reshape(-1,3);return V,t,n,a
_h=np.array([[(i*.7548776662)%1,(i*.5698402910)%1] for i in range(1,8001)])
def samples(V,t,st=.5):
    """points spread evenly over the polygon, about one per st x st"""
    A=np.linalg.norm(np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]),axis=1)/2;S=A.sum()
    if S<1e-4:return []
    n=int(np.clip(np.ceil(S/st/st),3,7000));k=np.minimum(np.searchsorted(np.cumsum(A)/S,(np.arange(n)+.5)/n),len(A)-1);u,v=_h[:n,0],_h[:n,1];m=u+v>1;u=np.where(m,1-u,u);v=np.where(m,1-v,v);T=V[t[k]];P=T[:,0]+(T[:,1]-T[:,0])*u[:,None]+(T[:,2]-T[:,0])*v[:,None];return [(p,S/n) for p in P]
if __name__=='__main__':
    sc,T,N,M,C,K=scene();print('triangles',len(T),round(time.time()-t0),'s')
    # official shells with outward normals: the ground polygon tells the inside
    LT=[];LI=[];SF=[]
    for bi,b in enumerate(B):
        for si,(k,R) in enumerate(b['S']):
            R=[r*1.0 for r in R]
            for r in R:r[:,1]-=62.
            try:V,t,n,a=tri(R)
            except Exception as e:continue
            if a<.05 or not len(t):continue
            SF.append([bi,si,k,V,t,n,a]);LT.append(V[t]);LI+=[len(SF)-1]*len(t)
    LT=np.concatenate(LT).astype(np.float32);LI=np.array(LI);ls=rtcs.EmbreeScene();TriangleMesh(ls,LT);BI=np.array([s[0] for s in SF]);print('official surfaces',len(SF),round(time.time()-t0),'s')
    def inside(P,me=None):
        """point inside an official solid: number of crossings upwards per building"""
        n=len(P);o=P.astype(np.float32).copy();cnt=[collections.Counter() for _ in range(n)];al=np.arange(n);d=np.tile(np.array([0.0011,1.,.0007],np.float32),(n,1))
        for _ in range(12):
            if not len(al):break
            r=ls.run(o[al],d[al],output=1);h=r['primID']>=0
            for i,p in zip(al[h],r['primID'][h]):cnt[i][int(BI[LI[p]])]+=1
            o[al[h]]+=d[al[h]]*(r['tfar'][h]+.002)[:,None];al=al[h]
        return [{b for b,c in q.items() if c%2} for q in cnt]
    # outward direction of every surface
    c=[]
    for s in SF:
        w=samples(s[3],s[4],2.);c.append(w[len(w)//2][0])
    c=np.array(c);n=np.array([s[5] for s in SF]);I1=inside(c+n*.08);flip=np.array([s[0] in q for s,q in zip(SF,I1)]);n[flip]*=-1;print('turned',int(flip.sum()),round(time.time()-t0),'s')
    P=[];Wt=[];S=[]
    for i,s in enumerate(SF):
        if s[2]=='G':continue
        for p,w in samples(s[3],s[4]):P.append(p);Wt.append(w);S.append(i)
    P=np.array(P);Wt=np.array(Wt);S=np.array(S);NN=n[S];print('samples',len(P),round(time.time()-t0),'s')
    ins=inside(P+NN*.4);other=np.array([len(q-{SF[s][0]})>0 for q,s in zip(ins,S)]);low=P[:,1]<ground(P[:,0],P[:,2])+.25
    o=(P+NN*1.6).astype(np.float32);d=(-NN).astype(np.float32);rest=np.full(len(P),3.0);cov=np.zeros(len(P),bool);who=np.full(len(P),-1);al=np.flatnonzero(~other&~low);back=np.zeros(len(P),bool)
    for _ in range(8):
        if not len(al):break
        r=sc.run(o[al],d[al],output=1);h=(r['primID']>=0)&(r['tfar']<rest[al]);p=r['primID'][h];i=al[h];f=(d[i]*N[p]).sum(1)<0;cov[i[f]]=True;who[i[f]]=p[f];back[i[~f]]=True;t=r['tfar'][h][~f]+.003;j=i[~f];o[j]+=d[j]*t[:,None];rest[j]-=t;al=j
    print('covered',round(cov.sum()/max(1,(~other&~low).sum())*100,1),'% of',int((~other&~low).sum()),round(time.time()-t0),'s')
    pickle.dump(dict(SF=SF,n=n,P=P,W=Wt,S=S,other=other,low=low,cov=cov,who=who,back=back),open('/home/claude/au/cover.pkl','wb'))
    A=collections.defaultdict(lambda:[0.,0.,0.])
    for i in range(len(P)):
        if other[i] or low[i]:continue
        q=A[S[i]];q[0]+=Wt[i];q[1]+=0 if cov[i] else Wt[i];q[2]+=Wt[i] if back[i] and not cov[i] else 0
    bad=[(i,q) for i,q in A.items() if q[1]>.8 and q[1]/q[0]>.25];bb=collections.defaultdict(lambda:[0.,0.])
    for i,q in bad:bb[SF[i][0]][0 if SF[i][2]=='W' else 1]+=q[1]
    print('open surfaces',len(bad),'walls',sum(SF[i][2]=='W' for i,_ in bad),'roofs',sum(SF[i][2]=='R' for i,_ in bad),'buildings',len(bb))
    L=sorted(((round(w+r),round(w,1),round(r,1),b,B[b]['ad'],((B[b]['lo']+B[b]['hi'])/2).round(1).tolist()) for b,(w,r) in bb.items()),reverse=True)
    for q in L[:40]:print(q)
    pickle.dump(L,open('/home/claude/au/openb.pkl','wb'))
