"""World builder and binary writer shared by the browser game, the Unity project and the audit."""
from base import *
import gzip,struct
E_=614.4
PLASTER,BRICK,CLINKER,TILE,FELT,SHEET,CONC,PLANK,BOARD,CORR,PAVI,PAVR,SETT,ASPH,GRASS,FOREST,GRAVEL,SAND,BARK,FLAT=range(20)
WIN,SIGN,A33,A34,A35,A37=32,33,34,35,36,37          # window cells; atlases
MATT,SEMI,GALV,PAINT,CARGLASS,GLASS,LAMP,TAIL,DARK,WATER,FENCE=64,65,66,67,68,69,70,71,72,73,74
SIZE={PLASTER:2.4,BRICK:1.05,CLINKER:1.15,TILE:2.2,FELT:4.,SHEET:2.2,CONC:3.,PLANK:1.6,BOARD:1.7,CORR:1.6,PAVI:2.,PAVR:1.7,SETT:1.7,ASPH:2.4,GRAVEL:2.,SAND:3.,BARK:1.4,FLAT:2.4,GRASS:3.,FOREST:3.}
Y=np.array((0,1.,0));VT=np.dtype([('p','<f4',3),('n','<f4',3),('uv','<f4',2),('c','u1',4),('m','u1')])
HM=None
def hm():
    global HM
    if HM is None:HM=np.load(DATA+'Hm.npy')
    return HM
def ground(x,z):
    """height of the visible ground surface"""
    return samp_(hm(),x,z)
def samp_(a,x,z,res=.3):
    u=(np.atleast_1d(np.asarray(x,np.float32))+E_)/res-.5;v=(E_-np.atleast_1d(np.asarray(z,np.float32)))/res-.5;n=a.shape[0];i=np.clip(np.floor(v).astype(int),0,n-2);j=np.clip(np.floor(u).astype(int),0,n-2);f=np.clip(u-j,0,1);g=np.clip(v-i,0,1)
    r=(a[i,j]*(1-f)+a[i,j+1]*f)*(1-g)+(a[i+1,j]*(1-f)+a[i+1,j+1]*f)*g;return float(r[0]) if np.ndim(x)==0 else r
def rgb(c):return ((c>>16)&255,(c>>8)&255,c&255) if isinstance(c,(int,np.integer)) else tuple(int(min(255,max(0,round(v)))) for v in c[:3])
def nrm(v):v=np.asarray(v,float);return v/(np.linalg.norm(v)+1e-12)
class Obj:
    __slots__=('name','kind','src','ok','tri','col','far','near','c','lo','hi')
    def __init__(s,name,kind,src,ok,far,near):s.name,s.kind,s.src,s.ok,s.far,s.near=name,kind,src,ok,far,near;s.tri=[[],[],[],[]];s.col=[];s.c=None
