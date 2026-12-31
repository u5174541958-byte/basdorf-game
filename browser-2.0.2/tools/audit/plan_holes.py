# where the look through a hole enters the official shell of a house: these surfaces are closed -> patches.pkl; everything else gets a back
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import pickle,collections
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
import cover as CV,mapbox_earcut as earcut
B=CV.B;C=pickle.load(open('cover.pkl','rb'));SF=C['SF'];S=C['S'];W=C['W'];P=C['P'];ok=~C['other']&~C['low'];cov=C['cov'];who=C['who'];Nn=C['n'];sc,T,TN,TM,TC,K=CV.scene()
R=np.concatenate([pickle.load(open(f,'rb'))[0] for f in sys.argv[1:]])
LT=[];LI=[]
for i,s in enumerate(SF):
    if s[2]=='G':continue
    LT.append(s[3][s[4]]);LI+=[i]*len(s[4])
LT=np.concatenate(LT).astype(np.float32);LI=np.array(LI);ls=rtcs.EmbreeScene();TriangleMesh(ls,LT)
o=R[:,:3].astype(np.float32);d=R[:,3:6]-R[:,:3];L=np.linalg.norm(d,axis=1);d=(d/L[:,None]).astype(np.float32);cr=np.full(len(o),-1);ct=np.zeros((len(o),3));al=np.arange(len(o));t0=np.zeros(len(o));oo=o.copy()
for _ in range(8):                                    # the last entry into an official solid before the back that was hit
    if not len(al):break
    r=ls.run(oo[al],d[al],output=1);h=(r['primID']>=0)&(t0[al]+r['tfar']<L[al]+.9);i=al[h];p=r['primID'][h];t0[i]+=r['tfar'][h]+.004;oo[i]=o[i]+d[i]*t0[i][:,None].astype(np.float32);f=(Nn[LI[p]]*d[i]).sum(1)<0;cr[i[f]]=LI[p[f]];ct[i[f]]=oo[i[f]];al=i
print('rays',len(o),'enter an official house',int((cr>=0).sum()))
cnt=np.bincount(cr[cr>=0],minlength=len(SF))
# open part of every official surface, found by a look straight at it
ext=np.array([np.linalg.norm((q['hi']-q['lo'])) for q in B]);bid=np.array([s[0] for s in SF])[S];u=np.flatnonzero(ok&~cov);n=Nn[S[u]];r=sc.run((P[u]+n*1.6).astype(np.float32),(-n).astype(np.float32),output=1);h=(r['primID']>=0)&(r['tfar']<1.6+ext[bid[u]]+1);front=np.zeros(len(u),bool);front[h]=(TN[r['primID'][h]]*n[h]).sum(1)>.05;hole=np.zeros(len(P),bool);hole[u[~front]]=True
WALLM={0,1,2,6,7,8,64,109,108,110,129,141,142,143};ROOFM={3,4,5,9,16,19,20,21,22,23,129,141,153,108,109,122,123};SKIP=[(223.4,-303.,45.),(-155.,640.,40.)]
order=np.argsort(S,kind='stable');st=np.searchsorted(S[order],np.arange(len(SF)+1));by=collections.defaultdict(list)
for i,s in enumerate(SF):
    if s[2]!='G':by[s[0]].append(i)
