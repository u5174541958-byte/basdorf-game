# plan -> yards.bin (gzip json, centimetres)
import json,gzip,math,collections,pickle,numpy as np,sys
from shapely.geometry import Point,Polygon,LineString,MultiPolygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import prepare,contains_xy
import game
from game import M,Part,parts,PS
import plan2 as B
from catalog import F as CAT
Z=pickle.load(open('plan2b.pkl','rb'));R=B.R;C=lambda v:int(round(v*100));T4=lambda v:int(round(v*1e4))
# buildings of the survey that rl/newb.py adds: fences and hedges end at their walls, nothing of the yard stands inside
import os
NB=[Polygon(p) for p,y in pickle.load(open('/home/claude/rl/newbox.pkl','rb'))] if os.path.exists('/home/claude/rl/newbox.pkl') else [];NT=STRtree(NB) if NB else None;ZN=[Polygon(p) for p in pickle.load(open('/home/claude/rl/newzone.pkl','rb'))] if NB else [];cb=collections.Counter()
def clip(P,hh):
    "polyline (x,z[,h]) without the parts inside a new building"
    l=LineString([(p[0],p[1]) for p in P]);w=[NB[int(k)].buffer(.03) for k in NT.query(l)]+[q for q in ZN if q.intersects(l)] if NB else [];w=[q for q in w if q.intersection(l).length>.12]
    if not w:return [P]
    g=l.difference(unary_union(w));o=[];cb['runs cut']+=1;s=[0.]
    for a,b in zip(P,P[1:]):s.append(s[-1]+math.dist(a[:2],b[:2]))
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        if q.length<.45:continue
        c=[]
        for x,y in q.coords:
            d=l.project(Point(x,y));i=min(len(s)-2,max(0,int(np.searchsorted(s,d))-1));t=(d-s[i])/max(1e-6,s[i+1]-s[i]);c.append((x,y,*([P[i][2]+(P[i+1][2]-P[i][2])*t] if hh else [])))
        o.append(c)
    return o
if NB:
    inside=lambda x,z,d:any(NB[int(k)].distance(Point(x,z))<d for k in NT.query(Point(x,z).buffer(d)))
    for z in Z:
        z['f']=[(s,fl,q) for s,fl,P in z['f'] for q in clip(P,True)];z['h']=[(sp,h,d,q,rl) for sp,h,d,P,rl in z['h'] for q in clip(P,False)]
        n=len(z['o']);z['o']=[o for o in z['o'] if not inside(o[1],o[2],.3)];cb['things']+=n-len(z['o']);n=len(z['g']);z['g']=[g for g in z['g'] if not inside(g[1],g[2],.35)];cb['gates']+=n-len(z['g'])
        k_=[i for i,p in enumerate(z['shp']) if any(NB[int(k)].intersection(Polygon(p)).area>.45*Polygon(p).area for k in NT.query(Polygon(p)))]
        if k_:cb['sheds']+=len(k_);z['s']=[v for i,v in enumerate(z['s']) if i not in k_];z['shp']=[v for i,v in enumerate(z['shp']) if i not in k_]
    print('new buildings',len(NB),dict(cb))
def dl(P):
    o=[*P[0]]
    for a,b in zip(P,P[1:]):o+=[b[i]-a[i] for i in range(len(a))]
    return o
