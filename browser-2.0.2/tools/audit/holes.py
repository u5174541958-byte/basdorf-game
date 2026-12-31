# invisible walls and roofs: from every place where a player can stand (and from above) look for surfaces whose back is seen first; holes.py OUT.pkl [extra.npz] [kind]
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import collections,pickle,time,os
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import contains_xy,prepare
OUTF=sys.argv[1] if len(sys.argv)>1 else 'holes.pkl';EX=np.load(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2]!='-' else None;KIND=sys.argv[3] if len(sys.argv)>3 else 'n'
P=parts(KIND);cx={k:tuple(int(v) for v in k.split(',')) for k in P};D={}
B=pickle.load(open('/home/claude/au/lod2.pkl','rb'));FP=[]
for b in B:
    g=[Polygon(r[0][:,[0,2]]).buffer(0) for k,r in b['S'] if k=='G']
    if g:FP.append(unary_union(g).buffer(-.15))
from shapely.strtree import STRtree
FT=STRtree(FP)
def inhouse(x,z):
    o=np.zeros(len(x),bool)
    from shapely import points
    i,j=FT.query(points(x,z),predicate='within');o[i]=True;return o
exT=EX['T'] if EX is not None else None;exk=np.floor(exT.mean(1)[:,[0,2]]/153.6).astype(int) if EX is not None else None
def get(k):
    if k not in D:
        d=load(k,KIND);Q=d['V'][d['I']];g=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);a=np.linalg.norm(g,axis=1);m=(d['P']<2)&(a>1e-7);t=np.flatnonzero(m);T,N,I,M,C,A=Q[t].astype(np.float32),(g[t]/a[t,None]).astype(np.float32),t,d['M'][d['I'][t,0]],d['C'][d['I'][t,0]][:,:3],a[t]/2
        if EX is not None:
            s=np.flatnonzero((exk[:,0]==cx[k][0])&(exk[:,1]==cx[k][1]))
            if len(s):
                q=exT[s];g=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);a=np.linalg.norm(g,axis=1);ok=a>1e-7;s=s[ok];T=np.concatenate([T,q[ok].astype(np.float32)]);N=np.concatenate([N,(g[ok]/a[ok,None]).astype(np.float32)]);I=np.r_[I,-1-s];M=np.r_[M,EX['M'][s].astype(M.dtype)];C=np.concatenate([C,EX['C'][s].astype(C.dtype)]);A=np.r_[A,a[ok]/2]
        D[k]=(T,N,I,M,C,A)
    return D[k]
OUT=collections.defaultdict(lambda:[0,0]);VW={};RAY=[];t0=time.time();VP=0;az=np.arange(0,360,3.)
def dirs(el):
    a=np.radians(az);e=np.radians(np.array(el))[:,None];d=np.stack([np.cos(e)*np.sin(a),np.sin(e)*np.ones_like(a),np.cos(e)*np.cos(a)],-1).reshape(-1,3);return d.astype(np.float32)
