# things that do not belong: a plate of old asphalt, three old pools under the new ones; and edging stones round the hand laid paving
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import pickle,collections,math
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union,linemerge
HIDE=collections.defaultdict(set);TRI=[]
F=pickle.load(open('flat.pkl','rb'))
for r in F:
    if r[2]==117 and abs(r[5][0]+137.3)<3 and abs(r[5][2]-663.1)<3:HIDE[r[1]]|=set(r[7]);print('plate',r[0],r[5])
# the kerb of the car park runs out into the driveway
d=load('-1,4');T=d['V'][d['I']];s=np.flatnonzero((T[:,:,0].min(1)>-142.95)&(T[:,:,0].max(1)<-138.9)&(T[:,:,2].min(1)>661.2)&(T[:,:,2].max(1)<663.1)&(T[:,:,1].max(1)-ground(T[:,0,0],T[:,0,2])<.3)&(d['M'][d['I'][:,0]]==64)&(d['P']<3));HIDE['-1,4']|=set(int(i) for i in s);print('kerb end',len(s))
Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'));PL=[z['pl'] for z in Z if 'pl' in z]
sys.path.insert(0,'/home/claude/yd');import os
rect=lambda x,z,w,h,a:Polygon([(x+u*w/2*math.cos(math.radians(a))-v*h/2*math.sin(math.radians(a)),z+u*w/2*math.sin(math.radians(a))+v*h/2*math.cos(math.radians(a))) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
for r in F:                                              # water of the first version: (92,184,204)
    if r[3]!=(92,184,204):continue
    c=r[5];d=load(r[1]);Q=d['V'][d['I'][r[7]]];TT_=d['V'][d['I']];mm=TT_.mean(1);w_=np.flatnonzero((d['M'][d['I'][:,0]]==65)&((d['C'][d['I'][:,0]][:,:3]==[92,184,204]).all(1)|(d['C'][d['I'][:,0]][:,:3]==[78,156,173]).all(1))&(np.hypot(mm[:,0]-c[0],mm[:,2]-c[2])<9));q=unary_union([Polygon(t[:,[0,2]]).buffer(.01) for t in TT_[w_]]).convex_hull;near=[p for p in PL if rect(p['x'],p['z'],p['w'],p['d'],p['a']).intersection(q.buffer(1)).area>1];g=q.buffer(.75)
    if not near:print('old pool stays',c,round(q.area,1));continue
    T=d['V'][d['I']];m=T.mean(1);b=g.bounds;s=np.flatnonzero((m[:,0]>b[0])&(m[:,0]<b[2])&(m[:,2]>b[1])&(m[:,2]<b[3])&(m[:,1]-ground(m[:,0],m[:,2])<.6)&(m[:,1]-ground(m[:,0],m[:,2])>-2.)&(d['P']<3));s=[i for i in s if g.contains(Point(m[i,0],m[i,2]))];HIDE[r[1]]|=set(int(i) for i in s);print('old pool out',c,round(q.area,1),len(s),collections.Counter(int(v) for v in d['M'][d['I'][s,0]]))
# edging: outline of the plates of materials 149 and 150, away from walls and other paving
by=collections.defaultdict(list)
for r in F:
    if r[2] in(149,150):
        d=load(r[1]);Q=d['V'][d['I'][r[7]]]
        for t in Q:by[r[1]].append((Polygon(t[:,[0,2]]),t))
al=unary_union([p.buffer(.012) for l in by.values() for p,_ in l]).buffer(-.012).simplify(.03);PT=[(p,t) for l in by.values() for p,t in l];from shapely.strtree import STRtree;TT=STRtree([p for p,_ in PT])
def top(x,z):
    q=Point(x,z);k=TT.nearest(q);p,t=PT[int(k)];a,b,c=t.astype(float);n=np.cross(b-a,c-a);y=a[1]-((x-a[0])*n[0]+(z-a[2])*n[2])/n[1];return max(y,float(ground(x,z)))
B=pickle.load(open('lod2.pkl','rb'));HP=[unary_union([Polygon(r[0][:,[0,2]]).buffer(0) for k,r in b['S'] if k=='G']) for b in B if any(k=='G' for k,_ in b['S'])];HT=STRtree(HP)
W=.11;L=0
def quad(p,m,c):
    TRI.append((np.array([p[0],p[1],p[2]]),m,c));TRI.append((np.array([p[0],p[2],p[3]]),m,c))
for g in (al.geoms if hasattr(al,'geoms') else [al]):
    for R in [g.exterior,*g.interiors]:
        l=LineString(R.coords);n=max(3,int(l.length/.9));c=np.array([l.interpolate(i/n,normalized=True).coords[0] for i in range(n)]);cc=np.array(R.coords)[:-1];ccw=R.is_ccw
        for a,b in zip(cc,np.roll(cc,-1,0)):
            LL=float(np.hypot(*(b-a)))
            if LL<.12:continue
            t=(b-a)/LL;o=np.array((t[1],-t[0]))*(1 if ccw else -1)
            if g.interiors and R is not g.exterior:pass
            k=max(1,round(LL/.98))
            for i in range(k):
                p,q=a+(b-a)*(i/k+.004),a+(b-a)*((i+1)/k-.004);m=(p+q)/2+o*.2
                if any(HP[int(j)].distance(Point(*m))<.12 for j in HT.query(Point(*m).buffer(.3))):continue
                if al.contains(Point(*m)):o2=-o
                else:o2=o
                y0,y1=top(*p)+.022,top(*q)+.022;P=lambda s,e,y:np.array([s[0]+o2[0]*e,y,s[1]+o2[1]*e]);col=(int(172+6*((i*7)%4)),)*3;col=(col[0],col[0]-5,col[0]-14);A_,B_,C_,D_=P(p,0,y0),P(q,0,y1),P(q,W,y1),P(p,W,y0)
                quad([A_,B_,C_,D_],6,col);dn=lambda v:v-np.array([0,.16,0]);quad([D_,C_,dn(C_),dn(D_)],6,col);quad([B_,A_,dn(A_),dn(B_)],6,col);L+=float(np.hypot(*(q-p)))
print('edging',round(L),'m triangles',len(TRI))
# right side out
out=[]
for i,(T,m,c) in enumerate(TRI):
    n=np.cross(T[1]-T[0],T[2]-T[0])
    k=i//2%3
    if k==0 and n[1]<0:T=T[::-1]
    out.append([T,m,c])
for i in range(0,len(out),6):
    mid=np.mean([t[0].mean(0) for t in out[i:i+2]],0)
    for j in(2,3,4,5):
        T=out[i+j][0];n=np.cross(T[1]-T[0],T[2]-T[0])
        if (n*(T.mean(0)-mid)).sum()<0:out[i+j][0]=T[::-1]
# grey plates over one half of a printed fence screen at Prenzlauer Strasse (see halves.py)
for i in __import__('pickle').load(open('halves.pkl','rb')).get('1,-3',[]):
    q=load('1,-3');c=q['V'][q['I'][i]].mean(0)
    if c[0]<165:HIDE['1,-3'].add(int(i))
pickle.dump(dict(hide={k:sorted(v) for k,v in HIDE.items()},tri=out),open('extra_fix.pkl','wb'))