def plot(z):
    ox,oz=int(round(z['c'][0])),int(round(z['c'][1]));X=lambda v:C(v-ox);Zc=lambda v:C(v-oz);q=dict(k=f"{math.floor(z['c'][0]/PS)},{math.floor(z['c'][1]/PS)}",o=[ox,oz],S=z['fs'],nr=z['nr'])
    q['f']=[[s,fl]+dl([(X(x),Zc(y),C(h)) for x,y,h in P]) for s,fl,P in z['f']]
    q['g']=[[t,X(x),Zc(y),C(h),T4(a),T4(b),C(w),sd,a1,a2] for t,x,y,h,a,b,w,sd,a1,a2 in z['g']]
    q['h']=[[sp,C(h),C(d),rl]+dl([(X(x),Zc(y),C(B.gy(x,y))) for x,y in P]) for sp,h,d,P,rl in z['h']]
    q['p']=[[k,*c,C(w)]+dl([tuple((X(v),Zc(v),C(v))[i%3] for i,v in enumerate(s)) for s in S]) for k,c,w,S in z['p'] if len(S)>1]
    q['s']=[[t,X(x),Zc(y),C(w),C(d),int(round(a*10)),C(l),C(h),C(h0),C(h1),sd,*c,sl,se] for t,x,y,w,d,a,l,h,h0,h1,sd,c,sl,se in z['s']]
    q['t']=[[i,X(x),Zc(y),C(h),a,s] for i,x,y,h,a,s in z['o']]
    if z['b']:b=z['b'];q['b']=[b[0],X(b[1]),Zc(b[2]),C(B.gy(b[1],b[2])),*map(T4,b[3:7]),b[7],b[8]]
    if 'm' in z:m=z['m'];q['m']=[m[0],X(m[1]),Zc(m[2]),C(m[3]),T4(m[4]),T4(m[5]),m[6],m[7]]
    if z.get('v'):v=z['v'];q['v']=[v['k'],X(v['x']),Zc(v['z']),C(v['y']),T4(v['nx']),T4(v['nz']),C(v['hw']),C(v['d']),C(v['H']),C(v['sl']),C(v['dw']),C(v['dh']),v['t'],v['s']]
    if 'ba' in z:v=z['ba'];q['ba']=[X(v[0]),Zc(v[1]),T4(v[2]),T4(v[3]),*[C(t) for t in v[4:11]],v[11],v[12]]
    for k in('hn','la'):
        if z.get(k):v=z[k];q[k]=[X(v[0]),Zc(v[1]),T4(v[2]),T4(v[3]),C(v[4]),C(v[5]),v[6]]
    if 'st' in z:v=z['st'];q['st']=[X(v[0]),Zc(v[1]),C(v[2]),T4(v[3]),T4(v[4]),C(v[5]),v[6],v[7]]
    if 'nd' in z:v=z['nd'];q['nd']=[X(v[0]),Zc(v[1]),T4(v[2]),T4(v[3]),C(v[4]),v[5]]
    if 'pl' in z:v=z['pl'];q['pl']=[v['k'],X(v['x']),Zc(v['z']),C(v['y']),C(v['w']),C(v['d']),int(round(v['a']*10)),int(v['ab']),*v['c'],v['s'],C(B.A.POOL[z['n']]['h'] if v['ab'] else 0),C(v.get('dr',.1))]
    return q
P=[plot(z) for z in Z]
# ---- what goes
pr=[r for r in R if r['old']<=.2];zn={z['n'] for z in Z};prn=[i for i,r in enumerate(R) if i in zn];GT=STRtree([R[i]['g'] for i in prn]);near=lambda x,z,d:any(R[prn[int(k)]]['g'].distance(Point(x,z))<d for k in GT.query(Point(x,z).buffer(d)));edge=lambda x,z,d:any(R[prn[int(k)]]['g'].exterior.distance(Point(x,z))<d for k in GT.query(Point(x,z).buffer(d)))
OLD=json.load(open('oldf.json'));hide=collections.defaultdict(list);ends=collections.defaultdict(list);nh=0
for s in OLD:
    m=((s['e'][0][0]+s['e'][1][0])/2,(s['e'][0][1]+s['e'][1][1])/2)
    if s['ass'] and edge(*m,1.8):hide[s['k']]+=s['t'];ends[s['k']]+=[tuple(e) for e in s['e']];nh+=1