LOW=dirs([-12,-6,-2,1,4,8,13,19,26,34,44,56]);TOP=dirs([-70,-58,-48,-40,-33,-27,-21,-16,-11,-7])
if __name__=='__main__':
    for k in P:
        a,b=cx[k];tri=[];nr=[];ref=[]
        for i in(-1,0,1):
            for j in(-1,0,1):
                q=f'{a+i},{b+j}'
                if q in cx:
                    d=get(q)
                    if len(d[0]):tri.append(d[0]);nr.append(d[1]);ref+=[(q,len(d[0]))]
        if not tri:continue
        T=np.concatenate(tri);N=np.concatenate(nr);sc=rtcs.EmbreeScene();TriangleMesh(sc,T);s2=rtcs.EmbreeScene();TriangleMesh(s2,T+N[:,None]*np.float32(.006));off=np.cumsum([0]+[n for _,n in ref]);x0,z0=a*153.6,b*153.6
        for lev,(h,step,DR) in enumerate(((1.7,5.,LOW),(14.,14.,TOP))):
            gx,gz=np.meshgrid(np.arange(x0+step/2,x0+153.6,step),np.arange(z0+step/2,z0+153.6,step));gx=gx.ravel();gz=gz.ravel();ok=(abs(gx-500)<999)&(abs(gz-500)<999)
            if not lev:ok&=~inhouse(gx,gz)
            gx,gz=gx[ok],gz[ok]
            if not len(gx):continue
            O=np.stack([gx,ground(gx,gz)+h,gz],-1).astype(np.float32);n=len(O);m=len(DR);o=np.repeat(O,m,0);r=np.tile(DR,(n,1));res=sc.run(o,r,output=1);pid=res['primID'].astype(np.int64);tf=res['tfar'];hit=pid>=0;H=o+r*tf[:,None];hh=np.zeros(len(pid),bool);hh[hit]=H[hit,1]>ground(H[hit,0],H[hit,2])+.12;hit&=hh&(tf>.35)
            s=np.zeros(len(pid),np.int8);s[hit]=np.where((r[hit]*N[pid[hit]]).sum(1)>0,-1,1)
            wb=np.flatnonzero(s<0)                      # two-sided pieces are two opposite triangles in one place: shifted to their front side the front one is met first
            if len(wb):                                 # backs are not drawn: go on to the first front behind them, a hole is only where the look goes on for more than 45 cm
                q2=s2.run(o[wb],r[wb],output=1);p2=q2['primID'].astype(np.int64);fr2=(p2>=0)&((r[wb]*N[np.maximum(p2,0)]).sum(1)<0)&(q2['tfar']<tf[wb]+.05);s[wb[fr2]]=1;wb=wb[~fr2];al=wb.copy();t1=tf[al]+.002
                for _ in range(7):
                    if not len(al):break
                    q3=sc.run(o[al]+r[al]*t1[:,None],r[al],output=1);p3=q3['primID'].astype(np.int64);h3=(p3>=0)&(t1+q3['tfar']<tf[al]+.45);f3=h3&((r[al]*N[np.maximum(p3,0)]).sum(1)<0);s[al[f3]]=1;go=h3&~f3;t1=(t1+q3['tfar']+.002)[go];al=al[go]
            s=s.reshape(n,m);back=(s<0).sum(1);fr=(s>0).sum(1);inside=back>.35*np.maximum(1,back+fr);VP+=int((~inside).sum())
            sel=((s<0)&~inside[:,None]).ravel();w=np.flatnonzero(sel)
            if not len(w):continue
            oo=np.lexsort((abs(tf[w]-(9 if not lev else 22)),pid[w]));w=w[oo];fi=np.r_[True,pid[w][1:]!=pid[w][:-1]];ct=np.diff(np.r_[np.flatnonzero(fi),len(w)])
            for q,c in zip(w[fi],ct):
                p=int(pid[q]);z=np.searchsorted(off,p,'right')-1;key=(ref[z][0],int(p-off[z]));OUT[key][lev]+=int(c);VW.setdefault((key,lev),(o[q].tolist(),H[q].tolist()))
            zz=np.searchsorted(off,pid[w],'right')-1;RAY.append(np.c_[o[w],H[w],np.full(len(w),lev),np.array([hash_ for hash_ in zz]),pid[w]-off[zz],np.full(len(w),P.index(k))])
            RAY[-1]=(RAY[-1],[r_[0] for r_ in ref])
    rows=[]
    for (k,i),(lo,hi) in OUT.items():
        d=D[k];rows.append((k,int(d[2][i]),int(d[3][i]),tuple(int(v) for v in d[4][i]),*[float(v) for v in d[0][i].mean(0)],float(d[5][i]),lo,hi,VW.get(((k,i),0)),VW.get(((k,i),1)),i))
    pickle.dump(rows,open(OUTF,'wb'));R=np.concatenate([r[0][:,:7] for r in RAY]);K=[]
    for r,rf in RAY:K+=[(rf[int(z)],int(i)) for z,i in r[:,7:9]]
    pickle.dump((R,K),open(OUTF.replace('.pkl','_rays.pkl'),'wb'))
    print('viewpoints',VP,'triangles seen from behind',len(rows),'street',sum(r[8]>0 for r in rows),'rays street',int((R[:,6]==0).sum()),'above',int((R[:,6]==1).sum()),round(time.time()-t0),'s')
    c=collections.Counter()
    for r in rows:c[r[2]]+=r[8]+r[9]
    print('rays by material',c.most_common(16))
