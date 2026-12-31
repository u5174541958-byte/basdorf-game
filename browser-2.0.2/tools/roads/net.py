# street network of the game: OSM lines with the real edges of the carriageway of the game mesh
import numpy as np,math,collections,sys,pickle
sys.path.insert(0,'/home/claude/rd')
from osm import pos,N,W,inn
SD=np.load('/home/claude/fx/sd205.npy').copy();SV=np.load('/home/claude/fx/sv205.npy').copy();SL=np.load('/home/claude/fx/sl205.npy').copy()   # 2.0.5: no carriageway on private ground
def smp(A,x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);u=np.clip((x+523.2)/.6-.5,0,3410);v=np.clip((1523.4-z)/.6-.5,0,3410);i=v.astype(int);j=u.astype(int);f=u-j;g=v-i;return A[i,j]*(1-f)*(1-g)+A[i,j+1]*f*(1-g)+A[i+1,j]*(1-f)*g+A[i+1,j+1]*f*g
sd=lambda x,z:smp(SD,x,z);sv=lambda x,z:smp(SV,x,z);sl=lambda x,z:smp(SL,x,z)
def resample(P,s=1.):
    P=np.asarray(P,float);d=np.hypot(*np.diff(P,axis=0).T);k=np.r_[True,d>1e-6];P=P[k];d=np.hypot(*np.diff(P,axis=0).T);t=np.r_[0,np.cumsum(d)];n=max(2,int(round(t[-1]/s))+1);u=np.linspace(0,t[-1],n);return np.c_[np.interp(u,t,P[:,0]),np.interp(u,t,P[:,1])],u
def tangents(P):
    d=np.gradient(P,axis=0);return d/np.maximum(np.hypot(*d.T),1e-9)[:,None]
def widths(P,T,mx=7.,st=.1):
    """distance from the axis to the edge of the carriageway on the left and on the right (looking along the line)"""
    e=np.arange(0,mx+st,st);o=[]
    for s in(1,-1):                                   # left normal = (-tz, tx) for x east, z north
        n=np.c_[-T[:,1],T[:,0]]*s;q=P[:,None,:]+n[:,None,:]*e[None,:,None];v=sd(q[...,0],q[...,1])<0;f=np.where(v.any(1),v.argmax(1),len(e)-1);o.append(e[f])
    return o
KIND=('secondary','tertiary','unclassified','residential','living_street','service','track')
class Way:pass
def ways():
    R=[]
    for i,(refs,t) in W.items():
        h=t.get('highway')
        if h not in KIND or t.get('area')=='yes':continue
        P=[pos[n] for n in refs if n in pos]
        if len(P)<2 or not any(inn(p) for p in P):continue
        w=Way();w.id=i;w.refs=[n for n in refs if n in pos];w.t=t;w.h=h;w.name=t.get('name','');w.raw=np.array(P,float);w.P,w.s=resample(P,1.);w.T=tangents(w.P);w.on=sd(w.P[:,0],w.P[:,1]);w.L,w.R=widths(w.P,w.T);R.append(w)
    return R
if __name__=='__main__':
    R=ways();c=collections.defaultdict(list)
    for w in R:c[(w.h,w.name)].append(w)
    for (h,n),l in sorted(c.items()):
        if h in('service','track') and not n:continue
        L=sum(w.s[-1] for w in l);on=np.concatenate([w.on for w in l]);a=np.concatenate([w.L for w in l])[on>0];b=np.concatenate([w.R for w in l])[on>0]
        print(f"{h:13s} {n:26s} n{len(l)} L{L:6.0f} on{(on>0).mean():.2f} w{np.median(a+b) if len(a) else 0:.1f} x{min(w.P[:,0].min() for w in l):.0f}..{max(w.P[:,0].max() for w in l):.0f} z{min(w.P[:,1].min() for w in l):.0f}..{max(w.P[:,1].max() for w in l):.0f}",{k:v for w in l for k,v in w.t.items() if k in('surface','oneway','maxspeed','oneway:bicycle','maxspeed:type','traffic_calming','lit','sidewalk','parking:both','access','hgv','ref')})
    s=[w for w in R if w.h=='service' and not w.name];print('unnamed service',len(s),sum(w.s[-1] for w in s),collections.Counter(w.t.get('service') for w in s));print('tracks',len([w for w in R if w.h=='track']))
