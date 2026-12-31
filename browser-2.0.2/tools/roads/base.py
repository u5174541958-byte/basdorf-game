# frames, free space and helpers for the road planner
import json,math,gzip,collections,pickle,sys,numpy as np,cv2
sys.path.insert(0,'/home/claude/rd')
from net import *
from shapely.geometry import Point,LineString,Polygon,box
from shapely.strtree import STRtree
A1=np.load('/home/claude/rd/l100in.npy');AD=np.load('/home/claude/rd/dw.npy')
GR=np.load('/home/claude/rd/rground.npy',mmap_mode='r');KD=np.load('/home/claude/yd/kind.npy')
def gnd(x,z):
    """height of the drawn ground, between the raster points"""
    u=min(max((x+520)*5-.5,0),10198.99);v=min(max((1520-z)*5-.5,0),10198.99);j=int(u);i=int(v);f=u-j;g=v-i;A=GR[i:i+2,j:j+2];return float((A[0,0]*(1-f)+A[0,1]*f)*(1-g)+(A[1,0]*(1-f)+A[1,1]*f)*g)
def kind(x,z):
    i,j=int((1523.4-z)/.6),int((x+523.2)/.6);return int(KD[i,j]) if 0<=i<3412 and 0<=j<3412 else 0
class Frame:
    """t along the axis in metres, o to the right of it"""
    def __init__(s,A):s.A=A;s.T=tangents(A);s.u=np.arange(len(A));s.s=float(np.hypot(*np.diff(A,axis=0).T).mean())
    def at(s,t,o=0.):
        n=len(s.A);k=min(max(t,0),n-1);x=np.interp(k,s.u,s.A[:,0]);z=np.interp(k,s.u,s.A[:,1]);tx=np.interp(k,s.u,s.T[:,0]);tz=np.interp(k,s.u,s.T[:,1]);l=math.hypot(tx,tz);tx/=l;tz/=l;d=t-k;return np.array((x+tz*o+tx*d,z-tx*o+tz*d))
    def dir(s,t):p=s.at(t);q=s.at(t+.5);r=s.at(t-.5);d=q-r;return d/np.hypot(*d)
    def loc(s,p):
        d=np.hypot(*(s.A-np.asarray(p)).T);i=int(d.argmin());best=None
        for k in(i-1,i):
            if 0<=k<len(s.A)-1:
                a,b=s.A[k],s.A[k+1];v=b-a;L=np.hypot(*v);f=float(np.clip((np.asarray(p)-a)@v/L/L,0,1));q=a+v*f;e=np.asarray(p)-q;o=(e[0]*v[1]-e[1]*v[0])/L;h=np.hypot(*e)
                if best is None or h<best[0]:best=(h,k+f,float(o))
        return best[1],best[2]
L1=Frame(A1);DW=Frame(AD)
yaw=lambda d:math.degrees(math.atan2(d[0],d[1]))%360           # the game's yaw: 0 = north, clockwise
vec=lambda a:np.array((math.sin(math.radians(a)),math.cos(math.radians(a))))
right=lambda d:np.array((d[1],-d[0]))
# ---- what is already there
S=json.load(open('/home/claude/rd/solids.json'));_g=[];_i=[]
for q in S:
    if q[0]==0:
        g=gnd((q[1]+q[3])/2,(q[2]+q[4])/2)
        if q[6]-g>.3 and q[5]-g<2.3:_g.append(LineString([(q[1],q[2]),(q[3],q[4]+1e-4)]));_i.append(.0)
    elif q[0]==1:
        g=gnd(q[1],q[2])
        if q[5]-g>.3 and q[4]-g<2.3:_g.append(Point(q[1],q[2]));_i.append(q[3])
_T=STRtree(_g);_i=np.array(_i);NEW=[]                             # NEW: (x,z,r) of everything placed by this planner
def clear(x,z,mx=3.):
    """distance to the nearest solid thing"""
    p=Point(x,z);d=mx
    for k in _T.query(p.buffer(mx)):d=min(d,_g[int(k)].distance(p)-_i[int(k)])
    for a,b,r in NEW:
        if abs(a-x)<mx+1 and abs(b-z)<mx+1:d=min(d,math.hypot(a-x,b-z)-r)
    return d
_y=open('/home/claude/w203/browser-2.0.2/dist/yards.bin','rb').read();_y=json.loads(gzip.decompress(_y) if _y[:2]==b'\x1f\x8b' else _y);WAYL=[];GATE=[]
for q in _y['plots']:
    ox,oz=q['o']
    for a in q['p']:
        c=np.array(a[5:14],float);P=[];w=a[4]/100;P.append(c.copy())
        for i in range(14,len(a),9):c=c+np.array(a[i:i+9]);P.append(c.copy())
        P=[(ox+v[3]/100,oz+v[4]/100) for v in P]
        if len(P)>1:WAYL.append((LineString(P),w/2))
    for a in q['g']:GATE.append((ox+a[1]/100,oz+a[2]/100,a[6]/200+.3))
_W=STRtree([w[0] for w in WAYL]);_gp=STRtree([Point(g[0],g[1]) for g in GATE])
def onway(x,z,m=.35):
    p=Point(x,z)
    for k in _W.query(p.buffer(4)):
        if WAYL[int(k)][0].distance(p)<WAYL[int(k)][1]+m:return True
    for k in _gp.query(p.buffer(6)):
        g=GATE[int(k)]
        if math.hypot(g[0]-x,g[1]-z)<g[2]+m:return True
    return False
def ok(x,z,c=.32,edge=.35,road=True):
    """a post may stand here"""
    if road and sd(x,z)>-edge:return False
    return clear(x,z)>=c and not onway(x,z)
def spot(p,d,n,along=(0,1,-1,2,-2,3,-3,4,-4,5,-5,6),off=(0.,.3,-.25,.6,.9,1.3,1.8),c=.32,edge=.4,paved=True):
    """free place for a post near p: slides along the street (direction d) and away from it (n)"""
    p=np.array(p,float);best=None
    for a in along:
        for b in off:
            q=p+d*a+n*b
            if not ok(*q,c,edge):continue
            k=kind(*q);cost=abs(a)*.6+abs(b)*1.2+(1.4 if k==3 else 0)+(0 if clear(*q)>.6 else .5)
            if best is None or cost<best[0]:best=(cost,q)
        if best and best[0]<abs(a)*.6:break
    return None if best is None else best[1]
