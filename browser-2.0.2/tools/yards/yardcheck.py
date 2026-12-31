# independent check of the finished plan: does anything leave its plot, stand in a fence, a hedge, a house, on a way or on the road
import pickle,json,math,collections,sys,numpy as np
import plan2 as B
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
Z=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'plan2b.pkl','rb'));R=B.R;SD=np.load('/home/claude/fx/sd205.npy',mmap_mode='r');NM=list(B.OBJ);C=collections.Counter();BAD=[]
def road(g):
    x0,z0,x1,z1=g.bounds;n=0
    for x in np.arange(x0,x1+.01,.3):
        for z in np.arange(z0,z1+.01,.3):
            i,j=int((1523.4-z)/.6),int((x+523.2)/.6)
            if 0<=i<3412 and 0<=j<3412 and SD[i,j]>.12 and g.contains(Point(x,z)):n+=1
    return n*.09
poly=lambda nm,x,z,a,foot=True:(lambda q:B.rect(q[0],q[1],q[2],q[3],math.degrees(q[4])))(B.spot(nm,x,z,math.radians(a),0.,foot))
FA=[];HA=[];SA=[]
for z in Z:
    D=B.CAT[z['fs'][0][0]]
    for s,f,P in z['f']:FA.append((z['n'],LineString([p[:2] for p in P]).buffer(.16 if D['f']=='gabion' else .04,cap_style=2)))
    for h in z['h']:HA.append((z['n'],LineString(h[3]).buffer(h[2]*.42,cap_style=2)))
    for s in z['s']:SA.append((z['n'],B.rect(s[1],s[2],s[3],s[4],s[5]),s[0]))
FT_,HT_,ST_=[STRtree([q[1] for q in L]) for L in(FA,HA,SA)]
HW=[b['g'] for b in B.A.HB];HWT=STRtree(HW)
def rep(k,z,nm,v,c):C[k]+=1;BAD.append((k,z['adr'],nm,round(float(v),2),(round(c.x,1),round(c.y,1))))
for z in Z:
    n=z['n'];g=R[n]['g'];O=[];ways=unary_union([Polygon(w) for w in z['ways']]) if z['ways'] else Polygon()
    for o in z['o']:
        nm=NM[o[0]]
        if nm=='dish':continue
        O.append((nm,poly(nm,o[1],o[2],o[4]),poly(nm,o[1],o[2],o[4],False)))
    if z['b']:b=z['b'];L=len(b[7])*.66;a=math.degrees(math.atan2(b[6],b[5]));O.append(('bins',B.rect(b[1],b[2],L,.8 if b[0] else .64,a),)*1+(B.rect(b[1],b[2],L,.8 if b[0] else .64,a),))
    if z.get('v') and z['v']['k']=='v':v=z['v'];f=lambda u,e:(v['x']+v['nx']*e-v['nz']*u,v['z']+v['nz']*e+v['nx']*u);p=Polygon([f(-v['hw'],.1),f(v['hw'],.1),f(v['hw'],v['d']),f(-v['hw'],v['d'])]);O.append(('veranda',p,p))
    if 'ba' in z:v=z['ba'];f=lambda u,e:(v[0]+v[2]*e-v[3]*u,v[1]+v[3]*e+v[2]*u);p=Polygon([f(-v[8]/2,.1),f(v[8]/2,.1),f(v[8]/2,v[9]),f(-v[8]/2,v[9])]);O.append(('balcony',p,p))
    if 'pl' in z:v=z['pl'];p=B.rect(v['x'],v['z'],v['w']+.6,v['d']+.6,v['a']);O.append(('pool',p,p))
    for i,(nm,p,full) in enumerate(O):
        c=p.centroid;a=p.difference(g).area
        if a>.02:rep('outside the plot',z,nm,a,c)
        a=full.difference(g).area
        if a>.12 and nm in B.CANOPY:rep('canopy over the line',z,nm,a,c)
        for k in FT_.query(p):
            a=FA[int(k)][1].intersection(p).area
            if a>.008:rep('in a fence',z,nm,a,c);break
        for k in HT_.query(p):
            a=HA[int(k)][1].intersection(p).area
            if a>.05:rep('in a hedge',z,nm,a,c);break
        for k in ST_.query(p):
            a=SA[int(k)][1].intersection(p).area
            if a>.04:rep('in a shed',z,nm,a,c);break
        if nm not in('veranda','balcony'):
            for k in HWT.query(p):
                a=HW[int(k)].intersection(p).area
                if a>.10:rep('in a house',z,nm,a,c);break
        a=ways.intersection(p).area
        if a>.12 and nm not in('veranda','balcony','lamp','pergola','parasol','cantilever'):rep('on a way',z,nm,a,c)
        a=road(p)
        if a>.1:rep('on the road',z,nm,a,c)
        for m,(n2,p2,_) in enumerate(O[:i]):
            a=p2.intersection(p).area
            if a>.05 and not{nm,n2}&{'parasol','cantilever','pergola','balcony','lamp'}:rep('in one another',z,nm+'+'+n2,a,c)
for i,(n,p,t) in enumerate(SA):
    z={'adr':R[n]['adr']};c=p.centroid;a=p.difference(R[n]['g']).area
    if a>.05:rep('shed outside the plot',z,t,a,c)
    a=max([FA[int(k)][1].intersection(p).area for k in FT_.query(p)],default=0)
    if a>.03:rep('shed in a fence',z,t,a,c)
    a=max([HA[int(k)][1].intersection(p).area for k in HT_.query(p)],default=0)
    if a>.15:rep('shed in a hedge',z,t,a,c)
    a=max([HW[int(k)].intersection(p).area for k in HWT.query(p)],default=0)
    if a>.6:rep('shed in a house',z,t,a,c)
    if road(p)>.2:rep('shed on the road',z,t,road(p),c)
    for k in ST_.query(p):
        if int(k)<i and SA[int(k)][1].intersection(p).area>.3:rep('shed in a shed',z,t,SA[int(k)][1].intersection(p).area,c)
for n,p in HA:
    z={'adr':R[n]['adr']};a=road(p)
    if a>.5:rep('hedge on the road',z,'',a,p.centroid)
    a=max([HW[int(k)].intersection(p).area for k in HWT.query(p)],default=0)
    if a>.4:rep('hedge in a house',z,'',a,p.centroid)
for n,p in FA:
    z={'adr':R[n]['adr']};a=road(p)
    if a>.15:rep('fence on the road',z,'',a,p.centroid)
print(dict(C));json.dump(BAD,open('yardbad.json','w'))
for k in C:print(k,[b[1:] for b in sorted([b for b in BAD if b[0]==k],key=lambda b:-b[3])[:5]])
