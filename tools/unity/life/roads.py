"""Lanes for the traffic of the town: street axes of OpenStreetMap with the carriageway of the game, moved around everything that stands in the way.   roads.py -> lanes.pkl, lanes.png"""
import sys,os,math,collections,pickle,numpy as np
from soup import LIFE
from scipy.spatial import cKDTree
PT=np.load(LIFE+'solid.npy').astype(float);TREE=cKDTree(PT[:,:2])
def free(q):
    """metres to the next obstacle for many places"""
    q=np.asarray(q,float);d,i=TREE.query(q.reshape(-1,2),k=6,distance_upper_bound=6);r=np.where(i<len(PT),PT[np.minimum(i,len(PT)-1),2],0);return np.where(np.isfinite(d),d-r,6.).min(1).reshape(q.shape[:-1])
LO,HX,HZ=-596.,1530.,1508.
class Way:pass
_z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'streets.npz'),allow_pickle=False);pos={k:tuple(v) for k,v in zip(_z['node'].tolist(),_z['place'].tolist())};W=[]          # axes of OpenStreetMap every metre, distance to both edges of the carriageway
for _i in range(len(_z['first'])):
    w=Way();a,b=_z['first'][_i],_z['first'][_i]+_z['count'][_i];w.P=_z['P'][a:b].astype(float);w.L=_z['L'][a:b].astype(float);w.R=_z['R'][a:b].astype(float);w.on=_z['on'][a:b];w.h=str(_z['kind'][_i]);w.name=str(_z['name'][_i]);w.refs=str(_z['refs'][_i]).split();w.t={'oneway':'yes'} if _z['one'][_i] else {};W.append(w)
def tangents(P):
    d=np.gradient(P,axis=0);return d/np.maximum(np.hypot(*d.T),1e-9)[:,None]
# ---- pieces between junctions
deg=collections.Counter()
for w in W:
    for k,r in enumerate(w.refs):deg[r]+=1 if k in(0,len(w.refs)-1) else 2
PC=[]
class E:pass
for w in W:
    ix=[0]+[k for k in range(1,len(w.refs)-1) if deg[w.refs[k]]>2]+[len(w.refs)-1]
    for a,b in zip(ix,ix[1:]):
        e=E();e.a,e.b=w.refs[a],w.refs[b];pa,pb=np.array(pos[e.a]),np.array(pos[e.b]);i=int(np.argmin(np.hypot(*(w.P-pa).T)));j=int(np.argmin(np.hypot(*(w.P-pb).T)))
        if e.a==e.b or a==0 and b==len(w.refs)-1:i,j=0,len(w.P)-1
        if j<=i+2:continue
        e.P=w.P[i:j+1];e.L=w.L[i:j+1];e.R=w.R[i:j+1];e.on=w.on[i:j+1];e.h=w.h;e.name=w.name;e.one=w.t.get('oneway')=='yes';PC.append(e)
# join pieces at places where only two meet
def joined(PC):
    while True:
        at=collections.defaultdict(list)
        for e in PC:at[e.a].append(e);at[e.b].append(e)
        for n,l in at.items():
            if len(l)==2 and l[0] is not l[1] and (l[0].h==l[1].h) and not l[0].one and not l[1].one:break
        else:return PC
        p,q=l
        def rev(e):e.P=e.P[::-1];e.L,e.R=e.R[::-1],e.L[::-1];e.on=e.on[::-1];e.a,e.b=e.b,e.a
        if p.b!=n:rev(p)
        if q.a!=n:rev(q)
        for k in('P','L','R','on'):setattr(p,k,np.concatenate([getattr(p,k),getattr(q,k)[1:]]))
        p.b=q.b;PC.remove(q)
n0=len(PC);PC=joined(PC);print('pieces',n0,'joined',len(PC))
# ---- cut at the border of the map
for e in PC:
    q=(e.P[:,0]>LO)&(e.P[:,0]<HX)&(e.P[:,1]>LO)&(e.P[:,1]<HZ)
    if q.all():continue
    if not q.any():e.P=e.P[:0];continue
    i,j=np.flatnonzero(q)[[0,-1]]
    if i>0:e.a='exit%d'%id(e)
    if j<len(q)-1:e.b='exit%d'%(id(e)+1)
    for k in('P','L','R','on'):setattr(e,k,getattr(e,k)[i:j+1])
PC=[e for e in PC if len(e.P)>6]
# only where the map has a carriageway: a few streets of OpenStreetMap are grass and sand in the game
for e in PC:                                          # at the border of the map the carriageway ends before the line does: the way out is there
    i,j=0,len(e.P)
    if str(e.a).startswith('exit'):
        while i<len(e.on)-3 and not (e.on[i:i+3]>0).all():i+=1
    if str(e.b).startswith('exit'):
        while j>3 and not (e.on[j-3:j]>0).all():j-=1
    if j-i<8:i,j=0,len(e.P)
    for k in('P','L','R','on'):setattr(e,k,getattr(e,k)[i:j])
