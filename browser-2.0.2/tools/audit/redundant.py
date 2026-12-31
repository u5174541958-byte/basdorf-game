# repairs that lie exactly on a proper surface of the town: they would fight with it -> redundant.pkl (indices into fixall.npz)
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import pickle,collections
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
F=np.load('fixall.npz');T=F['T'].astype(np.float64);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(g,axis=1)/2;N=g/(2*A[:,None]+1e-12)
NP=len(np.load('patches.npz')['T']);cell=np.floor(T.mean(1)[:,[0,2]]/153.6).astype(int);bad=np.zeros(len(T));_h=np.array([[(i*.7548776662+.5)%1,(i*.5698402910+.5)%1] for i in range(60)]);u,v=_h.T;m=u+v>1;u=np.where(m,1-u,u);v=np.where(m,1-v,v)
ND=pickle.load(open('nudge_n.pkl','rb'));HID={k:np.array(sorted(v),int) for k,v in pickle.load(open('extra_fix.pkl','rb'))['hide'].items()}
for k in parts('n'):
    a,b=map(int,k.split(','));I=np.flatnonzero((cell[:,0]==a)&(cell[:,1]==b))
    if not len(I):continue
    d=load(k,'n');V=d['V'].astype(np.float64)
    if k in ND:_,ix,dq=ND[k];V[ix]+=dq*.005
    keep=d['P']<2
    if k in HID and len(HID[k]):keep[HID[k]]=False      # what goes does not count
    Q=V[d['I']][keep];gg=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);a_=np.linalg.norm(gg,axis=1);ok=a_>1e-7;Q=Q[ok];NN=gg[ok]/a_[ok,None]
    P=T[I][:,None,0]+(T[I][:,1]-T[I][:,0])[:,None]*u[None,:,None]+(T[I][:,2]-T[I][:,0])[:,None]*v[None,:,None];n=np.repeat(N[I],60,0);P=P.reshape(-1,3);hit=np.zeros(len(P),bool)
    # several faces can lie in one plane: look at each facing separately
    for s in range(2):
        for ax in range(3):
            sel=(np.abs(NN).argmax(1)==ax)&((NN[np.arange(len(NN)),ax]>0)==(s==0))
            if sel.sum()<1:continue
            sc=rtcs.EmbreeScene();TriangleMesh(sc,Q[sel].astype(np.float32));r=sc.run((P+n*.05).astype(np.float32),(-n).astype(np.float32),output=1);j=r['primID'];o=(j>=0)&(abs(r['tfar']-.05)<.006);f=np.zeros(len(P),bool);f[o]=(NN[sel][j[o]]*n[o]).sum(1)>.985;hit|=f
    bad[I]=hit.reshape(-1,60).mean(1)
R=np.flatnonzero(bad>.25);print('repairs',len(T),'closing',NP,'lying on a proper face',len(R),'of them closing',int((R<NP).sum()),'area',round(float(A[R].sum()),1),'m2');print(collections.Counter((int(F['M'][i]),tuple(F['C'][i].tolist())) for i in R).most_common(8));key=lambda t:tuple(np.rint(np.r_[t.mean(0)*50,np.cross(t[1]-t[0],t[2]-t[0])*20]).astype(int));pickle.dump((R,bad,{key(T[i]) for i in R if i>=NP}),open('redundant.pkl','wb'))
