# third part: kerb stones, raised surfaces, covers, cracks and patches, cabinets, numbers on the lamps, leaves and weeds
import io,contextlib
_o=io.StringIO()
with contextlib.redirect_stdout(_o):
    from planb import *
    import planb as PB
import paint as PT_
from lamps import lights,POLES
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
from contourpy import contour_generator
rng=np.random.default_rng(204);RW=ways();T0=len(O)
_p=np.concatenate([w.P for w in RW]);_w=np.concatenate([np.full(len(w.P),i) for i,w in enumerate(RW)]);_i=np.concatenate([np.arange(len(w.P)) for w in RW]);TS=cKDTree(_p)
SOFT={'unpaved','dirt','ground','sand','grass','gravel','fine_gravel','compacted'}
STONE={'cobblestone','sett','paving_stones'}
def street(p,mx=14.,named=True):
    """nearest street: (way, index, distance)"""
    d,k=TS.query(p,40,distance_upper_bound=mx)
    for a,b in zip(d,k):
        if b<len(_p):
            w=RW[_w[b]]
            if not named or w.name:return w,int(_i[b]),float(a)
    return None
hard=lambda w:w.h!='track' and w.t.get('surface','asphalt') not in SOFT
def grad(p,e=.3):
    """direction out of the carriageway"""
    g=np.array((sd(p[0]+e,p[1])-sd(p[0]-e,p[1]),sd(p[0],p[1]+e)-sd(p[0],p[1]-e)),float);l=np.hypot(*g);return -g/l if l>1e-6 else np.array((0.,0.))
def outn(P):
    """unit vectors out of the carriageway, square to a smoothed line"""
    P=np.asarray(P,float);T=tangents(np.c_[gaussian_filter1d(P[:,0],2.,mode='nearest'),gaussian_filter1d(P[:,1],2.,mode='nearest')]) if len(P)>3 else tangents(P);n=np.c_[T[:,1],-T[:,0]];g=np.array([grad(p) for p in P[::3]]);return n if (n[::3]*g).sum()>0 else -n
def rdp(P,e=.025,mx=5.):
    """fewer points on nearly straight lines"""
    P=np.asarray(P,float);keep=[0];a=0
    while a<len(P)-1:
        b=a+1
        while b+1<len(P) and np.hypot(*(P[b+1]-P[a]))<=mx:
            v=P[b+1]-P[a];l=max(np.hypot(*v),1e-9);q=P[a+1:b+1]-P[a]
            if np.abs(q[:,0]*v[1]-q[:,1]*v[0]).max()/l>e:break
            b+=1
        keep.append(b);a=b
    return P[keep]
# ======== results of this part
PAINT=[(k,w,P) for k,w,P in PT_.PL];ARR=list(PT_.AR);DE=[];KB=[];CAP=[];LEAF=[];WEED=[];PADS=[];DRAIN=[];MOUTH=[]
# ======== carriageway outline of the game, smoothed: kerb stones, gutters, dust, leaves
furt=[np.mean(P,axis=0) for k,w,P in PT_.PL if k=='w' and abs(w-.12)<.01 and math.dist(P[0],P[-1])<.62 and len(P)<=2]
_f=cKDTree(np.array(furt));print('pieces of guide lines',len(furt))
WIDE=[(l,h) for l,h in WAYL if h>1.05];_wd=STRtree([l for l,_ in WIDE])
def drive(p,m=.35):
    q=Point(p[0],p[1])
    for k in _wd.query(q.buffer(3.2)):
        if WIDE[int(k)][0].distance(q)<WIDE[int(k)][1]+m:return True
    return False