off=[(e.name,e.h,len(e.P),round(float((e.on>0).mean()),2),e.P[len(e.P)//2].round().tolist()) for e in PC if (e.on>0).mean()<.8];print('no carriageway',len(off));[print('  ',*x) for x in off];PC=[e for e in PC if (e.on>0).mean()>=.8]
# ---- smooth the axis and the widths
from scipy.ndimage import gaussian_filter1d as gs
for e in PC:
    P=e.P.copy()
    for k in(0,1):
        q=gs(np.r_[2*P[0,k]-P[1:13,k][::-1],P[:,k],2*P[-1,k]-P[-13:-1,k][::-1]],2.2)[12:-12] if len(P)>14 else P[:,k];P[:,k]=q
    e.P=P;e.T=tangents(P);e.L=np.where(e.on>0,e.L,2.6);e.R=np.where(e.on>0,e.R,2.6)
    e.L=gs(np.minimum(e.L,5.),4);e.R=gs(np.minimum(e.R,5.),4);e.w=float(np.median(e.L+e.R))
deg=collections.Counter();at=collections.defaultdict(list)
for e in PC:deg[e.a]+=1;deg[e.b]+=1;at[e.a].append(e);at[e.b].append(e)
def trim(e,n,end):
    """how far before the middle of the junction a lane ends"""
    if str(n).startswith('exit') or deg[n]<2:return 0.
    o=[x for x in at[n] if x is not e] or [e];w=max((x.L[0]+x.R[0])/2 if x.a==n else (x.L[-1]+x.R[-1])/2 for x in o);return min(w+(5.5 if n in BIG else 2.6),len(e.P)*.42)
BIG={'264464868'}
# ---- way of a lane: offset to the right of the axis that stays clear of everything, smooth
ST=.1
def lane(P,T,L,R):
    n=len(P);nr=np.c_[T[:,1],-T[:,0]];o=np.arange(-3.6,4.01,ST);want=np.where(L+R>=4.9,np.minimum(R/2,R-1.2),np.maximum(R-1.25,0.))
    q=P[:,None,:]+nr[:,None,:]*o[None,:,None];f=free(q);bad=(o[None]<-L[:,None]+1.0)|(o[None]>R[:,None]-.9);cost=(o[None]-want[:,None])**2*.35+np.where(bad,60,0)+np.where(f<1.0,1e4,np.maximum(0,1.3-f)*3.)
    V=cost[0].copy();B=np.zeros((n,len(o)),int);m=2
    for i in range(1,n):
        c=np.stack([np.pad(V,(m,m),constant_values=1e9)[m+k:len(o)+m+k]+abs(k)*.25+k*k*.5 for k in range(-m,m+1)]);b=c.argmin(0);B[i]=np.arange(len(o))+b-m;V=c.min(0)+cost[i]
    j=int(V.argmin());J=[j]
    for i in range(n-1,0,-1):j=B[i][j];J.append(j)
    J=np.array(J[::-1]);d=o[J];hit=f[np.arange(n),J]<1.0;d=gs(d,2.);Q=P+nr*d[:,None]
    for sg in(5.,3.5,2.2,1.2):                # round corners of the street as a car drives them
        m=14;q=np.stack([gs(np.r_[2*Q[0,k]-Q[1:m+1,k][::-1],Q[:,k],2*Q[-1,k]-Q[-m-1:-1,k][::-1]],sg)[m:-m] for k in(0,1)],1) if n>m+1 else Q
        if (free(q)>.93).all() or sg<2:break
    return d,hit,q
LN=[];drop=[]
for k,e in enumerate(PC):
    e.k=k;e.ok=True;r=[]
    for s in((0,) if e.one else (0,1)):
        P,T,L,R,a,b=(e.P,e.T,e.L,e.R,e.a,e.b) if s==0 else (e.P[::-1],-e.T[::-1],e.R[::-1],e.L[::-1],e.b,e.a)
        d,hit,Q=lane(P,T,L,R);i,j=int(round(trim(e,a,0))),len(P)-1-int(round(trim(e,b,1)))
        if j-i<1 or hit[i:j+1].mean()>0:e.ok=False;drop.append((e.name,e.h,round(float(hit[i:j+1].mean()),2),P[i+int(np.argmax(hit[i:j+1]))].round(0).tolist() if j>i else None,len(P)))
        r.append(dict(a=a,b=b,P=Q[i:j+1],T=T[i:j+1],d=d[i:j+1],e=k,s=s,name=e.name,h=e.h,w=e.w))
    if e.ok:
        if len(r)==2:
            x=r[0]['d'];y=r[1]['d'][::-1];m=min(len(x),len(y));e.single=bool((x[:m]+y[:m]).min()<2.05) if m else True;w_=x[:m]+y[:m] if m else np.zeros(1);r[0]['tight'],r[1]['tight']=bool(w_[:11].min()<2.05),bool(w_[-11:].min()<2.05)            # no room beside a car that waits at the mouth
        else:e.single=False;r[0]['tight']=False
        for q in r:q['single']=e.single
        LN+=r
print('lanes',len(LN),'dropped',len(drop));[print('  ',*x) for x in drop[:40]]
