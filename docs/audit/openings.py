"""Windows and doors that a roof or wall covers, and openings without a wall behind them."""
import sys,pickle,numpy as np,collections
sys.path.insert(0,'/home/claude/v11/gen')
def hit(o,d,L,T,chunk=4000):
    """first hit distance of rays o+t*d, t<L against triangles T (n,3,3); inf when free"""
    a=T[:,0];e1=T[:,1]-a;e2=T[:,2]-a;r=np.full(len(o),np.inf);w=np.full(len(o),-1)
    for i in range(0,len(o),chunk):
        O,D=o[i:i+chunk,None],d[i:i+chunk,None];p=np.cross(D,e2[None]);det=(e1[None]*p).sum(-1);ok=np.abs(det)>1e-9;inv=np.where(ok,1/np.where(ok,det,1),0);s=O-a[None];u=(s*p).sum(-1)*inv;q=np.cross(s,e1[None]);v=(D*q).sum(-1)*inv;t=(e2[None]*q).sum(-1)*inv
        t=np.where(ok&(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001)&(t>1e-4)&(t<L),t,np.inf);r[i:i+chunk]=t.min(1);w[i:i+chunk]=t.argmin(1)
    return r,w
def openings(P,O,K,M,kinds):
    """P triangles, O object, K class, M material -> list of (triangle ids, centre, normal, share covered, wall behind, roof hits, distance of a panel that lies right in front)"""
    b=np.array([k in('building','structure') for k in kinds]);w=np.nonzero((K==2)&(M==32)&b[O])[0];s=np.nonzero((K==0)&b[O]&(M!=69)&(M!=76))[0];c=P[s].mean(1);lo=P[s].min(1);hi=P[s].max(1)
    out=[];G=collections.defaultdict(list)
    for t in w:G[int(O[t])].append(int(t))
    cell=collections.defaultdict(list);C=6.
    for n,(l,h) in enumerate(zip(lo,hi)):
        for x in range(int(np.floor((l[0]-1.3)/C)),int(np.floor((h[0]+1.3)/C))+1):
            for z in range(int(np.floor((l[2]-1.3)/C)),int(np.floor((h[2]+1.3)/C))+1):cell[x,z].append(n)
    cell={k:np.array(v) for k,v in cell.items()}
    for o,l in G.items():
        i=0
        while i<len(l):
            pair=[l[i]]
            if i+1<len(l) and l[i+1]==l[i]+1 and len({tuple(v) for t in l[i:i+2] for v in P[t].round(3).tolist()})==4:pair.append(l[i+1])
            i+=len(pair);V=P[pair].reshape(-1,3);a,b_=V.min(0),V.max(0);m=(a+b_)/2;N=np.cross(P[pair[0],1]-P[pair[0],0],P[pair[0],2]-P[pair[0],0]);N/=np.linalg.norm(N)+1e-9
            U=np.unique(V.round(3),axis=0);pts=np.vstack([m[None],m+(U-m)*.72]);k=cell.get((int(np.floor(m[0]/C)),int(np.floor(m[2]/C))))
            if k is None:out.append((pair,m,N,0.,0.,0,0.));continue
            T=P[s[k]];f,wh=hit(pts+N*.03,np.tile(N,(len(pts),1)),1.1,T);g,_=hit(pts+N*.06,np.tile(-N,(len(pts),1)),.30,T);nn=np.cross(T[wh,1]-T[wh,0],T[wh,2]-T[wh,0]);slope=np.abs(nn[:,1])/(np.linalg.norm(nn,axis=1)+1e-9);roof=int((np.isfinite(f)&(slope>.25)&(slope<.97)).sum());e,we=hit(pts+N*.0015,np.tile(N,(len(pts),1)),.10,T);pn=np.cross(T[we,1]-T[we,0],T[we,2]-T[we,0]);par=np.isfinite(e)&((pn@N)/(np.linalg.norm(pn,axis=1)+1e-9)>.93);veil=float(np.median(e[par])+.0015) if par.mean()>=.6 else 0.;out.append((pair,m,N,float(np.isfinite(f).mean()),float(np.isfinite(g).mean()),roof,veil))
    return out
if __name__=='__main__':
    W=pickle.load(open('/home/claude/v11/data/world.pkl','rb'));P=[];O=[];K=[];M=[]
    for i,o in enumerate(W):
        for k,v in enumerate(o[5]):
            if v is None or not len(v):continue
            v=v.reshape(-1);n=len(v)//3;P.append(v['p'][:n*3].reshape(-1,3,3).astype(float));O.append(np.full(n,i));K.append(np.full(n,k));M.append(v['m'][:n*3:3])
    P,O,K,M=map(np.concatenate,(P,O,K,M));R=openings(P,O,K,M,[o[1] for o in W]);print(len(R),'openings')
    x=[r for r in R if r[5]>=2 and not W[O[r[0][0]]][3]];print('crossed by a roof',len(x));[print(' ',W[O[r[0][0]]][0],r[1].round(1).tolist(),r[5]) for r in x[:12]];y=[r for r in R if r[3]>.99 and not W[O[r[0][0]]][3]];print('completely hidden',len(y))
    c=[r for r in R if r[3]>=.4];p=[r for r in R if 0<r[3]<.4];h=[r for r in R if r[4]<.5];print('covered',len(c),'touched',len(p),'no wall behind',len(h))
    for n,l in(('covered',c),('no wall',h)):
        for r in l[:14]:print(n,W[O[r[0][0]]][0],r[1].round(1).tolist(),'share',round(r[3],2),'wall',round(r[4],2))
    z=[r for r in R if r[6]>0];print('right behind a panel',len(z))
    for r in z[:60]:print('  ',W[O[r[0][0]]][0],r[1].round(1).tolist(),round(r[6]*1000),'mm')