ZEB=L1.at(621.6,0);LICHT=L1.at(323.4,0)
bands=[(np.array((-117.2,806.6)),7.5),(np.array((-200.4,480.)),11.)]
# the carriageway is wider beside the traffic island of the old village than on the map (outline from the aerial photo); a narrow footway stays behind the new kerb
SD0=SD.copy();_wt=np.arange(2168.,2216.1,.5);_wo=gaussian_filter1d(np.interp(_wt,[2174,2178,2182,2186.5,2191,2196,2200.5,2205,2209.5],[4.2,4.75,5.3,5.68,5.78,5.7,5.32,4.75,4.2]),3.,mode='nearest')
WID=Polygon([tuple(L1.at(t,1.)) for t in _wt]+[tuple(L1.at(t,o)) for t,o in zip(_wt[::-1],_wo[::-1])]);FWY=Polygon([tuple(L1.at(t,3.)) for t in _wt]+[tuple(L1.at(t,max(5.9,o+1.))) for t,o in zip(_wt[::-1],_wo[::-1])])
def _in(P,x,z):q=Point(x,z);return P.exterior.distance(q)*(1 if P.contains(q) else -1)
x0,z0,x1,z1=WID.buffer(4).bounds
for i in range(int((1523.4-z1)/.6),int((1523.4-z0)/.6)+1):
    for j in range(int((x0+523.2)/.6),int((x1+523.2)/.6)+1):x,z=(j+.5)*.6-523.2,1523.4-(i+.5)*.6;SD[i,j]=max(SD[i,j],_in(WID,x,z));SV[i,j]=max(SV[i,j],_in(FWY,x,z))
def inwide(p,m=.9):return WID.buffer(m).contains(Point(p[0],p[1])) and L1.loc(p)[1]>3.
lines=contour_generator(z=SD.astype(np.float32)).lines(0.);print('outlines',len(lines));EDGE=[]
for l in lines:
    P=np.c_[(l[:,0]+.5)*.6-523.2,1523.4-(l[:,1]+.5)*.6];closed=np.allclose(P[0],P[-1])
    if np.hypot(*np.diff(P,axis=0).T).sum()<6:continue
    P,_=resample(P,.5);md='wrap' if closed else 'nearest';G_=lambda a,q:np.c_[gaussian_filter1d(a[:,0],q,mode=md),gaussian_filter1d(a[:,1],q,mode=md)]
    # straight runs are smoothed hard, corners little: the raster of the map must not show in the stones
    A_=G_(P,3.);B_=G_(P,11.);e=np.hypot(*(B_-A_).T);k=gaussian_filter1d((e<.27).astype(float),5.,mode=md);k=np.clip((k-.72)/.25,0,1);k=gaussian_filter1d(k,3.,mode=md);P=A_+(B_-A_)*k[:,None];EDGE.append(P)
_r1=np.load('BU1.npy')[:,[0,2]];_r2=np.load('BU2.npy')[:,[0,2]];_d1=np.array((1.13,2.34));_d1/=np.hypot(*_d1)
def onrails(p,m=1.15):
    """on the panels between and beside the rails"""
    for R_,d in((_r1,_d1),(_r2,np.array((0.,1.)))):
        e=R_-np.asarray(p,float);a=np.abs(e@d)<2.7
        if a.any() and np.hypot(*e.T).min()<9:
            c=e[a][:,0]*d[1]-e[a][:,1]*d[0]
            if c.min()-m<0<c.max()+m:return True
    return False
cls=[];tot=collections.Counter();filled=0
def around(p,t):
    """the street this edge runs along, and whether another way opens here"""
    d,k=TS.query(p,90,distance_upper_bound=9.5);best=None;op=False
    for a,b in zip(d,k):
        if b>=len(_p):break
        w=RW[_w[b]];i=int(_i[b]);par=abs(float(w.T[i]@t))
        if best is None and w.name and hard(w) and par>.72 and a<=max(w.L[i],w.R[i])+1.3:best=(w,i,float(a))
    if best is None:
        s=street(p,9.5,False);best=s if s is not None and s[0].name and hard(s[0]) and s[2]<=max(s[0].L[s[1]],s[0].R[s[1]])+3.2 else None
    if best is not None:
        for a,b in zip(d,k):
            if b>=len(_p) or a>4.6:break
            w=RW[_w[b]]
            if w is best[0] or w.name and w.name==best[0].name:continue
            if abs(float(w.T[int(_i[b])]@t))<.72 and a<(3.9 if w.name else 2.3):op=True;break
    return best,op
