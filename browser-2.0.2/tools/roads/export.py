# packs the street plan for the game: roads.bin (gzip JSON) and road-signs.webp; what the old map loses is listed as triangle runs and collider places
from plan4 import *
import subprocess,os
OUTF=sys.argv[1] if len(sys.argv)>1 else 'roads.bin'
# ---- 2.0.5: nothing of the street stands on private ground
import pickle as _pk
from shapely import prepare as _pr,contains_xy as _cx
from shapely.geometry import LineString as _LS,Point as _PT
_PV=_pk.load(open('/home/claude/fx/private.pkl','rb'))['PV'];_P2=_PV.buffer(-.2);_pr(_P2);_pr(_PV);_in=lambda x,z:bool(_cx(_P2,x,z));_n=collections.Counter()
def _cut(P,buf=0.):
    l=_LS(P)
    if not l.intersects(_P2):return [P]
    d=l.difference(_PV.buffer(buf) if buf else _PV);o=[list(map(tuple,g.coords)) for g in (d.geoms if hasattr(d,'geoms') else [d]) if g.geom_type=='LineString' and g.length>.5];_n['line m']+=l.length-sum(_LS(q).length for q in o);return o
KB[:]=[(h,w,q,c,n,st) for h,w,P,c,n,st in KB for q in _cut(P,.12)];DE[:]=[(k,w,q,s_) for k,w,P,s_ in DE for q in _cut(P)]
def _out(o):
    "signs, cabinets and plates step out of a private plot when public ground without carriageway is close"
    if not _in(o[1],o[2]):return True
    _n['objects']+=1;p=_PT(o[1],o[2])
    if o[0]=='ln':return False
    b=_PV.boundary;q=b.interpolate(b.project(p));d=math.hypot(q.x-o[1],q.y-o[2])
    if d>2.6 or d<1e-6:_n['objects gone']+=1;return False
    e=1+.32/d;o[1]=round(o[1]+(q.x-o[1])*e,3);o[2]=round(o[2]+(q.y-o[2])*e,3);_n['objects moved']+=1;return not _in(o[1],o[2])
O[:]=[o for o in O if _out(o)]
CAP[:]=[q for q in CAP if not _in(q[1],q[2])];LEAF[:]=[q for q in LEAF if not _in(q[0],q[1])];WEED[:]=[q for q in WEED if not _in(q[0],q[1])];DRAIN[:]=[q for q in DRAIN if not _in(q[0],q[1])]
print('taken off private ground',{k:round(v) for k,v in _n.items()})
json.dump(sorted(NM),open('names.json','w'),ensure_ascii=False)
subprocess.run(['python3','atlas.py'],check=True,stdout=subprocess.DEVNULL)
CE=json.load(open('cells.json'));names=json.load(open('names.json'))
TS_=38.4;tiles={}
def tile(x,z):
    k=(math.floor(x/TS_),math.floor(z/TS_))
    if k not in tiles:tiles[k]=dict(k_=f'{k[0]//4},{k[1]//4}',o=[],p=[],a=[],c=[],d=[],k=[],l=[],w=[],pad=[])
    return tiles[k]
cm=lambda v:int(round(float(v)*100))
def enc(P):
    o=[];x=z=0
    for a,b in P:u,v=cm(a),cm(b);o+=[u-x,v-z];x,z=u,v
    return o
_px=[(p,math.cos(math.radians(p['a'])),math.sin(math.radians(p['a']))) for p in PADS]
def gy(x,z):
    """finished surface: drawn ground or the raised surface on it"""
    y=gnd(x,z)
    for p,c,s in _px:
        dx,dz=x-p['x'],z-p['z'];u=(dx*c-dz*s)/p['d'];v=(dx*s+dz*c)/p['d']
        if u<0 or v<0 or u>p['nx']-1 or v>p['nz']-1:continue
        i=min(p['nx']-2,int(u));j=min(p['nz']-2,int(v));f=u-i;g=v-j;o=j*p['nx']+i;n=p['nx'];w=((1-f)*(1-g),f*(1-g),(1-f)*g,f*g);k=(o,o+1,o+n,o+n+1);h=sum(a*p['H'][b] for a,b in zip(w,k))/200
        if h>.002:y=max(y,sum(a*p['Y'][b] for a,b in zip(w,k))/200)
    return y
