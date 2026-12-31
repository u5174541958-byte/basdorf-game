# street lamps for the streets that have none in the game: every 36 m or so, on the verge, clear of gates, trees and signs -> poles.pkl
# Type as on the open street photos: blue post with a hat (Bahnstrasse, Nelkenstrasse, Waldheimstrasse), old arm mast in Blumenstrasse. The exact places are assumed.
import sys,json,math,pickle,collections,numpy as np
sys.path.insert(0,'/home/claude/lt');sys.path.insert(0,'/home/claude/rd')
from scene import *
import net
from scipy.spatial import cKDTree
from shapely.geometry import Point,LineString
from shapely.strtree import STRtree
from shapely import contains_xy,prepare
Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'));X=pickle.load(open('/home/claude/yd/extract.pkl','rb'));NM=[m['name'] for m in json.load(open('/home/claude/vg/models.json'))]
PV=pickle.load(open('/home/claude/fx/private.pkl','rb'));PV=PV['PV'] if isinstance(PV,dict) and 'PV' in PV else PV;print(type(PV),list(PV)[:4] if isinstance(PV,dict) else '')
E=[(l[0],l[2]) for l in json.load(open('/home/claude/oldlights.json')) if l[3]<8]
S=json.load(open('/home/claude/w205/browser-2.0.2/dist/streets.json'))['lamps'];E+=[(q[1],q[3]) for l in S.values() for q in l];E=[tuple(map(float,e)) for e in E];n0=len(E)
gates=np.array([(g[1],g[2],g[6]) for z in Z for g in z['g']],float);GT=cKDTree(gates[:,:2]);FL=[LineString([(p[0],p[1]) for p in P]) for z in Z for _,_,P in z['f'] if len(P)>1]+[LineString(h[3]) for z in Z for h in z['h'] if len(h[3])>1];FS=STRtree(FL)
tree=np.array([(q[3],q[5]) for q in X['I'] if any(t in NM[q[2]] for t in('linden','maple','oak','horn','fruit','birch','pine','spruce'))],float);shr=np.array([(q[3],q[5]) for q in X['I'] if 'shrub' in NM[q[2]] or 'hedge' in NM[q[2]] or 'car' in NM[q[2]]],float);TT,TS=cKDTree(tree),cKDTree(shr)
ob=[(q[2],q[3]) for q in X['C']];O2=json.load(open('/home/claude/rd/objects2.json'))
def xy(o):
    v=[t for t in o if isinstance(t,(int,float)) and not isinstance(t,bool)];return (v[0],v[1]) if len(v)>1 else None
ob+=[p for l in O2.values() for o in l for p in [xy(o)] if p];OT=cKDTree(np.array(ob,float))
geoms=list(PV.values()) if isinstance(PV,dict) else [PV];from shapely.ops import unary_union
pv=unary_union([g for g in geoms if hasattr(g,'geom_type')]);prepare(pv)
TOWN=Town();WALL=lambda x,z,y:TOWN.ray(np.tile([x,y,z],(64,1)),np.array([[math.cos((b+.5)/10.185916),0,math.sin((b+.5)/10.185916)] for b in range(64)]),24.)[0]
RC=np.load('/home/claude/rl/roadcell.npy')
def ok(x,z,why):
    i,j=int(math.floor(x+700)),int(math.floor(z+700))
    if RC[i-1:i+2,j-1:j+2].mean()>.5:why['paved entrance']+=1;return 0
    if net.sd(x,z)>-.38:why['road']+=1;return 0
    if contains_xy(pv,x,z):why['plot']+=1;return 0
    d,j=GT.query((x,z),3)
    if any(a<gates[k,2]/2+1.15 for a,k in zip(d,j)):why['gate']+=1;return 0
    p=Point(x,z);k=FS.nearest(p)
    if FL[k].distance(p)<.34:why['fence']+=1;return 0
    if TT.query((x,z))[0]<1.35:why['tree']+=1;return 0
    if TS.query((x,z))[0]<.85:why['shrub']+=1;return 0
    if OT.query((x,z))[0]<1.5:why['object']+=1;return 0
    if np.nanmin(WALL(x,z,float(ground(x,z))+1.6))<.9:why['house']+=1;return 0
    return 1
SKIP={'Triftaue','Lange Enden','Stiegenweg','Margareteweg','An der Wildbahn'};out=[];why=collections.Counter();per=collections.Counter()
for w in sorted(net.ways(),key=lambda w:-w.s[-1]):
    if not w.name or w.name in SKIP or w.h not in('residential','living_street','secondary','tertiary') or w.t.get('surface') in('unpaved','ground','dirt'):continue
    side=0;s=13.
    while s<w.s[-1]-6:
        i=int(np.argmin(abs(w.s-s)));p=w.P[i];hit=None
        if not(-505<p[0]<1505 and -505<p[1]<1505):s+=6;continue
        T=cKDTree(np.array(E))
        if T.query(p)[0]<29:s+=4;continue
        t=w.T[i];L=min(6.,float(w.L[i]));R=min(6.,float(w.R[i]));L=L if L>1.2 else 2.6;R=R if R>1.2 else 2.6
        for sd in([side,-side] if side else [1,-1]):
            e=L if sd>0 else R
            for d in(.62,.85,1.15,1.5,2.0,2.6):
                for a in(0,1.5,-1.5,3,-3,4.5,-4.5):
                    n=np.array([-t[1],t[0]])*sd;q=p+n*(e+d)+t*a
                    if ok(q[0],q[1],why):hit=(q,n,sd);break
                if hit:break
            if hit:break
        if hit:
            q,n,side=hit;arm=w.name=='Blumenstraße';y=float(ground(q[0],q[1]));yaw=math.atan2(-n[0],-n[1]);mi=28 if arm else 25 if w.name=='Prenzlauer Straße' else 26
            lp=(q[0]-n[0]*.98,y+6.91,q[1]-n[1]*.98) if arm else (q[0],y+4.11,q[1]);out.append(dict(m=mi,x=float(q[0]),y=y,z=float(q[1]),yaw=yaw if arm else 0.,l=[float(v) for v in lp],k=5 if arm else 2 if mi==25 else 3,w=WALL(lp[0],lp[2],y+1.6)));E.append((float(q[0]),float(q[1])));per[w.name]+=1;s+=30
        else:s+=4
pickle.dump(out,open('/home/claude/lt/poles.pkl','wb'));print(n0,'lamps before, new',len(out),dict(per));print(why)