for P in EDGE:
    c=np.zeros(len(P),int);W_=[None]*len(P);TT=tangents(P)
    for i,p in enumerate(P):
        if not(-513<p[0]<1513 and -513<p[1]<1513):continue
        s,op=around(p,TT[i])
        if s is None:continue
        w,k,d=s
        if any(np.hypot(*(p-b))<26 for b,r in bands) and onrails(p):c[i]=-1;continue
        n=grad(p);q=p+n*.42;W_[i]=w
        if op or drive(p+n*.6) or _f.query(p)[0]<1.5 or np.hypot(*(p-ZEB))<4.6 and abs(L1.loc(p)[0]-621.5)<2.4 or abs(L1.loc(p)[0]-323.4)<1.6 and np.hypot(*(p-LICHT))<5:c[i]=3
        else:c[i]=1 if sv(*q)>0 or sv(*(p+n*.8))>.15 else 2
        if w.name=='Prenzlauer Straße' and p[1]>1230:c[i]+=10
    # short gaps where the edge of the map jumps to the side
    i=0
    while i<len(c):
        j=i
        while j+1<len(c) and c[j+1]==c[i]:j+=1
        if c[i]==0 and 0<i and j<len(c)-1 and j-i<8 and c[i-1]>0 and c[j+1]>0 and c[i-1]%10!=3 and c[j+1]%10!=3:c[i:j+1]=c[i-1];filled+=1;W_[i:j+1]=[W_[i-1]]*(j+1-i)
        i=j+1
    c[c<0]=0
    # single specks take the class of their neighbours
    for i in range(1,len(c)-1):
        if c[i-1]==c[i+1]!=c[i]:c[i]=c[i-1]
    cls.append((P,c,W_));tot.update(c.tolist())
print('kerb classes (half metres)',dict(tot),'gaps closed',filled)
def runs(c,f=lambda v:v):
    i=0
    while i<len(c):
        j=i
        while j+1<len(c) and f(c[j+1])==f(c[i]):j+=1
        yield f(c[i]),i,j;i=j+1
def w_step(V,n):
    """does the ground of the map step up behind this edge?"""
    d=[gnd(*(p+q*.45))-gnd(*(p-q*.35)) for p,q in zip(V[::4],n[::4])];return float(np.median(d))>.045
OUT=[]                                            # stretches of kerb with the street: for gutters, dust, leaves, weeds
KH={1:.07,2:.022,3:.014}
def inband(p):return any(np.hypot(*(p-b))<r for b,r in bands)
_B=Frame(resample(np.array(((326.1,311.4),(328.6,297.8))),1.)[0]);_bs=1 if _B.loc((331.2,304.3))[1]>0 else -1
def atstop(q):
    t,o=L1.loc(q)
    if 2225.6<t<2244.8 and -7.<o<-2.2 or 2219.2<t<2238.4 and 2.9<o<7.2:return True
    if abs(q[0]-327.5)<9 and abs(q[1]-304.6)<9:
        t,o=_B.loc(q);return .3<t<len(_B.A)-1.3 and -1.6<o*_bs<3.2
    return False
def slopes(s,H,k,ring,back=False):
    """lowest profile that rises no faster than k: lowered stretches get their ramps on the neighbouring high stones"""
    H=H.copy();n=len(H);R_=range(2) if ring else range(1)
    for _ in R_:
        for q in range(1,n):H[q]=min(H[q],H[q-1]+k*(s[q]-s[q-1]))
        if ring:H[0]=min(H[0],H[-1]+k*(s[1]-s[0]))
        for q in range(n-2,-1,-1):H[q]=min(H[q],H[q+1]+k*(s[q+1]-s[q]))
        if ring:H[-1]=min(H[-1],H[0]+k*(s[1]-s[0]))
    return H
