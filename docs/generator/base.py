"""Common ground for the generator. Arrays: row = south, column = east, origin (-HW,-HW). World points: x east, z north (Unity), counted from the middle of the zone.
The environment variable ZONE chooses the zone, for example ZONE=0_-1 for the one south of the first; without it the first zone 0_0 is built."""
import json,math,random,os,sys,collections,numpy as np,cv2
ZONE=tuple(int(q) for q in os.environ.get('ZONE','0_0').split('_'));HOME=ZONE==(0,0)                 # HOME: the first zone with its places made by hand
RAW='/home/claude/geo/';ROOT='/home/claude/v11/';GEO=RAW if HOME else RAW+'zones/%d_%d/'%ZONE;DATA=ROOT+'data/' if HOME else ROOT+'data/zones/%d_%d/'%ZONE;WEB=ROOT+'web/' if HOME else ROOT+'zones/%d_%d/'%ZONE;H0=62.0
os.makedirs(DATA,exist_ok=True);os.makedirs(WEB,exist_ok=True)
city=json.load(open('/home/claude/work/city.json' if HOME else GEO+'city.json'));poi=json.load(open(GEO+'poi.json'))
if HOME:
    for _j in (364,369,28,78,396,552):poi['extra'][_j]['bad']=True          # parts of new houses, now modelled as a whole (survey.py)
    # checked one by one against the aerial photo of 2026 (audit/extracheck.py): not structures
    VEHICLES=(170,126,221,327,490,332,146,509,171,559)                         # vans and campers: placed as vehicles, 559 is an excavator
    _no=dict(wagons=(115,120,134,141,147,250),heaps=(8,9,11,383,476,546,558,570,577,583),trees=(93,104,113,133,186,201,204,273,289,358,359,365,445,451,466,472,557,592,76),shade=(92,),court=(91,))
    for _j in (*VEHICLES,*sum(_no.values(),())):poi['extra'][_j]['bad']=True
    for _j in(308,334):poi['extra'][_j]['train']=True                             # two trains on the east siding: the aerial photo shows their roofs with the units on top, they are no sheds
    # bicycle shelters of the school: two long roofs instead of four loose pieces (corners read from the aerial photo, height from the surface model)
    for _j in (136,140,142,145):poi['extra'][_j]['bad']=True
    for _q in ([(394.5,239.0),(407.75,228.35),(405.2,225.0),(391.95,236.25)],[(390.6,234.4),(404.0,223.65),(401.55,220.5),(388.25,231.75)]):
        _m=[sum(v)/4 for v in zip(*_q)];poi['extra'].append(dict(p=[[x,-z] for x,z in _q],c=[_m[0],-_m[1]],L=17.1,W=4.1,a=51.3,h=2.2,ridge=2.2,eave=2.2,area=70.,fill=1.,rect=True,col=[150,130,112],train=False,open=True))
RIM=RAW+'zones/0_0/'                                           # the first zone once more from zone/data.py: rasters with apron, and what lies between the old lists and the border
def outside(p,m):
    """pieces of a line that lie outside of the square +-m"""
    o=[];c=[]
    for a,b in zip(p,p[1:]):
        a,b=np.array(a,float),np.array(b,float);t={0.,1.}
        for k in(0,1):
            for s in(-m,m):
                if (a[k]-s)*(b[k]-s)<0:t.add(float((s-a[k])/(b[k]-a[k])))
        t=sorted(t)
        for u,v in zip(t,t[1:]):
            q=a+(b-a)*(u+v)/2
            if np.abs(q).max()>m:
                if not c:c=[a+(b-a)*u]
                c.append(a+(b-a)*v)
            elif c:o.append(c);c=[]
    if c:o.append(c)
    return [[[round(float(x),2),round(float(y),2)] for x,y in q] for q in o if sum(np.hypot(*(q[i+1]-q[i])) for i in range(len(q)-1))>.5]
if HOME and os.path.exists(RIM+'poi.json'):
    _have={r[4] for r in city['R']};_c=json.load(open(RIM+'city.json'));_n=len(city['R'])
    for _g,_w,_k,_t,_i in _c['R']:
        _in=[q for q in _g if max(abs(q[0]),abs(q[1]))<=580]
        if _i in _have:city['R']+=[[q,_w,_k,_t,_i+'x'] for q in outside(_g,580)]
        elif not _in:city['R'].append([_g,_w,_k,_t,_i+'x'])
    _e=[e for e in json.load(open(RIM+'poi.json'))['extra'] if 545<max(abs(e['c'][0]),abs(e['c'][1]))<614.4 and not e['train']];_old=[e['c'] for e in poi['extra']]
    poi['extra']+=[e for e in _e if all(abs(e['c'][0]-c[0])+abs(e['c'][1]-c[1])>4 for c in _old)]
def roads(kinds=None):
    for g,w,k,n,*r in city['R']:
        if kinds is None or k in kinds:yield np.array([(a[0],-a[1]) for a in g],float),w,k,n,(r[0] if r else '')
RASTER=RIM if HOME and os.path.exists(RIM+'poi.json') else GEO;HW=640. if RASTER!=RAW else 600.        # half width of the measured rasters: an apron beyond the border at 614.4 m
def dop():return np.load(RASTER+'d.npy',mmap_mode='r')          # 0.2 m, BGR + near infrared
def hgt():return np.load(RASTER+'h.npy',mmap_mode='r')          # 0.2 m, surface model minus terrain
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
    u=((np.asarray(x)+HW)/res-.5).astype(np.float32);v=((HW-np.asarray(z))/res-.5).astype(np.float32);sh=u.shape;f=u.reshape(1,-1),v.reshape(1,-1);n=f[0].shape[1];o=[]
    for i in range(0,n,30000):o.append(cv2.remap(a,f[0][:,i:i+30000],f[1][:,i:i+30000],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,*(a.shape[2:])))
    return np.concatenate(o).reshape(sh+a.shape[2:])