def surf(x,z):
    """what is drawn below paint and strips: the ground or a raised surface with its small offset"""
    y=gnd(x,z)
    for p,c,s in _px:
        dx,dz=x-p['x'],z-p['z'];u=(dx*c-dz*s)/p['d'];v=(dx*s+dz*c)/p['d']
        if u<0 or v<0 or u>p['nx']-1 or v>p['nz']-1:continue
        n=p['nx'];i=min(n-2,int(u));j=min(p['nz']-2,int(v));f=u-i;g=v-j;o=j*n+i
        if not p['M'][j*(n-1)+i]:continue
        w=((1-f)*(1-g),f*(1-g),(1-f)*g,f*g);k=(o,o+1,o+n,o+n+1)
        if 'E' in p and sum(a*p['E'][b] for a,b in zip(w,k))<64:continue
        if 'S' in p and (sum(a*p['V'][b] for a,b in zip(w,k))-128)/50<-2.53 and (sum(a*p['S'][b] for a,b in zip(w,k))-128)/50<-.02:continue
        y=max(y,sum(a*p['Y'][b] for a,b in zip(w,k))/200+.008)
    return y
def lifted(A,B,YA,YB,dy,cap=.03):
    """heights of both borders so that nothing below shows through between the points"""
    A,B=np.asarray(A,float),np.asarray(B,float);YA,YB=list(YA),list(YB);ad=[0.]*len(A)
    for i in range(len(A)-1):
        L=np.hypot(*(A[i+1]-A[i]));q=2 if np.hypot(*(B[i]-A[i]))<.2 else 4;n=max(2,int(L/.2)+1);w=0.
        for a in range(n+1):
            t=a/n
            for b in range(q+1):
                u=b/q;p=(A[i]*(1-t)+A[i+1]*t)*(1-u)+(B[i]*(1-t)+B[i+1]*t)*u;w=max(w,surf(*p)-((YA[i]*(1-t)+YA[i+1]*t)*(1-u)+(YB[i]*(1-t)+YB[i+1]*t)*u)-dy)
        if w>.0005:w=min(cap,w+.002);ad[i]=max(ad[i],w);ad[i+1]=max(ad[i+1],w)
    return [a+b for a,b in zip(YA,ad)],[a+b for a,b in zip(YB,ad)]
y5=lambda v:int(round(v*200))
def enc3(P,Y=None):
    o=[];x=z=y=0
    for i,p in enumerate(P):u,v,w=cm(p[0]),cm(p[1]),y5(gy(p[0],p[1]) if Y is None else Y[i]);o+=[u-x,v-z,w-y];x,z,y=u,v,w
    return o
PADC=[((p['x']+(p['nx']-1)*p['d']/2*c+(p['nz']-1)*p['d']/2*s,p['z']-(p['nx']-1)*p['d']/2*s+(p['nz']-1)*p['d']/2*c),math.hypot(p['nx'],p['nz'])*p['d']/2) for p,c,s in _px if max(p['H'])>4]
def edges(P,w):
    """left and right border of a band of width w, mitred"""
    P=np.asarray(P,float);L=[];R=[]
    for i in range(len(P)):
        a=P[max(0,i-1)];b=P[min(len(P)-1,i+1)];d=b-a;l=max(np.hypot(*d),1e-9);m=np.array((d[1],-d[0]))/l*w/2;L.append(P[i]-m);R.append(P[i]+m)
    return L,R
