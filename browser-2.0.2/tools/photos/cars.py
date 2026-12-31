# parked cars of the first map that stand inside a hedge, a trunk or a wall: move them along the bay, or leave them out -> cars.pkl
import sys,json,math,pickle,collections,numpy as np
sys.path.insert(0,'/home/claude/rl')
from free import *
from shapely.geometry import Polygon,MultiPoint
from shapely import affinity
def car(x,z,a,l=2.25,w=.95):return Polygon([(x+math.cos(a)*u*w+math.sin(a)*v*l,z-math.sin(a)*u*w+math.cos(a)*v*l) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
MD=json.load(open('/home/claude/vg/models.json'));C=[q for q in X['I'] if 30<=q[2]<=35];Y=json.loads(__import__('gzip').decompress(open('/home/claude/yd/yards.bin','rb').read()))['cars']
G=[car(q[3],q[5],q[6]) for q in C];T=STRtree(G);H=[]
for q in X['I']:
    n=NM[q[2]]
    if 'hedge' in n:H.append((Point(q[3],q[5]).buffer(.45*float(q[7])+.12),n))
    elif any(t in n for t in('linden','maple','oak','horn','fruit','birch','pine','spruce')):H.append((Point(q[3],q[5]).buffer(.22),n))
for p in pickle.load(open('/home/claude/sv/houses.pkl','rb'))[3]:
    if p.area>6:H.append((p,'house'))
S=STRtree([h[0] for h in H]);R=[];cnt=collections.Counter()
for i,q in enumerate(C):
    if any(abs(a/100-q[3])<.35 and abs(b/100-q[5])<.35 for a,b in Y.get(q[0],[])):cnt['already out']+=1;continue
    g=G[i].buffer(-.05);hit=[H[int(k)] for k in S.query(g) if H[int(k)][0].intersects(g)]
    if hit:R.append((q[0],q[1],q[2],round(float(q[3]),2),round(float(q[4]),2),round(float(q[5]),2),round(float(q[6]),3),collections.Counter(h[1] for h in hit)))
    if hit:cnt[hit[0][1]]+=1
MV=collections.defaultdict(list);NG=list(G)
def bad(g,i):
    if any(H[int(k)][0].intersects(g) for k in S.query(g)):return True
    if any(j!=i and NG[int(j)].intersects(g.buffer(.25)) for j in T.query(g.buffer(1.5))):return True
    return any(net.sd(x,z)>-.1 for x,z in g.exterior.coords[:4]) and not any(net.sd(x,z)>-.1 for x,z in G[i].exterior.coords[:4])
for r in R:
    i=next(j for j,q in enumerate(C) if q[0]==r[0] and q[1]==r[1]);a=r[6];done=None
    for d in np.arange(.1,2.6,.1):
        for s in(1,-1):
            for w in(0,.3,-.3):
                dx,dz=math.sin(a)*d*s+math.cos(a)*w,math.cos(a)*d*s-math.sin(a)*w;g=affinity.translate(G[i],dx,dz)
                if not bad(g.buffer(-.02),i):done=(dx,dz,g);break
            if done:break
        if done:break
    print(r[0],r[2],r[3],r[5],dict(r[7]),'->',None if not done else (round(done[0],2),round(done[1],2)))
    if not done:MV[r[0]].append([round(r[3]*100),round(r[5]*100),99999,0])
    if done:NG[i]=done[2];MV[r[0]].append([round(r[3]*100),round(r[5]*100),round(done[0]*100),round(done[1]*100)])
print(len(C),dict(cnt),'moved',sum(map(len,MV.values())));pickle.dump(dict(MV),open('/home/claude/rl/cars.pkl','wb'))
