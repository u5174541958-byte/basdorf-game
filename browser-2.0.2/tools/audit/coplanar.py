# surfaces that fight for the same depth: coplanar.py [mm]
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import pickle,collections,time
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
MM=float(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].replace('.','').isdigit() else 3.
_h=np.array([[(i*.7548776662+.5)%1,(i*.5698402910+.5)%1] for i in range(0,400)])
def cop(T,N,look,MM=MM,chunk=300000,tag=None):
    if len(T)<2:return []
    sc=rtcs.EmbreeScene();TriangleMesh(sc,T.astype(np.float32));A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;n=np.clip(np.ceil(A/.12),1,160).astype(int);res=collections.Counter();tot=n
    ids=np.repeat(np.arange(len(T)),n);st=np.r_[0,np.cumsum(n)[:-1]];q=np.arange(len(ids))-np.repeat(st,n);u,v=_h[q,0],_h[q,1];m=u+v>1;u=np.where(m,1-u,u);v=np.where(m,1-v,v)
    out=[]
    for a in range(0,len(ids),chunk):
        i=ids[a:a+chunk];t=T[i];P=t[:,0]+(t[:,1]-t[:,0])*u[a:a+chunk,None]+(t[:,2]-t[:,0])*v[a:a+chunk,None];nn=N[i];r=sc.run((P+nn*.05).astype(np.float32),(-nn).astype(np.float32),output=1);j=r['primID'];ok=(j>=0)&(j!=i)&(abs(r['tfar']-.05)<MM/1000);k=np.flatnonzero(ok);jj=j[k];ii=i[k];f=(N[jj]*N[ii]).sum(1)>.999;k=k[f];jj=jj[f];ii=ii[f];d=look[jj]!=look[ii];out.append(np.c_[ii[d],jj[d]]);
    if not out:return []
    O=np.concatenate(out);uq,c=np.unique(O,axis=0,return_counts=True);return [(int(i),int(j),c_/n[i],float(A[i])) for (i,j),c_ in zip(uq,c)]
if __name__=='__main__':
    t0=time.time();tot=0;ar=0;R=[];cm=collections.Counter()
    for k in parts():
        d=load(k);Q=d['V'][d['I']];g=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);a=np.linalg.norm(g,axis=1);m=(d['P']<2)&(a>1e-6);t=np.flatnonzero(m);T=Q[t];N=(g[t]/a[t,None]);v0=d['I'][t,0];M=d['M'][v0].astype(np.int64);C=d['C'][v0][:,:3].astype(np.int64);look=((M<<24)|(C[:,0]>>3<<16)|(C[:,1]>>3<<8)|(C[:,2]>>3))
        for i,j,s,ar_ in cop(T.astype(np.float64),N,look):
            if s*ar_<.004:continue
            R.append((k,int(t[i]),int(t[j]),int(M[i]),int(M[j]),tuple(C[i].tolist()),tuple(C[j].tolist()),*T[i].mean(0).round(2).tolist(),round(s*ar_,3),int(t[i])>=d['base']/3 if False else int(d['I'][t[i],0]>=d['base']),int(d['I'][t[j],0]>=d['base'])));cm[tuple(sorted((int(M[i]),int(M[j]))))]+=s*ar_
    print('pairs',len(R),'area',round(sum(r[10] for r in R),1),'m2',round(time.time()-t0),'s');print([(p,round(v,1)) for p,v in cm.most_common(40)])
    R.sort(key=lambda r:-r[10]);pickle.dump(R,open('/home/claude/au/coplanar.pkl','wb'))
    for r in R[:25]:print(r)
