# paint.pkl, kit.pkl, objs.pkl -> real.bin
import pickle,json,struct,gzip,math,collections,numpy as np
PS=153.6;P,_=pickle.load(open('/home/claude/rl/paint.pkl','rb'));K,PAL=pickle.load(open('/home/claude/rl/kit.pkl','rb'));O=pickle.load(open('/home/claude/rl/objs.pkl','rb'));b=bytearray();H=dict(v=205,p=[list(c) for c in PAL],c={'n':{},'f':{}},t={},k={},s={},g={})
def var(v):
    o=bytearray()
    while v>127:o.append(v&127|128);v>>=7
    o.append(v);return o
for (k,kind),(cnt,L) in sorted(P.items()):
    q=[]
    for m,r,g,c,w in L:
        at=len(b);a=0
        for v in w:b+=var(v-a);a=v
        q.append([m,r,g,c,at,len(w)])
    H['c'][kind][k]=[cnt,q]
for k,l in sorted(K.items()):
    if any(f[0] for f in l):H['k'][k]=[len(b),len(l)];b+=bytes(v for f in l for v in f)
b+=b'\0'*(-len(b)%4);part=collections.defaultdict(list)
lo,hi=O.get('new',(0,0));AR=lambda t:.5*float(np.linalg.norm(np.cross(np.subtract(t[10:13],t[7:10]),np.subtract(t[13:16],t[7:10]))))
for n,t in enumerate(O['tri']):part[math.floor(np.mean(t[7::3])/PS),math.floor(np.mean(t[9::3])/PS)].append((0 if lo<=n<hi and AR(t)>1.1 else 1,t))
for (i,j),l in sorted(part.items()):
    l.sort(key=lambda q:q[0]);H['t'][f'{i},{j}']=[len(b),len(l),sum(q[0]==0 for q in l)];cx,cz=(i+.5)*PS,(j+.5)*PS
    for _,t in l:
        b+=struct.pack('<BBBBbbbx',*t[:4],*[int(round(v*120)) for v in t[4:7]])
        for n in range(3):x,y,z=t[7+n*3:10+n*3];b+=struct.pack('<hih',int(round((x-cx)*200)),int(round(y*1000)),int(round((z-cz)*200)))
pk=lambda x,z:f'{math.floor(x/PS)},{math.floor(z/PS)}'
for x,z,r,a,c in O['solid']:H['s'].setdefault(pk(x,z),[]).append([round(float(v),2) for v in(x,z,r,a,c)])
for q in O['seg']:H['g'].setdefault(pk((q[0]+q[2])/2,(q[1]+q[3])/2),[]).append(q)
W=pickle.load(open('/home/claude/rl/trees.pkl','rb'));H['i']={}
GN,NW=pickle.load(open('/home/claude/rl/swap.pkl','rb'))
from shapely.geometry import Polygon,Point
NB=[Polygon(p) for p,_ in pickle.load(open('/home/claude/rl/newbox.pkl','rb'))];n=len(W['inst']);W['inst']=[t for t in W['inst'] if not any(abs(t[1]-q.centroid.x)<20 and q.distance(Point(t[1],t[3]))<.4 for q in NB)];W['solid']=[t for t in W['solid'] if not any(abs(t[0]-q.centroid.x)<20 and q.distance(Point(t[0],t[1]))<.4 for q in NB)];print('plants inside new buildings',n-len(W['inst']))
for t in W['inst']+NW+pickle.load(open('/home/claude/rl/bush.pkl','rb')):H['i'].setdefault(pk(t[1],t[3]),[]).append(t)
H['z']={}
for k,q in pickle.load(open('/home/claude/rl/hide.pkl','rb'))['hide'].items():
    H['z'][k]=[]
    for kind in 'nf':
        l=[]
        for t in q[kind]:
            if l and l[-2]+l[-1]==t:l[-1]+=1
            else:l+=[t,1]
        H['z'][k].append(l)
H['q']={};H['m']=pickle.load(open('/home/claude/rl/cars.pkl','rb'))
for k,m,x,z in GN:H['q'].setdefault(k,[]).append(f'{m},{x},{z}')
for x,z,r,a,c in W['solid']:H['s'].setdefault(pk(x,z),[]).append([round(float(v),2) for v in(x,z,r,a,c)])
h=json.dumps(H,separators=(',',':')).encode();h+=b' '*(-(len(h)+4)%4);raw=struct.pack('<I',len(h))+h+bytes(b);z=gzip.compress(raw,9,mtime=0);open('/home/claude/rl/real.bin','wb').write(z);print('real.bin raw',len(raw),'packed',len(z),'objects',len(O['tri']),'painted parts',len(P),'dressed parts',len(H['k']))
