"""house parts that stick out into the air: far above the own roof or far outside the own outline"""
import sys,pickle,numpy as np,cv2
sys.path.insert(0,'/home/claude/v10/gen')
def find(W,B,skip=()):
    ID={b['id'][-9:]:b for b in B};out=[]
    for i,o in enumerate(W):
        n,k,s,ok,col,tri=o
        b=ID.get(n.split()[-1]) if k=='building' else None
        if b is None:continue
        R=[]
        for p in b['R']:
            p=np.asarray(p,float);m=np.zeros(3)
            for j in range(1,len(p)-1):m+=np.cross(p[j]-p[0],p[j+1]-p[0])
            if abs(m[1])>1e-3:R.append((p,m/np.linalg.norm(m)))
        if not R:continue
        P=[t['p'].reshape(-1,3,3) for c,t in enumerate(tri) if t is not None and len(t) and c<2]
        if not P:continue
        P=np.concatenate(P);V=P.reshape(-1,3);top=np.full(len(V),-99.);dist=np.full(len(V),99.)
        for p,m in R:
            q=p[:,[0,2]].astype(np.float32).reshape(-1,1,2);d=np.array([-cv2.pointPolygonTest(q,(float(v[0]),float(v[2])),True) for v in V]);y=p[0][1]-(m[0]*(V[:,0]-p[0][0])+m[2]*(V[:,2]-p[0][2]))/m[1];y=np.clip(y,p[:,1].min()-.6,p[:,1].max());t=d<1.0;top[t]=np.maximum(top[t],y[t]);dist=np.minimum(dist,d)
        ymax=max(p[:,1].max() for p,_ in R);bad=(V[:,1]-top>2.55)&(top>-90)|(dist>1.35)&(V[:,1]>min(p[:,1].min() for p,_ in R)+.4)
        T=np.flatnonzero(bad.reshape(-1,3).any(1))
        if len(T):j=T[0];w=np.argmax(bad.reshape(-1,3)[j]);v=P[j][w];out.append((n,len(T),v.round(2).tolist(),round(float(v[1]-top[j*3+w]),2),round(float(dist[j*3+w]),2)))
    return out
if __name__=='__main__':
    from ground import lod2
    W=pickle.load(open('/home/claude/v10/data/world.pkl','rb'));r=find(W,lod2());print(len(r))
    for q in r[:70]:print(*q)
