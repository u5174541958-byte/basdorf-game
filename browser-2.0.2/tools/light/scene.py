# ray tests against the whole town as the game draws it (geometry dump of the audit)
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import collections,pickle
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
class Town:
    def __init__(s,kinds=(0,1)):
        T=[];M=[];C=[];N=[]
        for k in parts('n'):
            d=load(k,'n');m=np.isin(d['P'],kinds);I=d['I'][m];T.append(d['V'][I].astype(np.float32));M.append(d['M'][I[:,0]]);C.append(d['C'][I[:,0]]);N.append(d['N'][I[:,0]])
        s.T=np.concatenate(T);s.M=np.concatenate(M);s.C=np.concatenate(C);s.N=np.concatenate(N).astype(np.float32);g=np.cross(s.T[:,1]-s.T[:,0],s.T[:,2]-s.T[:,0]);s.G=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
        s.S=rtcs.EmbreeScene();TriangleMesh(s.S,s.T)
    def ray(s,o,d,mx=60.):
        """first hit: distance (inf if none within mx) and triangle"""
        o=np.atleast_2d(np.asarray(o,np.float32));d=np.atleast_2d(np.asarray(d,np.float32));d=np.broadcast_to(d,o.shape).astype(np.float32).copy();r=s.S.run(o.copy(),d,query='INTERSECT',dists=np.full(len(o),mx,np.float32),output=1);t=np.where(r['primID']>=0,r['tfar'],np.inf);return t,r['primID']
if __name__=='__main__':
    t=Town();print(len(t.T));print(t.ray([[0,50,0],[150,20,90]],[0,-1,0]))