from scipy.ndimage import median_filter,maximum_filter1d,minimum_filter1d
nramp=0
for P,c,W_ in cls:
    closed=np.hypot(*(P[0]-P[-1]))<.8
    if closed and c[0]>0 and c[-1]>0 and (c==0).any():                   # start the ring where there is no kerb
        z=int(np.flatnonzero(c==0)[0]);P=np.r_[P[z:],P[:z]];c=np.r_[c[z:],c[:z]];W_=W_[z:]+W_[:z];closed=False
    for g,i,j in runs(c,lambda v:v>0):
        if not g or j-i<2:continue
        ring=closed and i==0 and j==len(c)-1;Q=P[i:j+1];cc=c[i:j+1].copy();s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]
        # stretches shorter than a stone take the class beside them
        for v,x,y in list(runs(cc)):
            if y-x<2 and (x>0 or y<len(cc)-1):cc[x:y+1]=cc[x-1] if x>0 else cc[y+1]
        if not ring and s[-1]<5.5:continue                   # single stones in the middle of a surface are no kerb
        # where the ground of the map steps up behind the edge a strip of setts closes the step
        n_=outn(Q);d_=np.array([gnd(*(p_+q_*.45))-gnd(*(p_-q_*.35)) for p_,q_ in zip(Q,n_)]);d_=median_filter(d_,5,mode='wrap' if ring else 'nearest');stp=maximum_filter1d((d_>.036).astype(float),5);stp=minimum_filter1d(maximum_filter1d(stp,9),9)
        H=np.array([.085 if v==11 else KH[v%10] for v in cc]);AT=np.array([atstop(q) for q in Q])
        # free ends sink into the ground, class changes become ramps of about a metre, bus stops are reached at their height
        if not ring:H=np.minimum(H,np.minimum(-.022+.10*s,-.022+.10*(s[-1]-s)))
        H=slopes(s,H,.062,ring)
        if AT.any():
            d=np.min(np.abs(s[:,None]-s[AT][None,:]),axis=1);H=np.maximum(H,.165-.075*np.maximum(0,d-.3))
        nramp+=int((np.abs(np.diff(H))>.012).sum())
        n=outn(Q);T_=tangents(Q);O_=np.where(stp>0,.12,.06);O_=gaussian_filter1d(O_,2.5,mode='wrap' if ring else 'nearest')
        if (np.c_[T_[:,1],-T_[:,0]]*n).sum()<0:Q=Q[::-1];n=n[::-1];H=H[::-1];O_=O_[::-1];stp=stp[::-1];AT=AT[::-1];cc=cc[::-1]
        V=Q-n*O_[:,None];w=.15 if (cc%10==1).any() else .11
        key=[(int(a_>10),int(b_),bool(t_)) for a_,b_,t_ in zip(cc,stp,AT)]
        for k_,x,y in runs(key):
            if k_[2]:continue
            x0=max(0,x-1);
            if y-x0<1:continue
            KB.append((None,w,np.c_[V[x0:y+1],H[x0:y+1]],2 if k_[0] else 0,1,k_[1]))
    for v,i,j in runs(c):
        if v and j-i>=2:a=max(0,i-1) if i and c[i-1] else i;OUT.append((v%10,v>10,P[a:j+1],W_[i]))
print('kerb ramps',nramp)
print('kerb',len(KB),'with strip',sum(k[5] for k in KB),'pieces',round(sum(np.hypot(*np.diff(np.asarray(k[2])[:,:2],axis=0).T).sum() for k in KB)),'m',sum(len(k[2]) for k in KB),'points')
# ---- old village: gutter of small setts beside the kerb; strip of setts behind the kerb west of the main crossing
gut=0
for P,c,W_ in cls:
    n=None
    for v,i,j in runs(c,lambda v:v>10):
        if not v or j-i<6:continue
        Q=P[i:j+1];n=outn(Q);ok_=np.array([abs(L1.loc(q)[1])<7.2 and not atstop(q) for q in Q])
        for g,x,y in runs(ok_.tolist()):
            if g and y-x>4:PAINT.append(('u',.5,[tuple(q) for q in rdp((Q-n*.36)[x:y+1],.02,2.)]));gut+=1
