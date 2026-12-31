# places of things seen on a photo: pixel column of a 1700 px band + distance from the axis of the street, or the first house on the line of sight
import sys,math,pickle,numpy as np
_a=sys.argv;sys.argv=['x'];sys.path.insert(0,'/home/claude/rd');import kvs,net;sys.argv=_a
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
FP=pickle.load(open('/home/claude/sv/houses.pkl','rb'))[3];F=850/math.tan(math.radians(46));IDX=[i for i,p in enumerate(FP) if p.area>14];TR=STRtree([FP[i] for i in IDX])
SH={'9152841':-15.}
WY=net.ways();_P=np.concatenate([w.P for w in WY if w.name]);_T=np.concatenate([w.T for w in WY if w.name]);KD=cKDTree(_P)
def cam(ph):
    p=kvs.D[ph];h=math.radians(float(p['heading'] or 0));f=np.array([math.sin(h),math.cos(h)]);s=SH.get(p['sequenceId'],0.);return np.array([p['x'],p['z']])+f*s,h
def line(ph,px):
    c,h=cam(ph);a=h+math.atan((px-850)/F);return c,np.array([math.sin(a),math.cos(a)]),h
def ray(ph,px,mx=90.):
    c,d,_=line(ph,px);best=(None,1e9)
    for w in(-14,0,14):
        c,d,_=line(ph,px+w);l=LineString([c,c+d*mx])
        for k in TR.query(l,predicate='intersects'):
            x=l.intersection(FP[IDX[int(k)]]);r=x.distance(Point(c))
            if r<best[1]:best=(IDX[int(k)],r)
    return best
def axis(p):
    d,j=KD.query(p);return _P[j],_T[j]
def place(ph,px,off,dist=None):
    """x,z of a thing at a pixel column: off = metres right (+) or left (-) of the axis in the direction of view; dist = distance when it is known better"""
    c,d,h=line(ph,px)
    if dist:return c+d*dist
    A,t=axis(c);f=np.array([math.sin(h),math.cos(h)]);t=t if t@f>0 else -t;r=np.array([t[1],-t[0]]);best=None
    for s in np.arange(2.5,95,.25):
        p=c+d*s;A,t=axis(p);t=t if t@f>0 else -t;r=np.array([t[1],-t[0]]);e=abs((p-A)@r-off)
        if best is None or e<best[0]-1e-6:best=(e,s)
        if e<.2:break
    return c+d*best[1]
