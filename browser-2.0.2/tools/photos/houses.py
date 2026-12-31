# what every private house looks like in the game now: walls, roof, windows of the street side -> houses.pkl
import sys,pickle,math,collections,numpy as np
sys.path.insert(0,'/home/claude/au');from lib import *
from shapely.geometry import Polygon,Point
from shapely import contains_xy,prepare
from shapely.strtree import STRtree
from shapely.ops import unary_union
Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'));L2=pickle.load(open('/home/claude/au/lod2.pkl','rb'));P=[];ID=[];FP=[]
for i,b in enumerate(L2):
    g=[Polygon(r[0][:,[0,2]]).buffer(0) for k,r in b['S'] if k=='G'];q=unary_union(g) if g else Polygon();FP.append(q)
    if q.area>6:P.append(q.buffer(.5));ID.append(i)
T=STRtree(P);W=collections.defaultdict(collections.Counter);R=collections.defaultdict(collections.Counter);H=collections.defaultdict(list)
from shapely import points
for k in parts('n'):
    d=load(k,'n');m=d['P']==0;I=d['I'][m];Q=d['V'][I];g=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);a=np.linalg.norm(g,axis=1)/2;n=g/np.maximum(a[:,None]*2,1e-9);c=Q.mean(1);M=d['M'][I[:,0]];C=d['C'][I[:,0]];ok=a>.02;i,j=T.query(points(c[ok][:,0],c[ok][:,2]),predicate='within');q=np.flatnonzero(ok)[i]
    for t,b in zip(q,j):
        key=ID[b];y=abs(n[t,1])
        if M[t]==32:continue
        (W if y<.25 else R if y>.30 else W)[key][int(M[t]),*C[t,:3].tolist()]+=float(a[t])
        if y<.25:H[key].append(float(c[t,1]))
F2=STRtree(FP);HP={}
for z in Z:
    if z.get('la') is not None and len(z['la'])>3:
        p=Point(z['la'][0],z['la'][1]);j=int(F2.nearest(p))
        if FP[j].distance(p)<2.2:HP[z['n']]=j
pickle.dump((dict(W),dict(R),{k:(min(v),max(v)) for k,v in H.items()},FP,HP),open('houses.pkl','wb'));print('plots with house',len(HP));print(len(W),len(R))
c=collections.Counter()
for v in W.values():c[v.most_common(1)[0][0][0]]+=1
print('wall materials',c.most_common(12));c=collections.Counter()
for v in R.values():c[v.most_common(1)[0][0][0]]+=1
print('roof materials',c.most_common(12))
