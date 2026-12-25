"""walls that end above the ground with nothing below them"""
import sys,pickle,ctypes,json,numpy as np,collections
sys.path.insert(0,'/home/claude/v10/gen')
from pack import ground
C=ctypes.CDLL('/home/claude/v10/audit/a.so');f4=np.ctypeslib.ndpointer(np.float32,flags='C');i4=np.ctypeslib.ndpointer(np.int32,flags='C');C.nearest.argtypes=[f4,ctypes.c_int,f4,ctypes.c_int,f4,i4]
def hanging(objs,lim=560):
    """objs: (name,kind,P[n,3,3],M[n]) of the detailed faces; returns name,x,y,z,height above ground,length"""
    R=[];box=[(o,o[2].min((0,1)),o[2].max((0,1))) for o in objs if len(o[2])]
    for o,lo,hi in box:
        if o[1] not in('building','structure') or max(abs(lo[0]),abs(lo[2]))>lim:continue
        P,M=o[2],o[3];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);a=np.linalg.norm(n,axis=1);w=np.nonzero((np.abs(n[:,1])<.2*a)&(a>.8)&(M<26))[0]
        if not len(w):continue
        Q=[];L=[]
        for i in w:
            t=P[i]
            for k in range(3):
                p,q,c=t[k],t[(k+1)%3],t[(k+2)%3];d=q-p;h=np.hypot(d[0],d[2])
                if h<.5:continue
                u=((c-p)[[0,2]]@d[[0,2]])/h**2
                if c[1]<=p[1]+d[1]*u+.02:continue                       # the face is below this edge
                for f in(.2,.5,.8):Q.append(p+d*f);L.append(h/3)
        if not Q:continue
        Q=np.array(Q,np.float32);L=np.array(L);g=ground(Q[:,0],Q[:,2]);m=(Q[:,1]>g+.28)&(Q[:,1]<g+2.2)
        if not m.any():continue
        Q,L,g=Q[m],L[m],g[m];near=np.concatenate([b[0][2] for b in box if (b[1]<Q.max(0)+.5).all() and (b[2]>Q.min(0)-.5).all()]);q=(Q-np.array((0,.17,0),np.float32)).astype(np.float32);d=np.zeros(len(q),np.float32);k=np.zeros(len(q),np.int32);C.nearest(np.ascontiguousarray(near,np.float32).ravel(),len(near),np.ascontiguousarray(q).ravel(),len(q),d,k)
        b=d>.15
        if b.any() and L[b].sum()>.45:R.append((o[0],*[round(float(v),2) for v in Q[b].mean(0)],round(float((Q[b][:,1]-g[b]).mean()),2),round(float(L[b].sum()),1)))
    return R
if __name__=='__main__':
    W=pickle.load(open('/home/claude/v10/data/world.pkl','rb'));O=[]
    for n,k,s,ok,col,tri in W:
        v=[t.reshape(-1) for j,t in enumerate(tri) if t is not None and len(t) and j==0]
        if k in('marking','rail') or not v:continue
        v=np.concatenate(v);m=len(v)//3;O.append((n,k,v['p'][:m*3].reshape(-1,3,3).astype(np.float32),v['m'][:m*3].reshape(-1,3)[:,0]))
    R=hanging(O);R.sort(key=lambda r:-r[5]);print(len(R));json.dump(R,open('/home/claude/v10/data/hanging.json','w'))
    for r in R[:70]:print(*r)