for k,old,Q,w in OUT:
    if k==1 and not old and w is not None and w.name=='Prenzlauer Straße':
        n=outn(Q);t=np.array([L1.loc(q) for q in Q]);ok_=(t[:,1]<0)&(((t[:,0]>700)&(t[:,0]<798))|((t[:,0]>834)&(t[:,0]<905)))
        for g,x,y in runs(ok_.tolist()):
            if g and y-x>4:PAINT.append(('b',.42,[tuple(q) for q in rdp((Q+n*.31)[x:y+1],.03,3.)]))
_q=np.array([L1.at(t,o+.49) for t,o in zip(_wt,_wo) if 2175<=t<=2208.5]);PAINT.append(('b',.96,[tuple(q) for q in rdp(_q,.02,2.)]))
print('gutters',gut)
# ======== raised surfaces
def pad(cx,cz,a,U,V,d,f,name='',rails=(),tone=100):
    """grid in the direction a: u to the right -U..U, v ahead -V..V; f(x,z) -> height above the ground in m and surface number"""
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));nx=int(round(2*U/d))+1;nz=int(round(2*V/d))+1;u=np.arange(nx)*d-U;v=np.arange(nz)*d-V
    X=cx+u[None,:]*c+v[:,None]*s;Z=cz-u[None,:]*s+v[:,None]*c;H=np.array([[f(x,z)[0] for x,z in zip(p,q)] for p,q in zip(X,Z)]);uc=u[:-1]+d/2;vc=v[:-1]+d/2
    M_=np.array([[f(cx+a_*c+b_*s,cz-a_*s+b_*c)[1] for a_ in uc] for b_ in vc]);H=np.clip(np.round(H*200),0,255).astype(int)
    q=np.maximum(np.maximum(H[:-1,:-1],H[1:,:-1]),np.maximum(H[:-1,1:],H[1:,1:]));M_=np.where((q<1)&(M_<10),0,M_)%10
    yy=np.array([[gnd(x,z) for x,z in zip(p,q)] for p,q in zip(X,Z)]);EXT={}
    if ATT:
        e=lambda i:np.array([[(ATT.get((round(x,3),round(z,3)),(9,-9,-2.5,0,0,-9))+(9,))[i] for x,z in zip(p,q)] for p,q in zip(X,Z)]);b8=lambda a:np.clip(np.round(128+a*50),0,255).astype(int).ravel().tolist();EXT=dict(B=b8(e(0)),S=b8(e(1)),V=b8(e(2)),U=np.round(e(3)*100).astype(int).ravel().tolist(),W=np.round(e(4)*100).astype(int).ravel().tolist(),E=np.clip(np.round(64+e(5)*24),1,126).astype(int).ravel().tolist());ATT.clear()
    PADS.append(dict(x=round(X[0,0],3),z=round(Z[0,0],3),a=round(a,2),d=d,nx=nx,nz=nz,Y=np.round((yy+H/200)*200).astype(int).ravel().tolist(),**EXT,H=H.ravel().tolist(),M=M_.astype(int).ravel().tolist(),R=[[tuple(p) for p in r] for r in rails],name=name));PADS[-1]['q']=tone;print('pad',name,nx,'x',nz,'max',H.max()/200,'cells',int((M_>0).sum()))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1.,max(0.,(x-a)/(b-a))))