def split(P,mx=5.):
    """pieces of a line that lie in one tile each; long pieces get more points so that they follow the ground"""
    Q=[P[0]]
    for a,b in zip(P,P[1:]):
        n=max(1,math.ceil(math.dist(a,b)/(min(mx,.7) if any(math.dist(((a[0]+b[0])/2,(a[1]+b[1])/2),c)<r+math.dist(a,b)/2 for c,r in PADC) else mx)));Q+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(1,n+1)]
    def bend(a,b,d=0):
        l=math.dist(a,b);ya,yb=gy(*a),gy(*b)
        if l<.3 or d>4:return []
        n=max(3,int(l/.15));at=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
        if max(abs(gy(*at(i/n))-ya-(yb-ya)*i/n) for i in range(1,n))<.005:return []
        c=at(.5);return bend(a,c,d+1)+[c]+bend(c,b,d+1)
    R=[Q[0]]
    for a,b in zip(Q,Q[1:]):R+=bend(a,b)+[b]
    Q=R;cur=[Q[0]];key=None
    for a,b in zip(Q,Q[1:]):
        k=(math.floor((a[0]+b[0])/2/TS_),math.floor((a[1]+b[1])/2/TS_))
        if key is not None and k!=key:yield key,cur;cur=[a]
        key=k;cur.append(b)
    if len(cur)>1:yield key,cur
for o in O:
    if o[0]=='is':o[4]=[[*r,round(gy(r[0],r[1]),3),round(gy(r[2],r[3]),3)] for r in o[4]]
    if o[0]=='ck':o[4]=[[*r,round(gy(r[0],r[1]),3),round(gy(r[2],r[3]),3)] for r in o[4]]
    tile(o[1],o[2])['o'].append(o)
off=0
for k,w,P in PAINT:
    P=[tuple(map(float,p)) for p in P]
    for (i,j),Q in split(P,1.2 if k in 'sbul' else 2.4):
        t=tile((i+.5)*TS_,(j+.5)*TS_)['p']
        a,b=edges(Q,w);dy={'s':.011,'b':.009,'l':.009}.get(k,.010)
        if w>.3:ya,yb=lifted(a,b,[gy(*p) for p in a],[gy(*p) for p in b],dy);t.append([k,-1,enc3(a,ya),enc3(b,yb)])
        else:y=[gy(*p) for p in Q];t.append([k,cm(w),enc3(Q,lifted(a,b,y,y,dy)[0])])
for q in ARR:tile(*np.mean(q,axis=0))['a'].append(enc3(q))
_GR=np.asarray(GR)
def gndv(q):
    """heights of the drawn ground for many points"""
    u=np.clip((q[...,0]+520)*5-.5,0,10198.99);v=np.clip((1520-q[...,1])*5-.5,0,10198.99);j=u.astype(int);i=v.astype(int);f=u-j;g=v-i;return (_GR[i,j]*(1-f)+_GR[i,j+1]*f)*(1-g)+(_GR[i+1,j]*(1-f)+_GR[i+1,j+1]*f)*g
ss_=lambda h:np.clip((np.asarray(h,float)+.012)/.022,0,1)            # 0 where a kerb end lies below the ground
for h,w,P,c,n,st in KB:
    P=np.asarray(P,float);V,_u=resample(P[:,:2],.6)
    if P.shape[1]>2:_t=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];h=np.interp(_u,_t,P[:,2])
    else:h=np.full(len(V),float(h))
    tg=tangents(V);m=np.c_[tg[:,1],-tg[:,0]];G=lambda e:np.array([gy(*(p+q*e)) for p,q in zip(V,m)]);S1=lambda a,s_:gaussian_filter1d(a,s_,mode='nearest')
    y0=S1(np.minimum(G(-.05),G(-.22)),1.6);bh=S1(np.maximum(G(w+.05),G(w+.2)),1.2);_lo=ss_(h);top=np.maximum(y0+h,bh+.004+.008*(h>.05)-(1-_lo)*.05);top=S1(top,1.);hm=np.max([gndv(V+m*e+tg*s_) for e in(.0,w/2,w) for s_ in(-.3,-.2,-.1,0,.1,.2,.3)],axis=0);nd=np.clip(hm+.005-top,0,.12)*_lo;top=top+np.maximum(nd,S1(maximum_filter1d(nd,5,mode='nearest'),1.));bk=G(w+.36)+.008
    # as few points as the shape allows, heights belong to the kept points
    K_=[0];a=0
    while a<len(V)-1:
        b=a+1
        while b+1<len(V) and np.hypot(*(V[b+1]-V[a]))<=4.:
            d=V[b+1]-V[a];l=max(np.hypot(*d),1e-9);q=V[a+1:b+1]-V[a];t_=np.arange(1,b-a+1)/(b+1-a)
            if np.abs(q[:,0]*d[1]-q[:,1]*d[0]).max()/l>.02 or any(np.abs(A_[a+1:b+1]-(A_[a]+(A_[b+1]-A_[a])*t_)).max()>e_ for A_,e_ in((y0,.012),(top,.006),(bk,.02))) or (top[a]+(top[b+1]-top[a])*t_-hm[a+1:b+1]<.002).any() and (top[a+1:b+1]-hm[a+1:b+1]>=.002).all():break
            b+=1
        K_.append(b);a=b
    cur=[K_[0]];key=None
    def put(key,cur):
        q=[V[i_] for i_ in cur];tile((key[0]+.5)*TS_,(key[1]+.5)*TS_)['k'].append([cm(w),enc3(q,[y0[i_] for i_ in cur]),[y5(top[i_]-y0[i_]) for i_ in cur],c,n]+([[y5(bk[i_]-top[i_]) for i_ in cur]] if st else []))
    for a,b in zip(K_,K_[1:]):
        k=(math.floor((V[a][0]+V[b][0])/2/TS_),math.floor((V[a][1]+V[b][1])/2/TS_))
        if key is not None and k!=key:put(key,cur);cur=[a]
        key=k;cur.append(b)
    if len(cur)>1:put(key,cur)
