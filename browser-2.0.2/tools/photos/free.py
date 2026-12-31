# where may a post or a sign stand? outside carriageway, private plots, gates, fences, trees, other street things and houses
import sys,json,math,pickle,collections,numpy as np
sys.path.insert(0,'/home/claude/lt');sys.path.insert(0,'/home/claude/rd')
from scene import *
import net
from scipy.spatial import cKDTree
from shapely.geometry import Point,LineString
from shapely.strtree import STRtree
from shapely import contains_xy,prepare
Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'));X=pickle.load(open('/home/claude/yd/extract.pkl','rb'));NM=[m['name'] for m in json.load(open('/home/claude/vg/models.json'))]
PV=pickle.load(open('/home/claude/fx/private.pkl','rb'));PV=PV['PV'] if isinstance(PV,dict) else PV;prepare(PV)
gates=np.array([(g[1],g[2],g[6]) for z in Z for g in z['g']],float);GT=cKDTree(gates[:,:2]);FL=[];FO=[]
for z in Z:
    for s,_,P in z['f']:
        if len(P)>1:FL.append(LineString([(p[0],p[1]) for p in P]));FO.append((z['n'],z['fs'][s][2]/100))
    for h in z['h']:
        if len(h[3])>1:FL.append(LineString([(p[0],p[1]) for p in h[3]]));FO.append((z['n'],h[1]))
FS=STRtree(FL);tree=np.array([(q[3],q[5]) for q in X['I'] if any(t in NM[q[2]] for t in('linden','maple','oak','horn','fruit','birch','pine','spruce'))],float);shr=np.array([(q[3],q[5]) for q in X['I'] if 'shrub' in NM[q[2]] or 'hedge' in NM[q[2]] or 'car' in NM[q[2]]],float);TT,TS=cKDTree(tree),cKDTree(shr)
def _xy(o):v=[t for t in o if isinstance(t,(int,float)) and not isinstance(t,bool)];return (v[0],v[1]) if len(v)>1 else None
ob=[(q[2],q[3]) for q in X['C']]+[p for l in json.load(open('/home/claude/rd/objects2.json')).values() for o in l for p in [_xy(o)] if p]+[(l[0],l[2]) for l in json.load(open('/home/claude/oldlights.json')) if l[3]<8]+[(q['x'],q['z']) for q in pickle.load(open('/home/claude/lt/poles.pkl','rb'))];OT=cKDTree(np.array(ob,float))
TOWN=Town();DIR=np.array([[math.cos((b+.5)/5.09296),0,math.sin((b+.5)/5.09296)] for b in range(32)])
def wall(x,z,y):return float(np.nanmin(TOWN.ray(np.tile([x,y,z],(32,1)),DIR,24.)[0]))
RC=np.load('/home/claude/rl/roadcell.npy')
def paved(x,z):
    """share of driven paving in the 3 m round this place (drives and yard entrances included)"""
    i,j=int(math.floor(x+700)),int(math.floor(z+700));return float(RC[max(0,i-1):i+2,max(0,j-1):j+2].mean())
own=[]
def ok(x,z,r=.0,plot=False,fence=.34):
    if net.sd(x,z)>-.45-r or paved(x,z)>.5:return 'road'
    if not plot and contains_xy(PV,x,z):return 'plot'
    d,j=GT.query((x,z),3)
    if any(a<gates[k,2]/2+.95+r for a,k in zip(d,j)):return 'gate'
    p=Point(x,z);k=FS.nearest(p)
    if FL[k].distance(p)<fence+r:return 'fence'
    if TT.query((x,z))[0]<.9+r*.5:return 'tree'
    if TS.query((x,z))[0]<.7+r*.5:return 'shrub'
    if OT.query((x,z))[0]<1.1+r:return 'object'
    if own and min(math.hypot(a-x,b-z) for a,b in own)<1.1+r:return 'own'
    if wall(x,z,float(ground(x,z))+1.6)<.7+r:return 'house'
    return ''
def spot(p,r=0.,test=None,reach=7.,plot=False,why=None):
    """nearest free place to p"""
    best=None
    for d in np.arange(0,reach+.01,.45):
        n=1 if d==0 else max(6,int(2*math.pi*d/.7))
        for i in range(n):
            a=2*math.pi*i/n;q=(p[0]+d*math.cos(a),p[1]+d*math.sin(a));w=ok(*q,r,plot)
            if why is not None and w:why[w]+=1
            if not w and (test is None or test(q)):return np.array(q)
    return None