OPEN={i for z in Z for i in z.get('open',[])}|B.FDROP;SP=[s for s in OLD if not s['ass']];OL=[]
for i in OPEN:s=SP[i];hide[s['k']]+=s['t'];ends[s['k']]+=[];OL.append(LineString(s['e']))
from scipy.spatial import cKDTree
np_=0
for k,l in ends.items():
    p=Part(k);V,N,mt,uv,col,ix=p.mesh();r=np.full(len(ix),-1)
    for _,rr,_g in p.J['cells']:
        for q,(a,n) in enumerate(rr):r[a//3:(a+n)//3]=q
    K=cKDTree(np.array(sorted(set(l))));t=np.flatnonzero((r==1)&np.isin(mt[ix[:,0]],[64,65,66]));Q=V[ix[t]];d,i=K.query(Q[:,:,[0,2]].reshape(-1,2));d=d.reshape(-1,3);i=i.reshape(-1,3);g=game.ground(Q[:,0,0],Q[:,0,2]);ok=(d.max(1)<.052)&(i[:,0]==i[:,1])&(i[:,1]==i[:,2])&(Q[:,:,1].max(1)-g<1.55)&(Q[:,:,1].min(1)-g>-.5);hide[k]+=t[ok].tolist();np_+=int(ok.sum())
# low old walls and board fences that a way crosses: the panel goes with its triangles
OW=collections.defaultdict(list)
for z in Z:
    for k,i,e,h in z.get('openw',[]):OW[k].append((i,e,h))
for k,l in OW.items():
    p=Part(k);V,N,mt,uv,col,ix=p.mesh();Q=V[ix]
    for i,(a,b),h in l:
        L=math.dist(a,b);t=np.array([(b[0]-a[0])/L,(b[1]-a[1])/L]);d=Q[:,:,[0,2]]-np.array(a);u=d@t;v=abs(d@np.array([-t[1],t[0]]));g=game.ground([(a[0]+b[0])/2],[(a[1]+b[1])/2])[0];ok=(u.min(1)>-.02)&(u.max(1)<L+.02)&(v.max(1)<.16)&(Q[:,:,1].max(1)-g<h+.4)&(Q[:,:,1].min(1)-g>-.6);hide[k]+=np.flatnonzero(ok).tolist();print('old panel opened',k,i,'triangles',int(ok.sum()))
def ranges(l):
    l=sorted(set(l));o=[];s=p=l[0]
    for v in l[1:]+[None]:
        if v is not None and v==p+1:p=v;continue
        o.append((s,p-s+1));s=p=v
    f=[];a=0
    for x,n in o:f+=[x-a,n];a=x
    return f
hide={k:ranges(v) for k,v in hide.items() if v}
# vegetation that stands in the new ways, sheds, terraces
def poly(z):
    a=[Polygon(w) for w in z['ways']];w=unary_union(a) if a else Polygon();s=[Polygon(p) for p in z['shp']];f=[Polygon(z['ter'])] if z['ter'] else []
    if z.get('v') and z['v']['k']=='v':v=z['v'];g=lambda u,e:(v['x']+v['nx']*e-v['nz']*u,v['z']+v['nz']*e+v['nx']*u);f.append(Polygon([g(-v['hw'],0),g(v['hw'],0),g(v['hw'],v['d']+.6),g(-v['hw'],v['d']+.6)]))
    if z.get('pgv'):f.append(Polygon(z['pgv']))
    ob=[B.rect(o[1],o[2],B.OBJ[list(B.OBJ)[o[0]]][1],B.OBJ[list(B.OBJ)[o[0]]][0],o[4]) for o in z['o'] if list(B.OBJ)[o[0]] not in('lamp','dish','pots')]
    if z['b']:b=z['b'];ob.append(B.rect(b[1],b[2],len(b[7])*.66,.75,math.degrees(math.atan2(b[6],b[5]))))
    hd=[LineString(h[3]).buffer(h[2]*.4) for h in z['h']]
    return unary_union([w.buffer(.3)]+[q.buffer(.1) for q in s+f]),unary_union([w.buffer(.55)]+[q.buffer(.4) for q in s+f]+[q.buffer(.15) for q in ob]+hd),unary_union([w.buffer(.75)]+[q.buffer(.3) for q in s+f])
SHP=[poly(z) for z in Z]+[(q.buffer(.15),q.buffer(.45),q.buffer(.3)) for q in NB];T1,T2,T3=[STRtree([s[i] for s in SHP]) for i in range(3)];hit=lambda T,i,x,z:any(SHP[int(k)][i].contains(Point(x,z)) for k in T.query(Point(x,z)))
CL=json.load(open(game.D+'clearance-1928.json'));rm=collections.defaultdict(lambda:dict(v=[],c=[]));jr=lambda v:math.floor(v+.5);cn=collections.Counter();drops=collections.defaultdict(set);gone=[]
for k in parts:
    p=Part(k);fx={(i,x,z):d for i,x,z,*d in CL.get(k,{}).get('v',[])};fc={(x,z):d for x,z,*d in CL.get(k,{}).get('c',[])};d=p.get('id');dead=[]
    if d is not None and len(d):
        d=d.reshape(-1,11)
        for mi,s,n in p.J['inst']:
            if mi>22:continue
            for i in range(s,s+n):
                x=float(np.float32(float(d[i,0])+p.x));z=float(np.float32(float(d[i,2])+p.z));ky=(mi,jr(x*100),jr(z*100));m=fx.get(ky)
                if m is not None and not m:continue
                X,Zz=x+(m[0] if m else 0),z+(m[2] if m else 0);w=hit(T1,0,X,Zz) if mi<14 else hit(T2,1,X,Zz) if mi<18 else hit(T3,2,X,Zz) if mi<20 else False
                if w:rm[k]['v'].append(list(ky));cn['tree' if mi<14 else 'shrub' if mi<18 else 'hedge']+=1;dead.append((x,z,mi));gone.append((X,Zz,mi))
    c=p.get('cc')
    if c is not None and len(c) and dead:
        K=cKDTree(np.array([q[:2] for q in dead]));c=c.reshape(-1,5)
        for a in c:
            x,z=float(a[0])+p.x,float(a[1])+p.z
            if K.query((x,z))[0]<.12:rm[k]['c'].append([jr(x*100),jr(z*100)]);cn['trunk']+=1
WA=json.load(open('walls.json'));HIDDEN=[Polygon(p).buffer(.4) for p in pickle.load(open('/home/claude/rl/hide.pkl','rb'))['poly']]
GH=[q for q in gone if q[2] in(18,19)];KH=cKDTree(np.array([q[:2] for q in GH])) if GH else None
OT=STRtree(OL)
for w in WA:
    m=((w[2]+w[4])/2,(w[3]+w[5])/2)
    if w[-2]=='wall' and any(q.contains(Point(m)) for q in HIDDEN):drops[w[0]].add(w[1]);cn['wall of a house with a wrong height']+=1
    elif w[-2]=='ass' and edge(*m,1.8):drops[w[0]].add(w[1]);cn['old fence collider']+=1
    elif w[-2]=='seen' and any(OL[int(k)].hausdorff_distance(LineString([(w[2],w[3]),(w[4],w[5]+1e-5)]))<.2 for k in OT.query(LineString([(w[2],w[3]),(w[4],w[5]+1e-5)]))):drops[w[0]].add(w[1]);cn['seen fence opened']+=1
    elif w[-2]=='hedge' and (KH is not None and KH.query(m)[0]<.98 or any(SHP[int(k)][0].buffer(.12).intersects(LineString([(w[2],w[3]),(w[4],w[5]+1e-5)])) for k in T1.query(LineString([(w[2],w[3]),(w[4],w[5]+1e-5)]).buffer(.3)))):drops[w[0]].add(w[1]);cn['hedge collider']+=1
for k,l in OW.items():
    for i,_,_ in l:drops[k].add(i);cn['old wall opened']+=1
walls={}
for k,s in drops.items():
    l=sorted(s);walls[k]=[l[0]]+[b-a for a,b in zip(l,l[1:])]
env={};envc={};er=[]
for k,l in M['environment'].items():
    o=[i for i,q in enumerate(l) if (q[0] in(46,47,48,49,50) and near(q[1],q[3],1.6)) or (q[0] in(54,55,56,57) and hit(T2,1,q[1],q[3]))]
    if o:env[k]=o;er+=[(l[i][1],l[i][3],l[i][0]) for i in o]
KE=cKDTree(np.array([q[:2] for q in er]));cn['props of 1.5']=len(er)
for k,l in M['environmentCollision'].items():
    o=[i for i,q in enumerate(l) if KE.query((q[0],q[1]))[0]<.75]
    if o:envc[k]=o;cn['their colliders']+=len(o)
S=json.load(open(game.D+'streets.json'))['yards'];Dt=json.load(open(game.D+'districts.json'));ys={};ds={}
for k,l in S.items():
    o=[i for i,y in enumerate(l) if any(edge(r[len(r)//2][0],r[len(r)//2][2],2.6) or near(r[len(r)//2][0],r[len(r)//2][2],.1) for r in y['rows'])]
    if o:ys[k]=o;cn['yards 1.9']+=len(o)
for k,l in Dt.items():
    o=[i for i,r in enumerate(l) if r[0]=='fence' and (edge((r[1]+r[4])/2,(r[3]+r[6])/2,2.6) or near((r[1]+r[4])/2,(r[3]+r[6])/2,.1))]
    if o:ds[k]=o;cn['district fences']+=len(o)
FL=[LineString([(x,y) for x,y,h in P]) for z in Z for s,f,P in z['f']]+[LineString(h[3]) for z in Z for h in z['h']]+[Polygon(z['pgv']) for z in Z if z.get('pgv')]+[Polygon(p) for z in Z for p,sh in zip(z['shp'],z['s']) if sh[0] not in(2,8)]+NB;FT=STRtree(FL);cars=collections.defaultdict(list)
for i,q in zip([i for i in B.A.EX['I'] if 30<=i[2]<=35],B.CARS):
    if any(FL[int(k)].intersects(q.buffer(-.12)) for k in FT.query(q)):cars[i[0]].append([C(i[3]),C(i[5])]);cn['cars in the way']+=1
J=dict(cars=cars,v=203,src='GeoBasis-DE/LGB, dl-de/by-2-0 (Daten geaendert)',styles=[{k:v for k,v in d.items() if k not in('u','w','h')} for d in CAT],names=list(B.OBJ),plots=P,hide=hide,walls=walls,env=env,envc=envc,yards=ys,districts=ds,rm={k:{a:b for a,b in v.items() if b} for k,v in rm.items()})
raw=json.dumps(J,separators=(',',':'),ensure_ascii=False).encode();gz=gzip.compress(raw,9,mtime=0);out=sys.argv[1] if len(sys.argv)>1 else 'yards.bin';open(out,'wb').write(gz)
print('plots',len(P),'json',len(raw)//1024,'KB, packed',len(gz)//1024,'KB');print('hidden panels',nh,'post triangles',np_,dict(cn))