ATT={}
def railchains(f,dirn,cx,cz):
    """rail heads of the old mesh: middle of the head and height, joined to lines"""
    V=np.load(f);C=[];left=np.ones(len(V),bool)
    for i in range(len(V)):
        if left[i]:
            m=left&(np.hypot(V[:,0]-V[i,0],V[:,2]-V[i,2])<.16);left&=~m;C.append((*V[m][:,[0,2]].mean(0),V[m][:,1].max()))
    C=np.array(C);d=np.array(dirn,float);d/=np.hypot(*d);nxt={};best={}
    for i in range(len(C)):
        e=C[:,:2]-C[i,:2];a=e@d;b=np.abs(e[:,0]*d[1]-e[:,1]*d[0]);ok_=(a>.9)&(a<3.5)&(b<.5+.0*a)
        for j in np.flatnonzero(ok_):
            cost=a[j]+4*b[j]
            if i not in nxt or cost<best[i][0]:best[i]=(cost,j);nxt[i]=j
    used={}
    for i,j in list(nxt.items()):
        if j in used and best[used[j]][0]<=best[i][0]:del nxt[i]
        else:
            if j in used:del nxt[used[j]]
            used[j]=i
    st=[i for i in range(len(C)) if i not in used];out=[]
    for i in st:
        l=[i]
        while l[-1] in nxt:l.append(nxt[l[-1]])
        if len(l)>2:out.append(C[l])
    return out
def dense(ch):
    o=[]
    for c in ch:
        for a,b in zip(c,c[1:]):
            n=max(2,int(np.hypot(*(b-a)[:2])/.35))
            for t in np.linspace(0,1,n):p=a+(b-a)*t;o.append((p[0],p[1],p[2]-gnd(p[0],p[1])))
    return np.array(o)
def crossing(name,f,dirn,c,a,U,V,d,ramp,surf,clip,tone=100):
    ch=railchains(f,dirn,*c);Q=dense(ch);print(name,'rails',len(ch),[len(q) for q in ch],'height over ground',Q[:,2].min().round(3),Q[:,2].max().round(3));T=cKDTree(Q[:,:2]);dn=np.array(dirn,float);dn/=np.hypot(*dn)
    def H(x,z):
        e=np.hypot(Q[:,0]-x,Q[:,1]-z);l=float((Q[:,2]+.012-.035*np.minimum(e,40)).max());dm=float(e.min());road=max(float(sd(x,z)),float(sv(x,z)));side=ss(-1.6,-.35,road) if road<0 else 1.
        # distance to the band of the rails across their direction
        w=np.array((x,z))-Q[:,:2];al=np.abs(w@dn);ac=w[:,0]*dn[1]-w[:,1]*dn[0];m=al<2.6
        if not m.any():return 0.,0
        lo,hi=ac[m].min(),ac[m].max();out=0. if lo<=0<=hi else min(abs(lo),abs(hi));k=1-ss(.75,.75+ramp,out)
        h=max(0.,l)*side*k if clip(x,z) else 0.
        i_=-min(-lo,hi) if out==0 else out;eo=min(.75+ramp-.55-out,1.5+road,clip(x,z,1));ATT[(round(x,3),round(z,3))]=(i_-.78,float(sd(x,z)),float(sv(x,z)),al_(x,z),ac_(x,z),eo)
        return h,16 if eo>-.75 else 0
    al_=lambda x,z:(x-c[0])*dn[0]+(z-c[1])*dn[1];ac_=lambda x,z:(x-c[0])*dn[1]-(z-c[1])*dn[0];ATT.clear();R_=[]
    for q in ch:
        run=[]
        for p in resample(q[:,:2],.7)[0]:
            if max(sd(*p),sv(*p))>-.42 and clip(*p):run.append(tuple(p))
            elif len(run)>1:R_.append(run);run=[]
            else:run=[]
        if len(run)>1:R_.append(run)
    pad(*c,a,U,V,d,H,name,R_,tone);return ch,Q
