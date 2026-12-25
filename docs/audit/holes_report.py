import numpy as np,pickle,collections,glob,sys
from scipy.spatial import cKDTree
W=pickle.load(open('/home/claude/v11/data/world.pkl','rb'));C=[];O=[]
for i,(n,k,s,ok,col,tri) in enumerate(W):
    for c,v in enumerate(tri[:2]):
        if v is None:continue
        p=v['p'].reshape(-1,3,3);C+=[p.mean(1),*[p[:,j] for j in range(3)]];O+=[np.full(len(p),i)]*4
C=np.concatenate(C);O=np.concatenate(O);T=cKDTree(C)
def report(R,top=40):
    if not len(R):print('no spots');return
    d,j=T.query(R[:,:3],k=1);o=O[j];g=collections.defaultdict(lambda:[0,0,None,0,9e9])
    for r,i in zip(R,o):
        q=g[i];w=r[3]*r[5]**2/1e4;q[0]+=1;q[1]+=r[3];q[3]+=w;q[4]=min(q[4],r[5])
        if q[2] is None or w>q[2][0]:q[2]=(w,r)
    L=sorted(g.items(),key=lambda t:-t[1][3]);print(len(R),'spots',len(L),'objects')
    for i,q in L[:top]:r=q[2][1];print(f"{q[3]:8.2f} {W[i][0][:44]:44s} {W[i][1]:10s} at {r[0]:.2f} {r[1]:.2f} {r[2]:.2f} from {r[6]:.1f}/{r[7]:.1f} dist {r[5]:.1f} spots {q[0]} mat {r[4]:.0f}")
if __name__=='__main__':
    R=np.concatenate([np.load(f) for f in glob.glob('/home/claude/v11/data/'+(sys.argv[1] if len(sys.argv)>1 else 'holes_[0-9]*.npy'))]);report(R,int(sys.argv[2]) if len(sys.argv)>2 else 40)