class World:
    """objects own their triangles (class 0 = whole object, 1 = fine trim shown near, 2 = surface decals, 3 = cut-outs) and their colliders"""
    def __init__(s):s.objs=[];s.o=None;s.inst=collections.defaultdict(list);s.models={};s.st=collections.Counter()
    def begin(s,name,kind,src='',ok=False,far=9999,near=60):s.o=Obj(name,kind,src,ok,far,near);s.objs.append(s.o);return s.o
    # ---- geometry. Points run counter-clockwise seen from outside in a right-handed sense of (x,y,z) used by numpy cross
    def poly(s,P,uv,col,mat,cls=0,n=None):
        P=np.asarray(P,np.float32);k=len(P)
        if n is None:
            n=np.zeros(3)
            for i in range(1,k-1):n+=np.cross(P[i]-P[0],P[i+1]-P[0])
            n=nrm(n)
        uv=np.asarray(uv,np.float32)
        if mat<32 and np.ptp(uv,axis=0).max()<1e-6:      # tiled material without coordinates: planar mapping in metres
            n_=np.asarray(n,float);n_=n_ if n_.ndim==1 else n_[0];a_=np.array((-n_[2],0,n_[0])) if abs(n_[1])<.95 else np.array((1.,0,0));a_=nrm(a_);b_=nrm(np.cross(n_,a_));uv=np.stack([P@a_,P@b_],1)/SIZE.get(mat if mat<20 else {20:TILE,21:FELT,22:SHEET,23:CORR,24:FLAT}[mat],2.);uv=uv-np.floor(uv.min(0))
        v=np.zeros((k-2)*3,VT);ix=[q for i in range(1,k-1) for q in(0,i,i+1)];v['p']=P[ix];n=np.asarray(n,np.float32);v['n']=n if n.ndim==1 else n[ix];v['uv']=np.asarray(uv,np.float32)[ix];c=rgb(col) if not isinstance(col,np.ndarray) else None
        v['c'][:,:3]=c if c is not None else col[ix];v['c'][:,3]=255 if isinstance(col,(int,np.integer,np.ndarray)) or len(col)<4 else col[3];v['m']=mat;s.o.tri[cls].append(v)
    def quad(s,a,b,c,d,col,mat,cls=0,size=None,uv=None,n=None):
        """planar quad a,b,c,d; tiled in metres along ab / ad unless uv is given"""
        a,b,c,d=[np.asarray(q,float) for q in(a,b,c,d)]
        if uv is None:
            t=size or SIZE.get(mat,1.);L=np.linalg.norm(b-a)+1e-9;r=(b-a)/L;h=np.linalg.norm(np.cross(r,d-a))+1e-9;f=lambda q:((q-a)@r/t,np.linalg.norm(np.cross(r,q-a))/t);uv=[f(q) for q in(a,b,c,d)]
        s.poly([a,b,c,d],uv,col,mat,cls,n)
    def box(s,c,a,size,col,mat=MATT,cls=0,skip='',tile=None):
        """box centred at c, turned by a around y (unity sense), size w,h,d"""
        w,h,d=size;X=np.array((math.cos(a),0,-math.sin(a)))*w/2;Z=np.array((math.sin(a),0,math.cos(a)))*d/2;H=Y*h/2;c=np.asarray(c,float)
        for k,N,U,V in(('f',Z,-X,H),('b',-Z,X,H),('r',X,Z,H),('l',-X,-Z,H),('t',H,X,-Z),('u',-H,X,Z)):
            if k in skip:continue
            P=[c+N-U-V,c+N+U-V,c+N+U+V,c+N-U+V];nn=nrm(N)
            if np.cross(P[1]-P[0],P[2]-P[0])@nn<0:P=P[::-1]
            s.quad(*P,col,mat,cls,tile,n=nn)
    def tube(s,p,q,r0,r1,col,mat=MATT,k=8,cls=0,cap=False):
        p,q=np.asarray(p,float),np.asarray(q,float);d=nrm(q-p);a=nrm(np.cross(d,(0,0,1.) if abs(d[2])<.9 else(1.,0,0)));b=np.cross(d,a);L=np.linalg.norm(q-p);uu,vv=(math.tau*max(r0,r1)/SIZE[mat],1/SIZE[mat]) if mat==PLANK else (2.,1.)      # timber keeps its grain in true size
        for i in range(k):
            t0,t1=i*math.tau/k,(i+1)*math.tau/k;e0,e1=a*math.cos(t0)+b*math.sin(t0),a*math.cos(t1)+b*math.sin(t1)
            s.poly([p+e0*r0,p+e1*r0,q+e1*r1,q+e0*r1],[(i/k*uu,0),((i+1)/k*uu,0),((i+1)/k*uu,L*vv),(i/k*uu,L*vv)],col,mat,cls,np.array([e0,e1,e1,e0]))
            if cap:s.poly([q,q+e0*r1,q+e1*r1],[(0,0)]*3,col,mat,cls,d)
    # ---- colliders
    def wall(s,P,y0,y1):s.o.col.append(('ring',np.asarray(P,float).tolist(),float(y0),float(y1)))
    def wseg(s,a,b,y0,ya,yb):s.o.col.append(('ws',[float(a[0]),float(a[1])],[float(b[0]),float(b[1])],float(y0),float(ya),float(yb)))      # wall with a sloped upper edge, exact
    def foot(s,P,y0,y1):s.o.col.append(('foot',np.asarray(P,float).tolist(),float(y0),float(y1)))      # outline only, not solid by itself
    def cyl(s,x,z,r,y0,y1):s.o.col.append(('cyl',float(x),float(z),float(r),float(y0),float(y1)))
    def cbox(s,c,a,size):s.o.col.append(('box',[float(v) for v in c],float(a),[float(v) for v in size]))
    def put(s,model,x,y,z,rot=0.,sx=1.,sy=1.,tint=(255,255,255),sz=None):s.inst[model].append((x,y,z,rot,sx,sy,sx if sz is None else sz,*rgb(tint)))