out=[];stat=collections.Counter();used=np.zeros(len(SF),bool)
for b,l in by.items():
    if not cnt[l].sum():continue
    q=B[b];c=(q['lo']+q['hi'])/2
    if any(np.hypot(c[0]-x,c[1]-z)<r_ for x,z,r_ in SKIP):stat['shop']+=1;continue
    I=np.concatenate([order[st[i]:st[i+1]] for i in l]);I=I[ok[I]]
    if not len(I):continue
    kind=np.array([SF[i][2]=='W' for i in S[I]]);tw=W[I][kind].sum();cw=W[I][kind&cov[I]].sum();tr=W[I][~kind].sum();cr_=W[I][~kind&cov[I]].sum();f=(cw+cr_)/(tw+tr)
    canopy=tw>0 and cw/tw<.15 and cr_/max(tr,.1)>.5
    if canopy:stat['open canopy']+=1
    if f<.30:stat['other height']+=1;continue
    def look(sel,mats):
        a=collections.Counter()
        for t in who[I[sel&cov[I]]]:
            m=int(TM[t])
            if m in mats:a[(m,*[int(v) for v in TC[t]])]+=1
        return a.most_common(1)[0][0] if a else None
    lw=look(kind,WALLM) or (0,206,203,193);lr=look(~kind,ROOFM) or (20,128,128,128);n0=len(out)
    # a surface is closed when a player really looks through it; its neighbours in the same plane come along
    hit=[i for i in l if cnt[i]>=2]
    for i in l:
        if cnt[i]<2 and not any(abs((Nn[i]*Nn[j]).sum())>.995 and abs(((SF[i][3][0]-SF[j][3][0])*Nn[j]).sum())<.12 and SF[i][2]==SF[j][2] for j in hit):continue
        J=order[st[i]:st[i+1]];J=J[ok[J]];s=SF[i]
        if not len(J):continue
        ho=hole[J];uu=W[J][ho].sum();a=W[J].sum()
        if uu<.10 or s[2]=='W' and canopy:continue
        n=Nn[i];hh=J[cov[J]]
        if len(hh):t=T[who[hh]].mean(1);off=((T[who[hh],0]-P[hh])*TN[who[hh]]).sum(1)/np.maximum(1e-3,(TN[who[hh]]*n).sum(1));o_=float(np.clip(np.quantile(off,.06)-.035,-.75,.4))
        else:o_=-.03
        same=look(np.isin(I,J),WALLM if s[2]=='W' else ROOFM);V=s[3]+n*o_;t_=s[4];used[i]=True;lk=same or (lw if s[2]=='W' else lr)
        if uu/a<.6:
            e1=np.cross(n,[0,1,0]);e1=e1/np.linalg.norm(e1) if np.linalg.norm(e1)>1e-3 else np.array([1.,0,0]);e2=np.cross(e1,n);o0=V[0];xy=lambda p:np.c_[(p-o0)@e1,(p-o0)@e2];poly=unary_union([Polygon(xy(V[q_])) for q_ in t_ if abs(np.linalg.norm(np.cross(V[q_[1]]-V[q_[0]],V[q_[2]]-V[q_[0]])))>1e-5]).buffer(1e-4);g=float(np.sqrt(a/len(J)))*.62+.12
            z=unary_union([box(x-g,y-g,x+g,y+g) for x,y in xy(P[J[ho]]+n*o_)]).buffer(.05).simplify(.12).intersection(poly)
            for G_ in (z.geoms if hasattr(z,'geoms') else [z]):
                if G_.geom_type!='Polygon' or G_.area<.04:continue
                Rr=[np.array(G_.exterior.coords)[:-1]]+[np.array(k_.coords)[:-1] for k_ in G_.interiors];v2=np.concatenate(Rr);tt=earcut.triangulate_float64(v2,np.cumsum([len(k_) for k_ in Rr]).astype(np.uint32)).reshape(-1,3)
                if len(tt):out.append(dict(b=b,s=i,k=s[2],V=o0+v2[:,:1]*e1+v2[:,1:]*e2,t=tt,n=n,look=lk,o=o_,f=f))
        else:out.append(dict(b=b,s=i,k=s[2],V=V,t=t_,n=n,look=lk,o=o_,f=f))
        stat['walls' if s[2]=='W' else 'roofs']+=1
    if len(out)>n0:stat['buildings']+=1
print(dict(stat),'pieces',len(out),'triangles',sum(len(o['t']) for o in out));pickle.dump(out,open('patches.pkl','wb'))
Tt=[];M=[];Cc=[]
for o in out:
    q=o['V'][o['t']];g=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);fl=(g*o['n']).sum(1)<0;q[fl]=q[fl][:,::-1];Tt.append(q);M+=[o['look'][0]]*len(q);Cc+=[o['look'][1:4]]*len(q)
np.savez('patches.npz',T=np.concatenate(Tt),M=np.array(M),C=np.array(Cc))
