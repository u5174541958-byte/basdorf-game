"""Common ground for the 0.9.5 generator. Arrays: row = south, column = east, origin (-600,-600). World points: x east, z north (Unity)."""
import json,math,random,os,sys,collections,numpy as np,cv2
GEO='/home/claude/geo/';ROOT='/home/claude/v10/';DATA=ROOT+'data/';H0=62.0
city=json.load(open('/home/claude/work/city.json'));poi=json.load(open(GEO+'poi.json'))
for _j in (364,369,28,78,396,552):poi['extra'][_j]['bad']=True          # parts of new houses, now modelled as a whole (survey.py)
# checked one by one against the aerial photo of 2026 (audit/extracheck.py): not structures
VEHICLES=(170,126,221,327,490,332,146,509,171,559)                         # vans and campers: placed as vehicles, 559 is an excavator
_no=dict(wagons=(115,120,134,141,147,250),heaps=(8,9,11,383,476,546,558,570,577,583),trees=(93,104,113,133,186,201,204,273,289,358,359,365,445,451,466,472,557,592,76),shade=(92,),court=(91,))
for _j in (*VEHICLES,*sum(_no.values(),())):poi['extra'][_j]['bad']=True
# bicycle shelters of the school: two long roofs instead of four loose pieces (corners read from the aerial photo, height from the surface model)
for _j in (136,140,142,145):poi['extra'][_j]['bad']=True
for _q in ([(394.5,239.0),(407.75,228.35),(405.2,225.0),(391.95,236.25)],[(390.6,234.4),(404.0,223.65),(401.55,220.5),(388.25,231.75)]):
    _m=[sum(v)/4 for v in zip(*_q)];poi['extra'].append(dict(p=[[x,-z] for x,z in _q],c=[_m[0],-_m[1]],L=17.1,W=4.1,a=51.3,h=2.2,ridge=2.2,eave=2.2,area=70.,fill=1.,rect=True,col=[150,130,112],train=False,open=True))
def roads(kinds=None):
    for g,w,k,n,*r in city['R']:
        if kinds is None or k in kinds:yield np.array([(a[0],-a[1]) for a in g],float),w,k,n,(r[0] if r else '')
def dop():return np.load(GEO+'d.npy',mmap_mode='r')          # 0.2 m, BGR + near infrared
def hgt():return np.load(GEO+'h.npy',mmap_mode='r')          # 0.2 m, surface model minus terrain
def rs(poly,step):
    """resample a polyline; returns points, unit directions, stations"""
    p=np.asarray(poly,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=max(1,int(round(s[-1]/step)));t=np.linspace(0,s[-1],n+1);q=np.stack([np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])],1)
    d=np.gradient(q,axis=0) if len(q)>1 else np.array([[1.,0]]);return q,d/(np.linalg.norm(d,axis=1,keepdims=True)+1e-9),t
def smooth(p,it=1):
    p=np.asarray(p,float)
    for _ in range(it):   # Chaikin corner cutting, ends fixed
        if len(p)<3:return p
        a,b=p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75;p=np.vstack([p[:1],np.stack([a,b],1).reshape(-1,2)[1:-1],p[-1:]])
    return p
def samp(a,x,z,res):
    """bilinear lookup in a raster of `res` metres per pixel"""
    u=((np.asarray(x)+600)/res-.5).astype(np.float32);v=((600-np.asarray(z))/res-.5).astype(np.float32);sh=u.shape;f=u.reshape(1,-1),v.reshape(1,-1);n=f[0].shape[1];o=[]
    for i in range(0,n,30000):o.append(cv2.remap(a,f[0][:,i:i+30000],f[1][:,i:i+30000],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,*(a.shape[2:])))
    return np.concatenate(o).reshape(sh+a.shape[2:])