def outward(P,n):
    """orders a polygon so that its cross product follows n"""
    P=[np.asarray(p,float) for p in P];m=np.zeros(3)
    for i in range(1,len(P)-1):m+=np.cross(P[i]-P[0],P[i+1]-P[0])
    return P if m@np.asarray(n,float)>=0 else P[::-1]
def earclip(P):
    """triangles (index triples) of a simple 2d polygon"""
    P=np.asarray(P,float);n=len(P);idx=list(range(n));ar=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n));idx=idx if ar>0 else idx[::-1];T=[];g=0
    cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(idx)>3 and g<4000:
        g+=1;best=None
        for k in range(len(idx)):
            i,j,l=idx[k-1],idx[k],idx[(k+1)%len(idx)];a,b,c=P[i],P[j],P[l];q=cr(a,b,c)
            if q<=1e-9:
                if abs(q)<1e-7:best=(1,k);break
                continue
            if any(m not in(i,j,l) and cr(a,b,P[m])>-1e-9 and cr(b,c,P[m])>-1e-9 and cr(c,a,P[m])>-1e-9 and min(np.hypot(*(P[m]-P[o])) for o in(i,j,l))>1e-6 for m in idx):continue
            best=(0,k);break
        if best is None:best=(0,0)
        z,k=best
        if not z:T.append((idx[k-1],idx[k],idx[(k+1)%len(idx)]))
        idx.pop(k)
    if len(idx)==3 and abs(cr(*[P[i] for i in idx]))>1e-9:T.append(tuple(idx))
    return T if ar>0 else [t[::-1] for t in T]
CS=51.2;NC=24
class Out:
    def __init__(s):s.a={};s.b=[];s.n=0
    def add(s,name,arr,t):
        arr=np.ascontiguousarray(arr);d=arr.tobytes();s.a[name]=[s.n,int(arr.size),t];s.b.append(d);s.n+=len(d);p=-len(d)%4;s.b.append(b'\0'*p);s.n+=p
def pk(v,cell=None):
    """vertices -> arrays; positions relative to the cell corner, 5 mm steps"""
    q=np.round(v['p']*200).astype(np.int32);return q
def centred(v,tile):
    """the map file holds +-32 repeats of a picture: on longer walls the picture starts in the middle, otherwise it was squeezed and slanted at the far end"""
    u=v['uv'].astype(float)
    if len(u)%3:return u
    t=u.reshape(-1,3,2);lo,hi=t.min(1),t.max(1);k=tile[::3]&((hi>31.9)|(lo<-31.9)).any(1);t[k]-=np.round((lo[k]+hi[k])/2)[:,None];n=int((tile[::3]&(np.abs(t).reshape(len(t),-1).max(1)>32)).sum())
    if n:print('  !! walls longer than 64 repeats of their picture:',n)
    return t.reshape(-1,2)
def index(v):
    """merge identical vertices; returns unique vertices and indices"""
    k=np.zeros(len(v),[('a','<i4',3),('n','i1',3),('m','u1'),('uv','<i2',2),('c','u1',4)]);k['a']=np.round(v['p']*200);k['n']=np.round(np.clip(v['n'],-1,1)*127);k['m']=v['m'];tile=v['m']<32;u=np.where(tile[:,None],centred(v,tile)/32,v['uv']);k['uv']=np.round(np.clip(u,-1,1)*32767);k['c']=v['c']
    b=k.view(np.dtype((np.void,k.dtype.itemsize)));_,i,j=np.unique(b,return_index=True,return_inverse=True);o=np.argsort(i);r=np.empty(len(i),np.int64);r[o]=np.arange(len(i));return k[i[o]],r[j.ravel()].astype(np.uint32)
