# keep only the closing pieces that really close something: prune.py ROUNDS
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import pickle,subprocess,collections
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
R0,_=pickle.load(open('holes_rays.pkl','rb'));o=R0[:,:3].astype(np.float32);d=R0[:,3:6]-R0[:,:3];L=np.linalg.norm(d,axis=1);d=(d/L[:,None]).astype(np.float32)
def write(O):
    Tt=[];M=[];Cc=[];own=[]
    for i,p in enumerate(O):
        q=p['V'][p['t']];g=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);fl=(g*p['n']).sum(1)<0;q[fl]=q[fl][:,::-1];Tt.append(q);M+=[p['look'][0]]*len(q);Cc+=[p['look'][1:4]]*len(q);own+=[i]*len(q)
    T=np.concatenate(Tt);np.savez('patches.npz',T=T,M=np.array(M),C=np.array(Cc));return T,np.array(own)
O=pickle.load(open('patches.pkl','rb'));print('pieces',len(O))
for r in range(int(sys.argv[1])):
    T,own=write(O);s=rtcs.EmbreeScene();TriangleMesh(s,T.astype(np.float32));g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9
    q=s.run(o,d,output=1);p=q['primID'].astype(np.int64);h=(p>=0)&(q['tfar']<L+1.5);h&=(g[np.maximum(p,0)]*d).sum(1)<0;ben=np.bincount(own[p[h]],minlength=len(O))
    subprocess.run(['python3','holes.py','holes_p.pkl','patches.npz'],check=True);cost=np.zeros(len(O))
    for k in pickle.load(open('holes_p.pkl','rb')):
        if k[1]<0:cost[own[-1-k[1]]]+=k[8]+k[9]
    bld=np.array([x['b'] for x in O]);nb=bld.max()+1;Bn=np.bincount(bld,ben,nb);Cs=np.bincount(bld,cost,nb)
    drop=(ben==0)|(cost>.35*ben)
    # a house where the closing opens more than it closes keeps its old shape
    drop|=(Cs>.6*Bn)[bld]
    print('round',r,'benefit',int(ben.sum()),'cost',int(cost.sum()),'drop',int(drop.sum()),'of',len(O))
    if not drop.any():break
    O=[x for x,k in zip(O,drop) if not k]
write(O);pickle.dump(O,open('patches3.pkl','wb'));print('kept',len(O),'triangles',sum(len(x['t']) for x in O),'buildings',len({x['b'] for x in O}))