aM=yaw(L1.dir(1356))
BU1=crossing('Bahnuebergang Prenzlauer Strasse','BU1.npy',(1.13,2.34),(-117.2,806.6),aM,11.,17.,.5,5.5,lambda x,z,o,dm,s,v:(2 if o<.78 and dm<1.0 else 1) if s>-.1 else (2 if o<.78 else 3) if v>-.1 else 4,lambda x,z,e=0:9. if e else True,62)
BU2=crossing('Bahnuebergang Muehlenbecker Damm','BU2.npy',(-.02,1.),(-201.,477.),0.,17.5,23.,.5,5.,lambda x,z,o,dm,s,v:(2 if o<.8 else 1) if s>-.1 else (2 if o<.8 else 3) if v>-.1 else 4,lambda x,z,e=0:min(z-454.5,497-z) if e else z>454.5 and z<497)
# ---- speed humps of light pavers over the whole width
HUMP=[]
for p in((225,-109),(358.2,-78.4),(365.5,-20.5),(641.8,169.3),(691.8,76.9)):
    w,i,_=street(np.array(p,float));q=w.P[i];d=w.T[i];n=right(d);l,r=w.L[i],w.R[i];c=q+n*(r-l)/2;hw=(l+r)/2;HUMP.append((c,d,hw))
    def f(x,z,c=c,d=d,n=n,hw=hw):
        e=np.array((x,z))-c;v=abs(float(e@d));u=abs(float(e@n));return .075*(1-ss(.85,1.95,v))*(1-ss(hw-.35,hw+.05,u)),5
    pad(*c,yaw(d),round(hw+.1,1),2.1,.3,f,f'Schwelle {w.name}')
# ---- platforms of the bus stops, the front edge is a high light kerb
def platform(F,t0,t1,k0,o1,side,name):
    c=F.at((t0+t1)/2,side*(k0+o1)/2);d=F.dir((t0+t1)/2)
    def f(x,z):
        t,o=F.loc((x,z));o*=side
        if not(t0-.05<t<t1+.05 and k0+.02<o<o1+.4):return 0.,0
        r=gnd(*F.at(t,side*(k0-.35)));g=gnd(x,z);h=r+.165+.012*(o-k0)-g;return max(0.,h)*(1-ss(o1-.7,o1,o))*ss(t0,t0+1.6,t)*(1-ss(t1-1.6,t1,t)),15 if k0<o<o1 and t0<t<t1 else 0
    pad(*c,yaw(d),round((o1-k0)/2+.7,1),round((t1-t0)/2+.3,1),.35,f,name)
    n=int((t1-t0)/1.);q=np.array([F.at(t0+(t1-t0)*i/n,side*(k0-.12)) for i in range(n+1)]);KB.append((.165,.3,q if side>0 else q[::-1],1,0,0))
platform(L1,2226.1,2244.3,3.1,5.9,-1,'Haltestelle Kirche Nord');platform(L1,2219.7,2237.9,3.75,6.1,1,'Haltestelle Kirche Sued')
SCH=Frame(np.array([np.array((326.1,311.4))+(np.array((328.6,297.8))-np.array((326.1,311.4)))*i/14 for i in range(15)]));sl_=math.dist((326.1,311.4),(328.6,297.8))/14
class Fr2(Frame):pass
_A=resample(np.array(((326.1,311.4),(328.6,297.8))),1.)[0];SF=Frame(_A);print('school stop',len(_A),'side',SF.loc((331.2,304.3)))
platform(SF,.2,len(_A)-1.2,.0,2.3,1 if SF.loc((331.2,304.3))[1]>0 else -1,'Haltestelle Schule')
# ---- asphalt over the painted footway beside the traffic island of the old village
def fl(x,z):
    o=float(smp(SD0,x,z));e=min(_in(WID,x,z)-.57,L1.loc((x,z))[1]-2.95);ATT[(round(x,3),round(z,3))]=(9,e,-9,0,0);return 0.,(11 if e>-.1 or e>-1.2 and o>0 else 14 if e>-1.2 else 0)
ATT.clear();pad(*L1.at(2191.5,4.6),yaw(L1.dir(2191)),3.,20.,.5,fl,'Insel Dorf',(),62)
for t in(2184.,2199.):q=L1.at(t,float(np.interp(t,_wt,_wo))-.36);DRAIN.append((float(q[0]),float(q[1]),.46,yaw(L1.dir(t))))
# ---- asphalt mouths of side streets that the map shows as footway (outline from the aerial photo, frame of the main road)
def mouth(F,poly,name,tone=100):
    P=Polygon([tuple(F.at(t,o)) for t,o in poly]).buffer(.8).buffer(-.8);MOUTH.append(P);x0,z0,x1,z1=P.bounds;cx,cz=(x0+x1)/2,(z0+z1)/2;a=yaw(F.dir(poly[0][0]));B_=P.exterior
    def f(x,z):
        q=Point(x,z);e=min(B_.distance(q)*(1 if P.contains(q) else -1),.03-float(sd(x,z)));ATT[(round(x,3),round(z,3))]=(9,e,-9,0,0);return 0.,(11 if e>-.1 or e>-1.2 and sd(x,z)>0 else 14 if e>-1.2 else 0)
    r=max(x1-x0,z1-z0)/2+1.;ATT.clear();pad(cx,cz,a,round(r,1),round(r,1),.5,f,name,(),tone)