for k,w,P,s in DE:
    t=tile(*P[len(P)//2])['d']
    if w>.3:a,b=edges(P,w);t.append([k,-1,enc3(a),int(round(s*100)),enc3(b)])
    else:t.append([k,cm(w),enc3(P),int(round(s*100))])
_SZ=dict(W=(.17,.17),G=(.17,.17),H=(.34,.22),T=(.9,.66),B=(.78,.78))
for k,x,z,a in CAP:
    e_=.3;x,z=cm(x)/100,cm(z)/100;y=gy(x,z);gx=(gy(x+e_,z)-gy(x-e_,z))/(2*e_);gz=(gy(x,z+e_)-gy(x,z-e_))/(2*e_);w,h=_SZ[k];C_,S_=math.cos(math.radians(a)),math.sin(math.radians(a));up=0.
    for i in range(5):
        for j in range(5):u=(i/4-.5)*w;v=(j/4-.5)*h;X=u*C_+v*S_;Z=v*C_-u*S_;up=max(up,gy(x+X,z+Z)-(y+X*gx+Z*gz)-.005)
    tile(x,z)['c'].append([k,cm(x),cm(z),a,y5(y+min(up,.03)),int(round(gx*1000)),int(round(gz*1000))])
for x,z,s,a in LEAF:
    if not inn2((x,z)):continue
    y=gy(x,z);up=max(gy(x+i*s*.36,z+j*s*.36) for i in(-1,0,1) for j in(-1,0,1))-y-.011
    if up<.022:tile(x,z)['l'].append([cm(x),cm(z),cm(s),int(a),y5(y+max(0.,up))])
for x,z,s,a in DRAIN:tile(x,z)['l'].append([cm(x),cm(z),cm(s),int(a),y5(gy(x,z)),1])
for x,z,s,a in WEED:
    if inn2((x,z)) and clear(x,z,.4)>.02:tile(x,z)['w'].append([cm(x),cm(z),cm(s),int(a),cm(gy(x,z))])
for i,p in enumerate(PADS):
    c,s=math.cos(math.radians(p['a'])),math.sin(math.radians(p['a']));u=(p['nx']-1)*p['d']/2;v=(p['nz']-1)*p['d']/2;tile(p['x']+u*c+v*s,p['z']-u*s+v*c)['pad'].append(i);p['R']=[enc(r) for r in p['R']];p.pop('name',None)
# ======== what disappears from the old map
sys.path.insert(0,'/home/claude/yd');_d=os.getcwd();os.chdir('/home/claude/yd')
from game import Part,ground,M
os.chdir(_d)
_c={}
def part(k):
    if k not in _c:_c[k]=Part(k).mesh()
    return _c[k]
HI=collections.defaultdict(set);RM=collections.defaultdict(set)
def near(x,z,r):
    for i in range(math.floor((x-r)/153.6),math.floor((x+r)/153.6)+1):
        for j in range(math.floor((z-r)/153.6),math.floor((z+r)/153.6)+1):
            k=f'{i},{j}'
            if k not in M['chunks']:continue
            h=part(k)
            if h is None:continue
            V,N_,mt,uv,col,ix=h;c=V[ix].mean(1);t=np.flatnonzero(np.hypot(c[:,0]-x,c[:,2]-z)<r);yield k,t,c[t],mt[ix[t,0]],col[ix[t,0]][:,:3]
def gone(x,z,r,cols,mats=(64,65,66),keep=(),post=()):
    n=0
    for k,t,c,m,col in near(x,z,r):
        C=set(cols);s=np.isin(m,mats)&np.array([tuple(q) in C for q in col.tolist()],bool)
        if post:
            q=np.array([tuple(q)==(150,156,160) for q in col.tolist()],bool)&(m==66)
            for a,b in keep:q&=np.hypot(c[:,0]-a,c[:,2]-b)>.35
            s|=q
        HI[k].update(t[s].tolist());n+=int(s.sum())
    return n
SG=[(24,30,28),(30,40,36),(190,28,22),(55,43,16),(19,45,27),(127,132,136),(236,196,30)]
print('old signals',gone(57,298,27,SG,keep=((39.95,300.9),),post=1),gone(145,-188,10,SG,post=1))
SIG=[(44.9,311.7),(48.1,289.0),(67.8,288.9),(64.9,305.0),(43.74,298.66),(70.59,292.09),(139.7,-186.4),(149.5,-190.3),(140.46,-191.64),(148.69,-184.92)]
HST=[(33.49,385.54),(37.33,342.14),(327.92,309.3)];n=0
for x,z in HST:
    for k,t,c,m,col in near(x,z,.7):s=np.isin(m,(36,64))&(c[:,1]-ground(c[:,0],c[:,2])>-.3);HI[k].update(t[s].tolist());n+=int(s.sum())
for x,z in((151.15,1498.24),):
    for k,t,c,m,col in near(x,z,1.):s=np.isin(m,(33,36,64,66,67))&(c[:,1]-ground(c[:,0],c[:,2])>-.3);HI[k].update(t[s].tolist());n+=int(s.sum())
print('old stop posts',n)
SO=json.load(open('solids.json'));pk=pickle.load(open('oldpaint.pkl','rb'));n=0;kept=[]
for k,ts,Ps,_n in pk:
    for t,P in zip(np.asarray(ts).ravel(),np.asarray(Ps,float)):
        c=P.reshape(-1,3).mean(0);p=(c[0],c[2]);t0,o0=L1.loc(p);u0,v0=DW.loc(p);a=abs(o0)<14 and -30<t0<2300;b=abs(v0)<14 and 118<u0<322
        if a or b:HI[k].add(int(t));n+=1
        else:kept.append(p)
print('old paint',n,'kept',len(kept))
json.dump([[round(float(v),1) for v in p] for p in kept],open('/tmp/kept.json','w'))
def rmc(x,z,r=.45,hmin=1.5):
    m=0
    for q in SO:
        if q[0]==1 and math.hypot(q[1]-x,q[2]-z)<r and q[5]-q[4]>hmin and q[3]<.4:
            k=f'{math.floor(q[1]/153.6)},{math.floor(q[2]/153.6)}'
            for a in{math.floor(q[1]*100+.5),math.floor(q[1]*100),math.ceil(q[1]*100)}:
                for b in{math.floor(q[2]*100+.5),math.floor(q[2]*100),math.ceil(q[2]*100)}:
                    if abs(a-q[1]*100)<.62 and abs(b-q[2]*100)<.62:RM[k].add((a,b))
            m+=1
    return m
print('old colliders',[rmc(*p) for p in SIG],[rmc(*p,.4,.8) for p in HST+[(151.15,1498.24)]])
# kerb stones of the old map that lie under the new ones
_m=gzip and json.JSONDecoder().raw_decode((lambda s:s[s.index('if(!window.__noboot)start(')+26:])(open('/home/claude/basdorf-check/browser-2.0.2/dist/index.html',encoding='utf8').read()))[0]
_k=[];[_k.append((a[0]+(b[0]-a[0])*i/4,a[1]+(b[1]-a[1])*i/4)) for h,w,P,c,n,st in KB for a,b in zip(P,P[1:]) for i in range(4)];_K=cKDTree(np.array(_k));curb={};nk=[0,0]
for k,l in _m['curbRuns'].items():
    g=[]
    for i,r in enumerate(l):
        c=((r[0]+r[6])/2,(r[2]+r[8])/2);nk[0]+=1
        if _K.query(c)[0]<1.3 or atstop(np.array(c)) or inband(np.array(c)) or inwide(c) or _in(*c):g.append(i);nk[1]+=1
    if g:curb[k]=g
print('old kerb pieces',nk[0],'replaced',nk[1])
hide={}
for k,s in HI.items():
    l=sorted(s);o=[];i=0;a=0
    while i<len(l):
        j=i
        while j+1<len(l) and l[j+1]==l[j]+1:j+=1
        o+=[l[i]-a,j-i+1];a=l[i];i=j+1
    if o:hide[k]=o
# kerbs that are part of the drawn ground lose their concrete look where new ones stand
from game import parts as _parts
_k2=[(a[0]+(b[0]-a[0])*i/8,a[1]+(b[1]-a[1])*i/8) for h,w,P,c,n,st in KB for a,b in zip(P,P[1:]) for i in range(8)];_K2=cKDTree(np.array(_k2));grd={};ng=[0,0]
for k in _parts:
    p=Part(k);n4=p.get('gn');v=np.flatnonzero(n4[:,3]>1)
    if not len(v):continue
    g=p.get('gp').astype(float);xz=np.c_[g[v,0]*.02+p.x,g[v,2]*.02+p.z];d,_=_K2.query(xz);ng[0]+=len(v);d=np.where([inwide(q) if abs(q[0]-112)<30 and abs(q[1]-1477)<25 else False for q in xz],0,d);d=np.where(_cx(_P2,xz[:,0],xz[:,1]),0,d);v=v[d<1.8];ng[1]+=len(v);o=[];i=0;a=0
    while i<len(v):
        j=i
        while j+1<len(v) and v[j+1]==v[j]+1:j+=1
        o+=[int(v[i]-a),j-i+1];a=int(v[i]);i=j+1
    if o:grd[k]=o
print('kerb points of the ground',ng[0],'covered by the look of the ground',ng[1],'runs',sum(len(v)//2 for v in grd.values()))
lamp=[]
for o in O:
    v=vec(o[3])
    if o[0]=='zl':lamp.append([round(float(o[1]+v[0]*1.65),2),round(gy(o[1],o[2])+5.2,2),round(float(o[2]+v[1]*1.65),2),2])
    if o[0]=='sh':lamp.append([round(float(o[1]-v[0]*.4),2),round(gy(o[1],o[2])+2.25,2),round(float(o[2]-v[1]*.4),2),10])
push=[];radar=None
for o in O:
    P=o[7] if o[0]=='ms' else o[4] if o[0]=='pp' else []
    for a,g,b in P:
        if b:v=vec(a);push.append([round(float(o[1]+v[0]*.35),2),round(float(o[2]+v[1]*.35),2),g])
    if o[0]=='sd':radar=[o[1],o[2],o[3]]
J_=dict(v=204,src='KartaView CC BY-SA 4.0 (nur angesehen), OpenStreetMap ODbL, GeoBasis-DE/LGB dl-de/by-2-0 (Daten geaendert)',cells=CE,nameId={n:f'N{i}' for i,n in enumerate(names)},tiles=[{a:b for a,b in t.items() if b!=[] or a in('o','p','a','c')} for t in tiles.values()],pads=PADS,hide=hide,rm={k:sorted(map(list,v)) for k,v in RM.items()},push=push,radar=radar,curb=curb,lights=lamp,ground=grd)
raw=json.dumps(J_,ensure_ascii=False,separators=(',',':')).encode();open(OUTF,'wb').write(gzip.compress(raw,9,mtime=0))
print(len(tiles),'tiles',len(raw),'bytes, packed',os.path.getsize(OUTF),'push',push,'radar',radar,'hidden triangles',sum(sum(h[1::2]) for h in hide.values()))
print({k:sum(len(t[k]) for t in tiles.values()) for k in('o','p','a','c','d','k','l','w','pad')})