mouth(L1,((685.8,3.3),(703.6,3.3),(701.2,4.6),(698.6,6.4),(697.6,9.),(698.2,13.6),(699.4,17.),(692.4,17.4),(691.6,13.),(690.9,9.2),(689.6,6.2),(687.8,4.4)),'Muendung Fontanestrasse')
mouth(L1,((538.6,3.3),(557.2,3.3),(554.6,4.8),(552.6,6.6),(551.8,9.4),(552.4,13.6),(545.4,13.8),(544.6,9.6),(543.4,6.6),(541.2,4.6)),'Muendung Maigloeckchenstrasse')
mouth(L1,((472.8,3.3),(486.6,3.3),(484.9,4.6),(483.4,6.4),(482.8,9.),(483.,12.4),(475.6,12.4),(475.4,9.),(474.8,6.2),(473.9,4.4)),'Einfahrt Parkplatz')
# ---- paint only where the street of the game really is: long lines move aside, dashes on kerbs and footways go
def onroad(p):return max(float(sd(p[0],p[1])),max(_in(M_,p[0],p[1]) if abs(p[0]-M_.centroid.x)+abs(p[1]-M_.centroid.y)<40 else -9. for M_ in MOUTH))
_new=[];_cnt=collections.Counter()
for k,w,P in PAINT:
    if k not in 'wz':_new.append((k,w,P));continue
    Q,_=resample(np.array(P,float),.1);L_=(len(Q)-1)*.1;v=np.array([onroad(q) for q in Q]);need=w/2+.03
    if v.min()>=need:_new.append((k,w,P));continue
    if L_>4 and (v>-.9).mean()>.97:                       # a long line beside the kerb keeps its distance
        T_=tangents(np.c_[gaussian_filter1d(Q[:,0],8.,mode='nearest'),gaussian_filter1d(Q[:,1],8.,mode='nearest')]);n=np.c_[T_[:,1],-T_[:,0]];n=n if sum(onroad(q+a*.5) for q,a in zip(Q[::9],n[::9]))>sum(onroad(q-a*.5) for q,a in zip(Q[::9],n[::9])) else -n
        mv=np.array([next((s_ for s_ in np.arange(0,1.65,.05) if onroad(q+a*s_)>=need+.08),0.) for q,a in zip(Q,n)]);mv=gaussian_filter1d(maximum_filter1d(mv,61,mode='nearest'),22.,mode='nearest');Q=Q+n*mv[:,None];v=np.array([onroad(q) for q in Q]);_cnt['moved']+=1
    ok_=v>=need-.05;R_=[(x,y) for g,x,y in runs(ok_.tolist()) if g]
    if L_<=1.8:R_=[(x,y) for x,y in R_ if (y-x+1)>=.6*len(Q)]
    else:R_=[(x,y) for x,y in R_ if y-x>=5]
    _cnt['cut' if R_ else 'gone']+=1
    for x,y in R_:_new.append((k,w,[tuple(map(float,q)) for q in (rdp(Q[x:y+1],.02,8.) if y-x>1 else Q[x:y+1])]))
PAINT[:]=_new;_a=len(ARR);ARR[:]=[q for q in ARR if np.mean([onroad(p)>.0 for p in q])>.85];print('paint beside the street',dict(_cnt),'arrows gone',_a-len(ARR))
if __name__=='__main__':print(len(PADS),'pads',len(KB),'kerbs')
