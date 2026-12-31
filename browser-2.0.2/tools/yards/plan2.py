# stage 2: fences, gates, hedges, terraces, sheds, balconies and everything that stands in the yards
import pickle,json,math,random,collections,numpy as np,cv2,sys,gzip
from multiprocessing import Pool
from shapely.geometry import Point,LineString,Polygon,MultiPolygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
import plan1 as A
from plan1 import R,Win,disk,rect,rnd,kind
from catalog import F as CAT

P1=pickle.load(open('plan1.pkl','rb'));CO=[(c['n'],LineString(c['line']).buffer(c['w']/2,cap_style=2),c) for c in P1['CO']];COT=STRtree([c[1] for c in CO]);Q1={q['n']:q for q in P1['Q']};SH=P1['SH']
GG=np.load('gground.npy',mmap_mode='r');NDV=None
def gy(x,z):
    u=(x+520)*5-.5;v=(1520-z)*5-.5;i=int(np.clip(v,0,10198));j=int(np.clip(u,0,10198));f=u-j;g=v-i;q=GG[i:i+2,j:j+2];return float((q[0,0]*(1-f)+q[0,1]*f)*(1-g)+(q[1,0]*(1-f)+q[1,1]*f)*g)
WI=json.load(open('windows.json'));WIT=STRtree([Point(w[0],w[1]) for w in WI])
dot=lambda a,b:a[0]*b[0]+a[1]*b[1]
OPENP=set(json.load(open('open.json')))                          # plots without a street fence on the photos
PLA_=json.load(open('plates.json'));PLT=STRtree([Point(q[0],q[1]) for q in PLA_])
# ------------- who builds the fence between two neighbours: the right side seen from the street (Brandenburg rule)
def fronts():
    I={};pairs=collections.defaultdict(list)
    for n,r in enumerate(R):
        f=[p for p in r['pc'] if p['lab'][0]=='r'];q=Q1.get(n);p=q['walk']['p'] if q and q.get('walk') else (max(f,key=lambda t:t['L']) if f else None)
        r['in']=(-p['o'][0],-p['o'][1]) if p else (0.,1.);c=r['g'].centroid;r['cc']=(c.x,c.y)
        for p in r['pc']:
            if p['lab'][0]=='p':pairs[tuple(sorted((n,p['lab'][1])))].append(p)
    for (a,b),l in pairs.items():
        L=sum(p['L'] for p in l);m=[sum((p['a'][k]+p['b'][k])/2*p['L'] for p in l)/L for k in(0,1)];v=[]
        for n in(a,b):
            i=R[n]['in'];rt=(i[1],-i[0]);c=R[n]['cc'];d=(m[0]-c[0],m[1]-c[1]);v.append(dot(d,rt)/(math.hypot(*d)+.1))
        o=a if v[0]>v[1]+.02 else b if v[1]>v[0]+.02 else min(a,b)
        if R[a]['old']>.2:o=b
        if R[b]['old']>.2:o=a
        I[(a,b)]=o
    return I
OWN=fronts()
# ------------- hedges that the photo and the height model show along the outline
HI=[i for i in A.HE];HIT=STRtree([Point(i[3],i[5]) for i in HI])
CARS=[Polygon([(i[3]+math.cos(i[6])*u*.95+math.sin(i[6])*v*2.25,i[5]-math.sin(i[6])*u*.95+math.cos(i[6])*v*2.25) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]) for i in A.EX['I'] if 30<=i[2]<=35];CART=STRtree(CARS)
def hedges(W,p,g):
    n=max(1,int(p['L']/.5));st=[]
    for k in range(n):
        s=(k+.5)*p['L']/n;c=(p['a'][0]+p['t'][0]*s,p['a'][1]+p['t'][1]*s);v=np.arange(-2.4,2.41,.2);h=[];w=[]
        for e in v:                                              # e > 0 = inside the plot
            i=W.ij(c[0]-p['o'][0]*e,c[1]-p['o'][1]*e);ok=W.ok(*i);h.append(W.nh[i] if ok else 0);w.append(W.nv[i] if ok else 0)
        h=np.array(h);w=np.array(w);m=(h>75)&(h<430)&(w>14);b=None;i=0
        while i<len(m):
            if m[i]:
                j=i
                while j+1<len(m) and m[j+1]:j+=1
                wd=(j-i+1)*.2;ce=(v[i]+v[j])/2;ht=float(np.percentile(h[i:j+1],85))/100
                if .5<=wd<=2.9 and abs(ce)<1.35 and .85<ht<3.5 and i>0 and j<len(m)-1 and (b is None or abs(ce)<abs(b[0])):b=(float(ce),wd,ht)
                i=j+1
            else:i+=1
        if b:
            x,z=c[0]-p['o'][0]*b[0],c[1]-p['o'][1]*b[0]
            if len(HIT.query(Point(x,z).buffer(.9))):b=None
        st.append((s,b))
    out=[];cur=[]
    def flush():
        if cur and cur[-1][0]-cur[0][0]>=2.6:
            q=[c for c in cur if c[1]];out.append(dict(s0=cur[0][0]-.25,s1=cur[-1][0]+.25,e=float(np.median([c[1][0] for c in q])),w=float(np.median([c[1][1] for c in q])),h=float(np.median([c[1][2] for c in q]))))
    gap=0
    for s,b in st:
        if b:cur.append((s,b));gap=0
        else:
            gap+=1
            if gap>2:
                while cur and not cur[-1][1]:cur.pop()
                flush();cur=[]
            elif cur:cur.append((s,None))
    while cur and not cur[-1][1]:cur.pop()
    flush();return out
SEENP=[s for s in A.OLD if not s['ass']];SPT=STRtree([LineString(s['e']) for s in SEENP]);LIKE=dict(matA=1,mat=0,chain=8,wire=43,white=14,boards=26,jaeger=21,rail=36,arch=42,arcs=45,hslat=33,iron=40,slats=27)
# ------------- every way of every plot: a fence, hedge, shed or thing may not stand on it, whoever owns it
import shapely
def _ways():
    L=[]
    for n,q in Q1.items():
        w=q.get('walk');d=q.get('drv')
        if d:L.append((n,'c',LineString(rnd(d['line'],2.2)),.95))
        if w:
            l=rnd(w['line']);l=l+[tuple(map(float,t)) for t in w['stair'][1:]] if w.get('stair') else l
            if len(l)>1:L.append((n,'w',LineString(l),.30))
        for m in q.get('more',[]):
            if len(m)>1:L.append((n,'m',LineString(rnd(m)),.30))
    for n,g_,c in CO:L.append((n,'k',LineString(c['line']),.95 if c['w']>2 else .30))
    return L
WAYL=_ways();WAYT=STRtree([w[2] for w in WAYL])
def around(g,m=2.5):return [WAYL[int(i)] for i in WAYT.query(g.buffer(m))]
def onway(a,b,half,WS,st=.1):
    "stretches of the segment a-b that a walker or a car on a way would touch"
    L=math.dist(a,b);n=max(1,int(math.ceil(L/st)));P=shapely.points([(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]);h=np.zeros(n+1,bool)
    for w in WS:h|=shapely.distance(w[2],P)<w[3]+half
    o=[];i=0
    while i<=n:
        if h[i]:
            j=i
            while j<n and h[j+1]:j+=1
            o.append((max(0,(i-1)*L/n),min(L,(j+1)*L/n)));i=j
        i+=1
    return o
def sdat(x,z):
    i,j=int((1523.4-z)/.6),int((x+523.2)/.6);return float(RD5[i,j]) if 0<=i<3412 and 0<=j<3412 else -2.5
def runsof(p,L,test,st=.2,pad=.12):
    "stretches along a side where test(s) holds"
    n=max(1,int(L/st));o=[];i=0;h=[test((k+.5)*L/n) for k in range(n)]
    while i<n:
        if h[i]:
            j=i
            while j+1<n and h[j+1]:j+=1
            o.append((max(0,i*L/n-pad),min(L,(j+1)*L/n+pad)));i=j
        i+=1
    return o
def cutout(iv,cuts):
    for a,b in cuts:iv=[q for s,e in iv for q in((s,min(e,a)),(max(s,b),e)) if q[1]-q[0]>.0]
    return iv
# ------------- one plot, one kind of fence. Filmed panels give the kind of their plot; pieces of another kind on the same plot are taken out
NC=[len(d['c']) for d in CAT]
def like(s):
    r,g,b=s['col'];l=(r+g+b)/3;p=s['pat'];c=[r,g,b]
    if p=='matA':return 1,(c if l<180 else CAT[1]['c'][0])
    if p=='mat':return (0,c) if l<200 else (2,CAT[2]['c'][0])
    if p=='white':return (13,c) if l>170 else (15,c) if l<92 else (14,c)
    if p=='jaeger':return 21,(c if l<170 else CAT[21]['c'][0])
    if p=='iron':return 40,(c if l<200 else CAT[40]['c'][0])
    return dict(chain=8,wire=43,boards=26,rail=36,arch=6,arcs=45,hslat=33,slats=27)[p],c
def filmed():
    pt=STRtree([r['g'] for r in R]);A_=collections.defaultdict(lambda:collections.Counter());own={};h=collections.defaultdict(list);col=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
    for i,s in enumerate(SEENP):
        l=LineString(s['e']);m=l.interpolate(.5,normalized=True);b=[]
        for j in pt.query(m.buffer(1.3)):
            j=int(j)
            if R[j]['old']>.2:continue
            for p in R[j]['pc']:
                d=LineString([p['a'],p['b']]).distance(m)
                if d<1.25:b.append((d+(0 if p['lab'][0]=='r' else .3),j,p['lab'][0]))
        if not b:own[i]=[];continue
        b.sort();f=[q for q in b if q[2]=='r'];w=[f[0][1]] if f else sorted({q[1] for q in b});own[i]=(w,bool(f));k=like(s)
        for j in w:A_[j][k[0]]+=l.length*(3 if f else 1);col[j][k[0]][tuple(k[1])]+=l.length;h[j].append((k[0],s['y1']-s['y0']))
    ST_={}
    for j,c in A_.items():
        k,v=c.most_common(1)[0]
        if v>=3:ST_[j]=(k,list(col[j][k].most_common(1)[0][0]),float(np.median([t for q,t in h[j] if q==k])))
    drop=set();pair={}
    for i,s in enumerate(SEENP):
        if not own[i]:continue
        w,f=own[i];k=like(s)[0];ok=[j for j in w if j in ST_ and ST_[j][0]==k]
        if not ok:drop.add(i)
        elif not f and len(w)>1:
            for a in w:
                for b in w:
                    if a<b:pair.setdefault((a,b),collections.Counter())[ok[0]]+=LineString(s['e']).length
    return ST_,drop,{k:v.most_common(1)[0][0] for k,v in pair.items()}
FST,FDROP,FOWN=filmed();OWN.update({k:v for k,v in FOWN.items() if k in OWN})
SPN=['thuja','privet','beech','laurel','berberis','ivy','box','free']
def hash_(a,b):
    import zlib
    return zlib.crc32((str(a)+'|'+str(b)).encode())
SEENK=[LineString(s['e']) for i,s in enumerate(SEENP) if i not in FDROP];SKT=STRtree(SEENK)
OPF={'boards','lamella','reed','weave','slat','sheet','gabion','plates'}
def klass(st):
    D=CAT[st['f']]
    return 'H' if D['f']=='hedge' else 'O' if st['h']>=1.2 and (D['f'] in OPF or D.get('strip')==1 or D.get('dbl')) else 'S'
def ownside(n,p,S):
    "what a plot puts on one of its sides: its own fence (distance from the line), a hedge on its own ground, or nothing because the neighbour's hedge serves both"
    st=S[n];a=klass(st);D=CAT[st['f']];th=dict(gabion=.17,plates=.05,weave=.06).get(D['f'],.045)
    if p['lab'][0]!='p' or p['lab'][1] not in S:return dict(f=a!='H',e=max(.03,th if D['f']=='gabion' else .03),h='own' if a=='H' else None)
    j=p['lab'][1];b=klass(S[j]);o=OWN[tuple(sorted((n,j)))]==n;hb=S[j]['h']
    if a=='O':return dict(f=True,e=th+.03,h=None)
    if a=='H':return dict(f=False,h=None if b=='H' and not o else 'own')
    if b=='O':return dict(f=False,h='pair',hh=min(2.15,max(1.35,hb+.12)))
    if b=='H':return dict(f=o,e=.03,h=None)
    return dict(f=o,e=.03,h=None if o else 'pair',hh=min(1.9,max(1.25,hb+.12)))
same=lambda p,q:p['e']==q['e'] and abs(p['a'][0]-q['a'][0])<1e-6 and abs(p['a'][1]-q['a'][1])<1e-6
# ------------- pass A: what is where along every outline
def passA(n):
    r=R[n];q=Q1.get(n)
    if r['old']>.2:return dict(n=n,pc=[])
    g=r['g'];W=Win(g);out=[];rf=(W.top>160).astype(np.uint8);bl=cv2.erode(rf,disk(.5));wl=np.zeros(W.sh,np.uint8);bx=box(g.bounds[0]-3,g.bounds[1]-3,g.bounds[2]+3,g.bounds[3]+3)
    for i in A.WT.query(bx):
        w=A.WL[int(i)]
        if w[-2]=='wall' and (w[-1]!=w[-1] or w[-1]>1.5):(a,b),(c,d)=W.ij(w[2],w[3]),W.ij(w[4],w[5]);cv2.line(wl,(b,a),(d,c),1,1)
    wl=cv2.dilate(wl,disk(.3));shp=[Polygon(s) for s in (q or {}).get('shp',[])];sm=W.fill(MultiPolygon(shp)) if shp else np.zeros(W.sh,np.uint8)
    # neighbours' sheds count as well
    for j in A_near(n):
        for s in Q1.get(j,{}).get('shp',[]):sm|=W.fill(Polygon(s))
    seen=[SEENK[int(i)] for i in SKT.query(g.buffer(1.6))];sf=np.zeros(W.sh,np.uint8)
    for l in seen:(a,b)=[W.ij(*p) for p in l.coords[:2]];cv2.line(sf,(a[1],a[0]),(b[1],b[0]),1,1)
    sf=cv2.dilate(sf,disk(.8)) if seen else sf
    for k,p in enumerate(r['pc']):
        own=not(p['lab'][0]=='p' and OWN[tuple(sorted((n,p['lab'][1])))]!=n);gt=[]
        if q:
            for w in('drv','walk'):
                t=q.get(w)
                if t and same(t['p'],p) and not(w=='walk' and t.get('alone')):gt.append((t['s']-t['w']/2,t['s']+t['w']/2,w))
        m=max(2,int(p['L']/.2));S=(np.arange(m)+.5)*p['L']/m;B=[];Z=[];ln=LineString([p['a'],p['b']]);gap=[]
        for i in COT.query(ln):
            if CO[int(i)][0]==n:continue
            q_=ln.intersection(CO[int(i)][1].buffer(.1))
            for h in (q_.geoms if hasattr(q_,'geoms') else [q_]):
                if h.length>.2:u=[ln.project(Point(*c)) for c in h.coords];gap.append((min(u)-.05,max(u)+.05,'gap'))
        for s in S:
            c=(p['a'][0]+p['t'][0]*s,p['a'][1]+p['t'][1]*s);i=W.ij(*c);ok=W.ok(*i);B.append(ok and bool(bl[i] or wl[i] or sm[i]));Z.append(ok and bool(sf[i]))
        def runs(v,mn):
            o=[];i=0
            while i<len(v):
                if v[i]:
                    j=i
                    while j+1<len(v) and v[j+1]:j+=1
                    if (j-i+1)*p['L']/m>=mn:o.append((i*p['L']/m,(j+1)*p['L']/m))
                    i=j+1
                else:i+=1
            return o
        out.append(dict(k=k,own=own,gt=gt+gap,bl=runs(B,.3),sn=runs(Z,1.3),hx=runs([bool(len(HIT.query(Point(p['a'][0]+p['t'][0]*s-p['o'][0]*.35,p['a'][1]+p['t'][1]*s-p['o'][1]*.35).buffer(1.15)))) for s in S],1.4),hg=hedges(W,p,g)))
    # colour of the hedges for the species
    return dict(n=n,pc=out)
def A_near(n):
    return [int(j) for j in PTR.query(R[n]['g'].buffer(1.)) if int(j)!=n]
PTR=STRtree([r['g'] for r in R])
# ------------- one design for a whole plot: street, sides, back and gate; neighbours differ
GATE=dict(hedge=[1,0,36,43,12,14,26],gabion=[33,36],plates=[45,46,44],breeze=[46,47,44],palis=[12,14],weave=[18],field=[23,18])
WG={48:42,49:41,50:39}
def styles(PA):
    rng=random.Random(11);cnt=collections.Counter();S={};order=sorted(range(len(R)),key=lambda n:(R[n]['adr'].split(' ')[0],R[n]['cc'][0]//40,R[n]['cc'][1]));pos=collections.defaultdict(list)
    al=[d['id'] for d in CAT if d['f']!='hedge'];hd=[d['id'] for d in CAT if d['f']=='hedge'];wt={d['id']:d['w']*(.42 if d['u']=='s' else 1.) for d in CAT}
    for n in order:
        r=R[n];pa=PA.get(n)
        if not pa or not pa['pc']:continue
        L=H=0;hh=[]
        for q in pa['pc']:
            if r['pc'][q['k']]['lab'][0]=='r':
                L+=r['pc'][q['k']]['L']
                for h in q['hg']:H+=h['s1']-h['s0'];hh.append((h['s1']-h['s0'],h['h']))
                for a,b in q['hx']:H+=b-a;hh.append((b-a,1.35))
        real=L>0 and H/L>.45;nb=A_near(n);near={S[j]['f'] for j in nb if j in S};nf={CAT[S[j]['f']]['f'] for j in nb if j in S}
        def pick(ids,cn):
            b=None
            for i in ids:
                d=min((math.dist(r['cc'],p) for p in pos[i]),default=400);v=(cn[i]+rng.random()*.9)/wt[i]+(9 if i in near else 0)+(2.5 if CAT[i]['f'] in nf else 0)+max(0,130-d)/22
                if b is None or v<b[0]:b=(v,i)
            return b[1]
        old=FST.get(n)
        if old:f=old[0]
        elif real:
            h=sum(a*b for a,b in hh)/sum(a for a,b in hh);ids=[58] if h>1.95 else [58,60,61,63] if h>1.5 else [59,60,61,63] if h>1.1 else [59,62,64,65];f=pick([i for i in ids if i in hd],cnt)
        else:f=pick(al+(hd if rng.random()<.12 else []),cnt)
        cnt[f]+=1;pos[f].append(r['cc']);D=CAT[f];col=rng.randrange(NC[f]);hgt=rng.uniform(*D['h'])
        if old:
            c=[int(v) for v in old[1]]
            if c not in D['c']:D['c'].append(c)
            col=D['c'].index(c);hgt=min(1.75,max(.85,old[2]))
        pt=WG[f] if f in WG else rng.choice(GATE[D['f']]) if D['f'] in GATE else 1 if D.get('ring') and D['f']=='mat' else f
        S[n]=dict(f=f,c=col,h=round(hgt,2),g=pt,gc=col if pt==f else rng.randrange(NC[pt]),gh=round(hgt if pt==f else min(1.45,max(CAT[pt]['h'][0],min(CAT[pt]['h'][1],hgt+.1))),2),real=real,old=bool(old))
    return S,cnt
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='a':
    with Pool(8) as P:PA={q['n']:q for q in P.map(passA,range(len(R)),chunksize=8)}
    S,c=styles(PA);pickle.dump(dict(PA=PA,S=S,C=[d['c'] for d in CAT]),open('plan2a.pkl','wb'));print('designs',len(c),'real hedge fronts',sum(v['real'] for v in S.values()),'filmed',sum(v['old'] for v in S.values()),'filmed panels out',len(FDROP),'kinds of plots',collections.Counter(klass(v) for v in S.values()))
    print(sorted(c.items(),key=lambda t:-t[1]));bad=sum(1 for n in S for j in A_near(n) if j in S and S[j]['f']==S[n]['f'])/2;print('neighbours with the same fence',bad)
    print('hedge m',round(sum(h['s1']-h['s0'] for q in PA.values() for p in q['pc'] if p['own'] for h in p['hg'])),'fence line m',round(sum(R[n]['pc'][p['k']]['L'] for n,q in PA.items() for p in q['pc'] if p['own'])))
# ------------- pass B: geometry and things
C=lambda v:int(round(v*100))
def lines(P,w,lift=.02,st=.75):
    "ribbon that follows the ground: stations with left, middle, right"
    L=LineString(P);n=max(1,int(math.ceil(L.length/st)));S=[]
    if L.length<.15:return S
    for i in range(n+1):
        d=L.length*i/n;p=L.interpolate(d);a=L.interpolate(max(0,d-.12));b=L.interpolate(min(L.length,d+.12));t=np.array((b.x-a.x,b.y-a.y));t/=max(1e-6,np.hypot(*t));l=(-t[1],t[0]);h=w/2;q=[]
        for e in(1,0,-1):x,z=p.x+l[0]*h*e,p.y+l[1]*h*e;q+=[x,z,gy(x,z)+lift]
        S.append(q)
    return S
def within(q,g,m=.13,far=1.9):
    "moves a rectangle the shortest way until it stands inside the plot; None when that takes more than far metres"
    G=g.buffer(-m)
    if G.is_empty:return None
    if G.contains(q):return q
    c=np.array(q.centroid.coords[0]);dx=dz=0.;from shapely.affinity import translate
    for _ in range(40):
        t=translate(q,dx,dz)
        if G.contains(t):return t
        out=[p for p in t.exterior.coords[:4] if not G.contains(Point(p))]
        if not out:out=[t.difference(G).representative_point().coords[0]]
        v=np.zeros(2)
        for p in out:
            e=G.exterior if G.geom_type=='Polygon' else max(G.geoms,key=lambda k:k.area).exterior;n_=e.interpolate(e.project(Point(p)));w_=np.array((n_.x-p[0],n_.y-p[1]))
            if np.hypot(*w_)>np.hypot(*v):v=w_
        l=np.hypot(*v)
        if l<1e-4:return None
        dx+=v[0]*(1+.02/l);dz+=v[1]*(1+.02/l)
        if math.hypot(dx,dz)>far:return None
    return None
RD5=np.load('/home/claude/fx/sd205.npy',mmap_mode='r') if __import__('os').path.exists('/home/claude/fx/sd205.npy') else np.load('/home/claude/rd/sd.npy',mmap_mode='r')
def lane(W):
    "cells of the window where the game shows carriageway"
    x=(np.arange(W.sh[1])+W.j0+.5)/5-520;z=1520-(np.arange(W.sh[0])+W.i0+.5)/5;j=np.clip(((x+523.2)/.6).astype(int),0,3411);i=np.clip(((1523.4-z)/.6).astype(int),0,3411);return (np.asarray(RD5[i[0]:i[-1]+1,j[0]:j[-1]+1])[np.ix_(i-i[0],j-j[0])]>-.08).astype(np.uint8)
class Occ:
    def __init__(s,W,base):s.W=W;s.m=base.copy()
    def free(s,x,z,w,d,a=0.,lim=0,bits=7):
        c,q=math.cos(a),math.sin(a);n=max(2,int(w/.22)+1);k=max(2,int(d/.22)+1);u=np.linspace(-w/2,w/2,n);v=np.linspace(-d/2,d/2,k);U,V=np.meshgrid(u,v);X=x+U*c-V*q;Z=z+U*q+V*c
        i=np.round((1520-Z)*5-.5-s.W.i0).astype(int);j=np.round((X+520)*5-.5-s.W.j0).astype(int)
        if i.min()<0 or j.min()<0 or i.max()>=s.W.sh[0] or j.max()>=s.W.sh[1]:return False
        return int(np.count_nonzero(s.m[i,j]&bits))<=lim
    def put(s,x,z,w,d,a=0.,g=.12):s.m|=s.W.fill(rect(x,z,w+2*g,d+2*g,math.degrees(a)))
def colour(W,g,mn=12):
    "median colour of the photo where it shows bare paved ground"
    m=(W.fill(g)>0)&(W.ev>.55)&(W.nh<60)
    if m.sum()<mn:return None
    q=np.array(A.RGB[W.i0:W.i1,W.j0:W.j1,:3])[m];return [int(v) for v in np.median(q,0)]
PAVE={'pflaster':0,'platten':1,'klinker':2,'kies':3,'beton':4,'gitter':5,'natur':6,'spur':7,'wasch':8,'asphalt':9,'verbund':10,'tritt':11,'holz':12,'splitt':13}
def pave(c,rng,wide):
    if c:
        r,g,b=c;l=(r+g+b)/3
        if r-b>26 and r>g*1.09:k=rng.choice(['pflaster','klinker','verbund']);col=[176,104,84] if r-b>44 else [172,122,100]
        elif l>178:k=rng.choice(['platten','beton','pflaster','kies']);col=[206,202,192]
        elif r-b>17:k=rng.choice(['kies','splitt','pflaster','wasch','verbund']);col=[190,176,150]
        elif l<104:k=rng.choice(['pflaster','asphalt','verbund']);col=[112,112,112]
        else:k=rng.choice(['pflaster','platten','verbund','pflaster','natur','wasch']);col=[164,162,156]
    else:
        k=rng.choice(['spur','gitter','kies','pflaster','verbund'] if wide else ['tritt','platten','klinker','natur','kies','wasch','pflaster','splitt','holz']);col=rng.choice([[168,164,156],[150,148,144],[176,120,98],[190,182,166],[128,126,124]])
    if not wide and k=='asphalt':k='platten'
    v=rng.uniform(.93,1.07);return PAVE[k],[int(min(255,q*v)) for q in col]
OBJ=dict(bench_wood=(1.7,.75),bench_iron=(1.6,.7),beer_set=(2.3,1.9),dining=(3.0,2.6),plastic_set=(2.5,2.5),lounge=(2.8,2.3),bistro=(1.7,1.2),parasol=(.7,.7),cantilever=(1.1,1.1),kettle=(.8,.8),gasgrill=(1.5,.7),bbq=(1.7,1.1),tripod=(1.7,1.7),firebowl=(2.8,2.8),trampoline=(3.7,3.7),swing=(3.3,2.6),slide=(3.4,1.0),tower=(3.6,2.6),sandbox=(1.7,1.7),playhouse=(2.3,2.3),goal=(2.5,1.2),basket=(1.1,.9),tabletennis=(3.4,2.4),kidpool=(1.9,1.9),pond=(3.0,2.2),hottub=(2.2,2.2),shower=(1.,1.),hammock=(3.3,1.3),hollywood=(2.2,1.5),loungers=(2.3,2.2),strandkorb=(1.4,1.1),raisedbed=(2.1,1.1),greenhouse=(2.6,2.1),veg=(3.2,2.4),compost=(1.3,1.3),barrel=(.75,.75),ibc=(1.3,1.1),woodpile=(2.4,.8),chopping=(1.2,1.),barrow=(1.6,.8),mower=(1.,.9),dryer=(2.6,2.6),clothesline=(4.2,.7),birdhouse=(.5,.5),birdbath=(.7,.7),gnomes=(1.2,.7),pots=(1.1,.5),rosearch=(1.6,.7),pump=(.9,.7),rockery=(2.0,1.4),flagpole=(.5,.5),bikes=(1.9,.9),doghouse=(1.3,1.1),coop=(2.9,1.6),hives=(1.9,.8),trailer=(3.2,1.7),caravan=(5.4,2.3),boat=(5.0,2.0),pergola=(3.2,2.6),gazebo=(3.1,3.1),fountain=(1.1,1.1),statue=(.8,.8),bughotel=(1.,.5),scarecrow=(.8,.6),winebarrel=(.8,.8),moped=(1.9,.8),hose=(.7,.45),tyres=(1.5,.8),windmill=(1.2,1.2),sundial=(.6,.6),tractor=(1.9,1.1),wellhouse=(1.4,1.4),seesaw=(2.6,.7),lamp=(.3,.3),dish=(.6,.4),shelf=(1.3,.5))
OID={k:i for i,k in enumerate(OBJ)}
FT=json.load(open('foot.json'));CANOPY={'parasol':(-.45,.45,-.45,.45),'cantilever':(-.6,.6,-.62,.5)}   # what the thing really covers: u0 u1 v0 v1 in its own frame; big umbrellas stand on a small foot
def spot(nm,x,z,ya,m=.06,foot=True):
    u0,u1,v0,v1=(CANOPY.get(nm) if foot else None) or FT[nm][:4];cu,cv=(u0+u1)/2,(v0+v1)/2;c,q=math.cos(ya),math.sin(ya);return x-q*cu+c*cv,z+c*cu+q*cv,v1-v0+2*m,u1-u0+2*m,ya
ZONE=dict(terr=['dining','lounge','bistro','cantilever','kettle','gasgrill','hollywood','loungers','strandkorb','winebarrel','parasol','hottub','pergola'],
 gard=['bench_wood','beer_set','plastic_set','bbq','tripod','firebowl','trampoline','swing','slide','tower','sandbox','playhouse','goal','tabletennis','kidpool','pond','hammock','hollywood','loungers','raisedbed','greenhouse','veg','barrow','dryer','clothesline','birdhouse','birdbath','pump','doghouse','coop','hives','gazebo','bughotel','scarecrow','seesaw','trailer','chopping','hottub','strandkorb','wellhouse','mower','shower','boat','windmill','sundial','tractor'],
 front=['bench_iron','bench_wood','gnomes','birdbath','fountain','statue','rockery','tyres','windmill','sundial','flagpole','pump','bistro','rosearch','winebarrel','birdhouse','lamp'],
 wall=['barrel','ibc','woodpile','bikes','moped','hose','bench_wood','shelf','gasgrill','pots'],
 drive=['basket','trailer','moped','tractor','caravan'])
def ok_(o,nm,q,ya,lim=0,bits=7,m=.06,foot=True):return o.free(*spot(nm,q[0],q[1],ya,m,foot),lim,bits)
def put_(o,nm,q,ya,g=.1):o.put(*spot(nm,q[0],q[1],ya,0),g)
def hardm(W,g,shp):
    rf=cv2.morphologyEx((W.top>100).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));bl=cv2.erode(rf,disk(.62));bx=box(g.bounds[0]-9,g.bounds[1]-9,g.bounds[2]+9,g.bounds[3]+9)
    for T,L,o in((A.WT,A.WL,2),(A.SWT,A.SW,0)):
        for i in T.query(bx):w=L[int(i)];(a,b),(c,d)=W.ij(w[o],w[o+1]),W.ij(w[o+2],w[o+3]);cv2.line(bl,(b,a),(d,c),1,1)
    return bl|(W.fill(MultiPolygon(shp)) if shp else 0),rf
def ccw(h):
    h=h if h.geom_type=='Polygon' else max(h.geoms,key=lambda q:q.area);c=list(h.exterior.coords)[:-1];a=sum(c[i][0]*c[(i+1)%len(c)][1]-c[(i+1)%len(c)][0]*c[i][1] for i in range(len(c)));return c if a>0 else c[::-1]
def edges(h):
    c=ccw(h.simplify(.12))
    for i in range(len(c)):
        a,b=np.array(c[i]),np.array(c[(i+1)%len(c)]);L=float(np.hypot(*(b-a)))
        if L>.9:t=(b-a)/L;yield a,t,np.array((t[1],-t[0])),L
def number(adr):
    import re
    m=re.search(r'(\d+)\s*([a-z]?)',adr.split(',')[0][5:]);return (m.group(1)+m.group(2)) if m else ''
_PA=_S=None
def init():
    global _PA,_S
    d=pickle.load(open('plan2a.pkl','rb'));_PA,_S=d['PA'],d['S']
    for q,c in zip(CAT,d['C']):q['c']=c
def passB(n):
    r=R[n];q=Q1.get(n);st=_S.get(n)
    if r['old']>.2 or not st:return None
    rng=random.Random('b'+r['id']);g=r['g'];W=Win(g);pa=_PA[n];O=dict(n=n,adr=r['adr'],nr=number(r['adr']),f=[],g=[],h=[],p=[],s=[],o=[],b=[],keep=[])
    D=CAT[st['f']];sd0=rng.randrange(999);O['fs']=[[st['f'],st['c'],C(st['h']),sd0],[st['f'],st['c'],C(st['h']),sd0],[st['g'],st['gc'],C(st['gh']),rng.randrange(999)],[8,0,C(max(.9,st['h']-.12)),sd0]]
    ins=W.fill(g);shp=[];cav=[];WS=around(g);cutm=0.
    P0=[Polygon(s) for s in (q or {}).get('shp',[])]
    for b in SH.get(n,[]):
        x,z,w,h,a,f=b['rect']
        if b['van']:cav.append(b);continue
        if any(p.centroid.distance(Point(x,z))<.6 for p in P0):
            sp_=rect(x,z,w,h,a);sp_=within(sp_,g)
            if sp_ is None:O['out']=O.get('out',0)+1;continue
            c_=sp_.centroid;x,z=c_.x,c_.y;b=dict(b,rect=[x,z,w,h,a,f]);ds_=[(sp_.distance(t[2]),t) for t in WS]
            if any(d_<t[3] and not(t[0]==n and t[1]=='c' and d_>.02) for d_,t in ds_) or any(sdat(*q_)>.1 for q_ in [*sp_.exterior.coords[:4],(x,z)]):O['drop']=O.get('drop',0)+1;continue
            shp.append((b,sp_))
    hard,rf=hardm(W,g,[p for _,p in shp]);inw=np.array(r['in']);tr=[A.TR[int(i)] for i in A.TT.query(g.buffer(2))]
    occ=((ins==0)|(cv2.dilate(hard,disk(.03))>0)).astype(np.uint8)|((cv2.dilate(hard,disk(.18))>0)*2).astype(np.uint8)|((cv2.erode(ins,disk(.35))==0)*4).astype(np.uint8)|lane(W);drv=(q or {}).get('drv');wk=(q or {}).get('walk');ver=(q or {}).get('ver');door=(q or {}).get('door')
    for t in tr:
        i=W.ij(t[0],t[1])
        if W.ok(*i):cv2.circle(occ,(i[1],i[0]),int((t[2]+.32)*5)+1,1,-1)
    for i in HIT.query(g.buffer(1)):h=HI[int(i)];i=W.ij(h[3],h[5]);occ|=0;cv2.circle(occ,(i[1],i[0]),5,1,-1) if W.ok(*i) else 0
    for _,p in shp:occ|=W.fill(p.buffer(.25))
    for i in CART.query(g):occ|=W.fill(CARS[int(i)].buffer(.2))
    for t in WS:occ|=W.fill(t[2].buffer(t[3]+.1,cap_style=2))
    if door and door is not None:d=door;occ|=W.fill(Polygon([(d[0]+d[2]*e-d[3]*u,d[1]+d[3]*e+d[2]*u) for u,e in((-.7,0),(.7,0),(.7,1.35),(-.7,1.35))]))
    # ---- ways
    dl=None;dg=None;ways=[]
    if drv:
        dl=rnd(drv['line'],2.2);dg=LineString(dl).buffer(drv['w']/2,cap_style=2);inn=dg.intersection(g);k,col=pave(colour(W,inn),rng,True)
        O['p'].append([k,col,drv['w'],lines(dl,drv['w'])]);ways.append(dg);p=drv['p'];o=drv.get('out')
        if o and .6<o[0]<9:
            e=(drv['c'][0]+p['o'][0]*o[0],drv['c'][1]+p['o'][1]*o[0]);ak=k if rng.random()<.5 and k not in(5,7) else 0;O['p'].append([ak,col if ak==k else [160,158,152],drv['w']+.5,lines([drv['c'],e],drv['w']+.5,.015)]);ways.append(LineString([drv['c'],e]).buffer(drv['w']/2+.2,cap_style=2))
        if drv.get('door'):
            d=drv['door'];w=d[4]+.5;a=(d[0]+d[2]*.03,d[1]+d[3]*.03);b=(d[0]+d[2]*2.3,d[1]+d[3]*2.3);O['p'].append([k if k not in(5,7) else 0,col,w,lines([a,b],w,.024)]);ways.append(LineString([a,b]).buffer(w/2,cap_style=2))
        occ|=W.fill(unary_union(ways).buffer(.12));O['dl']=dl;O['dw']=drv['w']
    if wk:
        pl=rnd(wk['line']);w=wk['w'];lg=LineString(pl);inn=lg.buffer(w/2).intersection(g);c=colour(W,inn);k,col=pave(c,rng,False);O['wl']=pl;O['ww']=w
        parts=[lg] if dg is None or wk.get('alone') and False else [lg.difference(dg.buffer(-.12))];seg=[s for m in parts for s in (m.geoms if hasattr(m,'geoms') else [m]) if s.length>.3]
        for s in seg:O['p'].append([k,col,w,lines(list(s.coords),w,.03,.6)])
        o=wk.get('out')
        if o and .5<o[0]<6.5 and not wk.get('alone'):
            p=wk['p'];e=(wk['c'][0]+p['o'][0]*o[0],wk['c'][1]+p['o'][1]*o[0]);O['p'].append([k,col,w,lines([wk['c'],e],w,.02,.6)]);ways.append(LineString([wk['c'],e]).buffer(w/2,cap_style=2))
        for m in q.get('more',[]):
            m=LineString(rnd(m));O['p'].append([k,col,.95,lines(list(m.coords),.95,.03,.6)]);lg=lg.union(m)
        occ|=W.fill(lg.buffer(w/2+.18));ways.append(lg.buffer(w/2))
    for n_,_,c_ in CO:                                           # the lane over the neighbour's land, where the town has no paved ground yet
        if n_!=n:continue
        lg=LineString(rnd(c_['line'],3.));w_=2.5 if c_['w']>2 else 1.15;kk_=rng.choice([7,3,7,13]) if c_['w']>2 else rng.choice([3,13,0]);col=rng.choice([[176,168,150],[160,154,142],[188,176,150]]);cur=[];N_=max(2,int(lg.length/.4))
        for i in range(N_+1):
            v=lg.interpolate(lg.length*i/N_)
            no=kind(v.x,v.y) in(1,3) or any(m_<n and LineString(o_['line']).distance(v)<1.25 for m_,_,o_ in CO)
            if not no:cur.append((v.x,v.y))
            if (no or i==N_) and cur:
                if len(cur)>4:O['p'].append([kk_,col,w_,lines(cur,w_,.018)])
                cur=[]
    if ver and door:
        d=door;y=gy(d[0]+d[2]*.6,d[1]+d[3]*.6);sill=max(.06,d[9] if d[9]==d[9] and d[9] is not None else .1);O['v']=dict(k=ver['k'],x=d[0],z=d[1],nx=d[2],nz=d[3],hw=ver['hw'],d=ver['d'],H=ver['H'],y=y,sl=sill,dw=d[4],dh=d[5],t=rng.randrange(6),s=rng.randrange(999));f=lambda u,e:(d[0]+d[2]*e-d[3]*u,d[1]+d[3]*e+d[2]*u)
        if ver['k']=='v':occ|=W.fill(Polygon([f(-ver['hw'],0),f(ver['hw'],0),f(ver['hw'],ver['d']),f(-ver['hw'],ver['d'])]).buffer(.2))
    if wk and wk.get('step'):e_=wk['step'];d=door;O['st']=[d[0]+d[2]*e_['e'],d[1]+d[3]*e_['e'],e_['y'],d[2],d[3],e_['h'],e_['n'],rng.randrange(999)]
    if q and q.get('new'):d=q['new'];O['nd']=[d[0],d[1],d[2],d[3],gy(d[0]+d[2]*.5,d[1]+d[3]*.5)+.1,rng.choice([40,41,42,43,52,53,54])]
    pq=A.POOL.get(n);pg=None
    if pq:
        pq=dict(pq)
        for k_ in(1.,.93,.86,.78,.7,.62,.55):
            q_=within(rect(pq['x'],pq['z'],pq['w']*k_+.9,pq['d']*k_+.9,pq['a']),g,.35,2.2)
            if q_ is not None and (k_<.6 or all(t[2].distance(q_)>t[3]-.3 for t in WS)):c_=q_.centroid;pq.update(x=c_.x,z=c_.y,w=pq['w']*k_,d=pq['d']*k_);break
        pg=rect(pq['x'],pq['z'],pq['w'],pq['d'],pq['a']);c_,s_=math.cos(math.radians(pq['a'])),math.sin(math.radians(pq['a']));yy=[gy(pq['x']+u*c_-v*s_,pq['z']+u*s_+v*c_) for u in np.linspace(-pq['w']/2-.35,pq['w']/2+.35,9) for v in np.linspace(-pq['d']/2-.35,pq['d']/2+.35,9)];y_=float(np.mean(yy)) if pq['above'] else max(yy)
        O['pl']=dict(k=pq['k'],x=pq['x'],z=pq['z'],w=pq['w'],d=pq['d'],a=pq['a'],ab=pq['above'],c=pq['rgb'],y=y_,s=rng.randrange(999),dr=y_-min(yy)+.1);occ|=W.fill(pg.buffer(.75));shp=[(b,p) for b,p in shp if p.intersection(pg.buffer(.3)).area<.3]
    for i in COT.query(g):
        if CO[int(i)][0]!=n:occ|=W.fill(CO[int(i)][1].buffer(.15))
    # ---- fences, hedges
    hs_=((cv2.dilate(hard,disk(.03))>0)|(W.fill(unary_union([p.buffer(.12) for _,p in shp]+([pg.buffer(.42)] if pg else [])))>0 if shp or pg else False)).astype(np.uint8)
    def inway(p,e,d):                                     # walls, sheds or carriageway in a strip of depth d around distance e
        def t(s_):
            for f_ in((-.45,0.,.45) if d>.1 else (0.,)):
                q_=(p['a'][0]+p['t'][0]*s_-p['o'][0]*(e+f_*d),p['a'][1]+p['t'][1]*s_-p['o'][1]*(e+f_*d));i_=W.ij(*q_)
                if d>.1 and W.ok(*i_) and hs_[i_] or sdat(*q_)>.1:return True
            return False
        return t
    def pt(p,s,e=0.):return (p['a'][0]+p['t'][0]*s-p['o'][0]*e,p['a'][1]+p['t'][1]*s-p['o'][1]*e)
    gates=[]
    has=any(k[2]!='gap' for x in pa['pc'] for k in x['gt'])
    if not has and not (q or {}).get('direct'):
        c=[x for x in pa['pc'] if x.get('own') and r['pc'][x['k']]['lab'][0]=='r' and r['pc'][x['k']]['L']>2.2]
        if c:x=max(c,key=lambda t:r['pc'][t['k']]['L']);L=r['pc'][x['k']]['L'];s=max(1.1,min(L-1.1,L*.3));x['gt']=x['gt']+[(s-.55,s+.55,'walk')];O['nohouse']=True
    for x in pa['pc']:
        p=r['pc'][x['k']];L=p['L'];front=p['lab'][0]=='r';gs=[(a,b) for a,b,_ in x['gt']]
        for a,b,kd in x['gt']:
            if kd!='gap' and not(front and n in OPENP):gates.append((p,a,b,kd,x))
        md=ownside(n,p,_S);md=dict(md,f=False,h=None) if front and n in OPENP else md;shared=p['lab'][0]=='p' and p['lab'][1] in _S;mine=not shared or OWN[tuple(sorted((n,p['lab'][1])))]==n;ds=CAT[st['f']]
        iv=cutout([(0,L)],[(a-.12,b+.12) for a,b in gs]+list(x['bl']));ivf=cutout(iv,x['sn']);hd=[]
        for h in x['hg']:
            for a,b in cutout([(max(0,h['s0']),min(L,h['s1']))],[(a-.35,b+.35) for a,b in gs]+[(a-.2,b+.2) for a,b in x['bl']]):
                if b-a>.9:hd.append((a,b,h))
        dep=lambda w:min(1.25,max(.55,w*.72));hd2=[]
        for a,b,h in hd:
            d=dep(h['w']);e=h['e'] if not front else max(h['e'],d/2+.16);bl_=[(a+u-.12,a+v+.12) for u,v in onway(pt(p,a,e),pt(p,b,e),d*.45+.03,WS)];hd2+=[(u,v,h) for u,v in cutout([(a,b)],bl_) if v-u>.8]
        hd=hd2
        for a,b,h in hd:
            if not mine:occ|=W.fill(LineString([pt(p,a,h['e']),pt(p,b,h['e'])]).buffer(dep(h['w'])/2+.15,cap_style=2));continue      # the hedge on the line is planted once
            d=dep(h['w']);e=h['e'] if not front else max(h['e'],d/2+.16);sp={'thuja':0,'privet':1,'beech':2,'laurel':3}[rng.choice(['thuja'] if h['h']>1.95 else ['thuja','privet','laurel'] if h['h']>1.5 else ['privet','beech','laurel'])]
            if ds['f']=='hedge':sp=SPN.index(ds['sp'])
            O['h'].append([sp,min(2.7,h['h']),d,[(*pt(p,a+(b-a)*k/max(1,round((b-a)/1.5)),e),) for k in range(max(1,round((b-a)/1.5))+1)],1]);occ|=W.fill(LineString([pt(p,a,e),pt(p,b,e)]).buffer(d/2+.15,cap_style=2))
        # sides that a tall real hedge closes need no fence beside it
        if not front:ivf=cutout(ivf,[(a+.1,b-.1) for a,b,h in hd if h['h']>1.15 and abs(h['e'])<.8])
        e0=md['e'] if md['f'] else .03;bl_=onway(pt(p,0,e0),pt(p,L,e0),.04+(.13 if ds['f']=='gabion' else 0),WS);cutm+=sum(b-a for a,b in cutout(ivf,cutout([(0,L)],bl_)));ivf=cutout(ivf,bl_+(runsof(p,L,inway(p,e0,0.)) if md['f'] else []))
        if md['h']:
            cov=[(a-.1,b+.1) for a,b,_ in hd]+list(x['hx']);pr=md['h']=='pair'
            if pr:hq=(hash_(*sorted((R[n]['id'],R[p['lab'][1]]['id'])))%997)/997;sp=('thuja' if md['hh']>1.7 else ('privet','beech','laurel','thuja')[int(hq*4)]);d=dict(thuja=.66,privet=.6,beech=.56,laurel=.7)[sp];hh=md['hh']*(1+.08*hq);e=d/2+.09
            else:sp=ds['sp'];d=ds['d'];hh=st['h'];e=d/2+(.14 if front else .05) if sp!='ivy' else .02
            todo=cutout(iv if pr else ivf,cov)
            for sp_,d_,e_ in ((sp,d,e),('ivy',.30,.19)) if pr else ((sp,d,e),):          # beside a way only a narrow green wall fits
                rest=[]
                for a,b in todo:
                    if b-a<.5:continue
                    got=[(u,v) for u,v in cutout([(a,b)],[(a+u-.1,a+v+.1) for u,v in onway(pt(p,a,e_),pt(p,b,e_),d_*.45+.03,WS)]+runsof(p,L,inway(p,e_,d_))) if v-u>=.6];rest+=cutout([(a,b)],got)
                    for u,v in got:k=max(1,round((v-u)/1.5));O['h'].append([SPN.index(sp_),round(hh,2),d_,[pt(p,u+(v-u)*i/k,e_) for i in range(k+1)],0]);occ|=W.fill(LineString([pt(p,u,e_),pt(p,v,e_)]).buffer(d_/2+.12,cap_style=2))
                todo=rest
            if sp=='ivy' and not pr:si=3
            elif not md['f']:continue
        if md['f']:si=0
        elif not(md['h'] and not pr and sp=='ivy'):continue
        sl=ds['s'] if si==0 else 2.6
        for a,b in ivf:
            if b-a<.34:continue
            k=max(1,round((b-a)/sl));P=[pt(p,a+(b-a)*i/k,e0) for i in range(k+1)]
            fl=(1 if min((abs(a-(d+.12)) for _,d in gs),default=9)>.06 else 0)|(2 if min((abs(b-(c-.12)) for c,_ in gs),default=9)>.06 else 0)|(4 if front else 0)
            O['f'].append([si,fl,[(x_,z_,gy(x_,z_)) for x_,z_ in P]]);occ|=W.fill(LineString(P).buffer(.12 if ds['f']!='gabion' else .2,cap_style=2))
    # ---- gates
    fam=CAT[st['g']]['f'];modern=fam in('mat','slat','sheet') or CAT[st['g']].get('flat')
    O['open']=[]
    for p,a,b,kd,x in gates:
        zone=Polygon([pt(p,a,-1.3),pt(p,b,-1.3),pt(p,b,1.3),pt(p,a,1.3)]);hit=[int(i) for i in SPT.query(zone) if LineString(SEENP[int(i)]['e']).intersects(zone)];ge=.03;gst=None
        if hit:
            v=[]
            for i in hit:
                l=LineString(SEENP[i]['e']).intersection(zone);m=l.centroid;v.append((l.length,-((m.x-p['a'][0])*p['o'][0]+(m.y-p['a'][1])*p['o'][1]),SEENP[i]['pat']))
            ge=sum(q[0]*q[1] for q in v)/max(1e-6,sum(q[0] for q in v)) if sum(q[0] for q in v)>.05 else .03;O['open']+=hit;gst=LIKE.get(max(v)[2])
        occ|=W.fill(Polygon([pt(p,a-.15,-.6),pt(p,b+.15,-.6),pt(p,b+.15,1.35 if kd=='walk' else (b-a)/2+.3),pt(p,a-.15,1.35 if kd=='walk' else (b-a)/2+.3)]))
        w=b-a;c=pt(p,(a+b)/2,ge);t=p['t'];y=max(gy(*c),gy(*pt(p,a,ge)),gy(*pt(p,b,ge)));sg=1
        if gst is not None:O['gs']=gst
        lf=lambda q0,q1:not any(hard[i] for i in (W.ij(q0[0]+(q1[0]-q0[0])*u,q0[1]+(q1[1]-q0[1])*u) for u in np.linspace(.2,1,8)) if W.ok(*i)) and not any(LineString([q0,q1]).distance(k_[2])<k_[3]+.02 for k_ in WS)
        def leafline(e,sg,l,an):                                 # as gateWalls in yards.js
            k=math.radians(an);ox,oz=t[1],-t[0];q0=(c[0]+t[0]*e,c[1]+t[1]*e);return q0,(q0[0]+(t[0]*sg*math.cos(k)-ox*math.sin(k))*l,q0[1]+(t[1]*sg*math.cos(k)-oz*math.sin(k))*l)
        def put(q0,q1):
            nonlocal occ
            occ|=W.fill(LineString([q0,q1]).buffer(.16,cap_style=2))
        if kd=='walk':
            side=1 if rng.random()<.5 else -1
            if drv and same(drv['p'],p):side=1 if (a+b)/2>drv['s'] else -1
            best=None
            for an in(rng.randint(74,98),90,105,125,150,172):
                for sd_ in(side,-side):
                    l_=leafline(-w/2 if sd_>0 else w/2,1 if sd_>0 else -1,w-.05,an)
                    if best is None and lf(*l_):best=(sd_,an,l_)
            if best:O['g'].append([0,c[0],c[1],y,t[0],t[1],w,best[0],best[1],0]);put(*best[2])
            else:O['g'].append([3,c[0],c[1],y,t[0],t[1],w,0,0,0]);O['nl']=O.get('nl',0)+1
        else:
            free=lambda u0,u1:u0>.15 and u1<p['L']-.1 and not any(m<u1 and k>u0 for m,k,_ in x['gt'] if (m,k)!=(a,b)) and not any(m<u1 and k>u0 for m,k in x.get('bl',[])) and not onway(pt(p,u0,.2),pt(p,u1,.2),.05,WS)
            slide=[s_ for s_ in((1,-1) if rng.random()<.5 else (-1,1)) if free(*((b+.05,b+w+.3) if s_>0 else (a-w-.3,a-.05)))]
            two=[]
            for e_,sg_ in((-w/2,1),(w/2,-1)):
                for an in(rng.randint(84,97),90,108,125,150,172):
                    l_=leafline(e_,sg_,w/2-.04,an)
                    if lf(*l_):two.append((an,l_));break
            if slide and (modern and rng.random()<.5 or len(two)<2):O['g'].append([2,c[0],c[1],y,t[0],t[1],w,slide[0],0,0]);put(pt(p,b if slide[0]>0 else a-w,.2),pt(p,b+w if slide[0]>0 else a,.2))
            elif len(two)==2:O['g'].append([1,c[0],c[1],y,t[0],t[1],w,0,two[0][0],two[1][0]]);put(*two[0][1]);put(*two[1][1])
            else:O['g'].append([3,c[0],c[1],y,t[0],t[1],w,0,0,0]);O['nl']=O.get('nl',0)+1
    # fences known from the videos that a way crosses
    for k_ in WS:
        if k_[0]!=n:continue
        for i in SPT.query(k_[2].buffer(k_[3])):
            l_=LineString(SEENP[int(i)]['e'])
            if int(i) in O['open'] or l_.distance(k_[2])>=k_[3]-.02:continue
            q_=k_[2].project(l_.interpolate(l_.project(Point(*k_[2].interpolate(k_[2].project(l_.centroid)).coords[0]))));u_,v_=k_[2].interpolate(max(0,q_-.2)),k_[2].interpolate(q_+.2);a_,b_=SEENP[int(i)]['e'];cr=abs((v_.x-u_.x)*(b_[1]-a_[1])-(v_.y-u_.y)*(b_[0]-a_[0]))/(math.dist((u_.x,u_.y),(v_.x,v_.y))*math.dist(a_,b_)+1e-6)
            if l_.intersects(k_[2]) or cr>.55:O['open'].append(int(i))
    O['openw']=[]
    for k_ in WS:
        if k_[0]!=n or k_[1]=='c':continue
        for i in A.WT.query(k_[2].buffer(k_[3])):
            w=A.WL[int(i)]
            if w[1]<0 or w[-2]!='wall' or not .55<w[-1]<2.3:continue
            a_,b_=(w[2],w[3]),(w[4],w[5]);l_=LineString([a_,b_])
            if not .5<l_.length<4.2 or l_.distance(k_[2])>=k_[3]-.02:continue
            q_=k_[2].project(l_.interpolate(l_.project(Point(*k_[2].interpolate(k_[2].project(l_.centroid)).coords[0]))));u_,v_=k_[2].interpolate(max(0,q_-.2)),k_[2].interpolate(q_+.2);cr=abs((v_.x-u_.x)*(b_[1]-a_[1])-(v_.y-u_.y)*(b_[0]-a_[0]))/(math.dist((u_.x,u_.y),(v_.x,v_.y))*l_.length+1e-6)
            if cr>.55 and q_<k_[2].length-1.2:O['openw'].append((w[0],int(w[1]),[a_,b_],w[-1]))
    # ---- sheds
    hs=[b['g'] for b in A.HB if b['g'].distance(g)<.1 and b['g'].representative_point().within(g)] or [r['house']];HU=unary_union(hs)
    for b,p in shp:
        x,z,w,h,a,f=b['rect'];lo,md,hi=[v/100 for v in b['h']];cr,cg,cb=b['rgb'];ar=w*h;mn=min(w,h);lum=(cr+cg+cb)/3;att=p.distance(HU)<.85;nd=dl is not None and LineString(dl).distance(p)<2.4;red=cr-cb>24;blu=cb-cr>6 and lum>120
        if att and hi<3.7 and mn<5:ty=8 if not nd or mn<2.5 else 2
        elif nd and mn>=2.5 and 11<ar<60 and hi<3.6:ty=2 if rng.random()<.55 and ar<42 else 3
        elif ar>32:ty=3 if nd else 5
        elif ar<6.8:ty=rng.choice([4,4,6,0])
        elif blu and b['s']<.35 and rng.random()<.5:ty=7
        else:ty=0 if hi<3.5 or red else 5
        yy=[gy(*c) for c in p.exterior.coords[:4]];fr=None
        for k,(ux,uz) in enumerate(((1,0),(0,1),(-1,0),(0,-1))):           # the side with free ground in front gets the door
            c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a));nx,nz=ux*c_-uz*s_,ux*s_+uz*c_;dd=(w if k%2==0 else h)/2;v=0
            for e in(.5,1.,1.6,2.4):
                i=W.ij(x+nx*(dd+e),z+nz*(dd+e));v+=(W.ok(*i) and not hard[i] and ins[i]>0)
            ln=h if k%2==0 else w;tgt=np.array(HU.centroid.coords[0])-np.array((x,z));v+=.8*dot((nx,nz),tgt/ (np.hypot(*tgt)+.1))+(.5 if ln>=2.4 else 0)
            if ty in(2,3) and dl:tg=np.array(dl[min(len(dl)-1,len(dl)*2//3)])-np.array((x,z));v+=2.2*dot((nx,nz),tg/(np.hypot(*tg)+.1))
            if fr is None or v>fr[0]:fr=(v,k)
        O['s'].append([ty,x,z,w,h,a,min(yy),max(yy),max(1.75,min(lo,2.7 if ty!=5 else 3.4)),max(1.95,min(hi,4.6)),fr[1],[cr,cg,cb],int(b['s']*100),rng.randrange(999)])
    for b in cav:
        x,z,w,h,a,f=b['rect'];ang=(a if w>h else a+90)%360;q_=Occ(W,occ)
        for k_ in range(60):
            e_,h_=.11*k_**.75*(k_>0),k_*2.4;c_=(x+math.cos(h_)*e_,z+math.sin(h_)*e_)
            if ok_(q_,'caravan',c_,math.radians(ang),2,5):O['o'].append([OID['caravan'],c_[0],c_[1],gy(*c_),ang,rng.randrange(999)]);cx_,cz_,l_,m_,y_=spot('caravan',*c_,math.radians(ang),.15);occ|=W.fill(rect(cx_,cz_,l_,m_,math.degrees(y_)));break
    # ---- bins and letter box at the gate or at the house
    oc=Occ(W,occ);bset=['g','p','y']+(['b'] if rng.random()<.66 else [])+(['p'] if rng.random()<.07 else []);rng.shuffle(bset)
    def putbins():
        opt=[0,0,1,2] if rng.random()<.8 else [1,2,0]
        cand=[]
        for p,a,b,kd,x in gates:
            for s_,u0 in((1,b+.45),(-1,a-.45)):
                for e in(.74,1.15):cand.append((0,p,u0,s_,e,x))
        if drv and wk:cand.sort(key=lambda t:-(same(t[1],drv['p'])))
        rng.shuffle(cand) if rng.random()<.4 else 0
        for k,p,u0,s_,e,x in cand[:8]:
            L=len(bset)*.66;c=pt(p,u0+s_*L/2,e);
            if u0+s_*L<.25 or u0+s_*L>p['L']-.25:continue
            if oc.free(c[0],c[1],L+.06,.94,math.atan2(p['t'][1],p['t'][0]),0,3):
                O['b']=[rng.choice([0,0,0,1,2]),c[0],c[1],p['o'][0]*(1 if rng.random()<.3 else -1),p['o'][1],p['t'][0]*s_,p['t'][1]*s_,''.join(bset),rng.randrange(999)];O['b'][3:5]=(p['o'][0],p['o'][1]) if rng.random()<.3 else (-p['o'][0],-p['o'][1]);oc.put(c[0],c[1],L,.72,math.atan2(p['t'][1],p['t'][0]));return True
        return False
    def wallbins():
        E=[]
        for h in hs:
            for a,t,nn,L in edges(h):
                m=a+t*L/2
                near=min([LineString(dl).distance(Point(*m)) if dl else 99,LineString(wk['line']).distance(Point(*m)) if wk else 99]);E.append((near+rng.random()*3,a,t,nn,L))
        for _,a,t,nn,L in sorted(E,key=lambda q:q[0]):
            w=len(bset)*.66
            for s in np.arange(w/2+.3,L-w/2-.2,.4):
                c=a+t*s+nn*.5
                if door and math.dist(c,(door[0],door[1]))<w/2+1.1:continue
                if oc.free(c[0]+nn[0]*.07,c[1]+nn[1]*.07,w+.04,.7,math.atan2(t[1],t[0]),1,5):O['b']=[0,c[0],c[1],nn[0],nn[1],t[0],t[1],''.join(bset),rng.randrange(999)];oc.put(c[0],c[1],w,.72,math.atan2(t[1],t[0]));return True
        return False
    def anybins():                                                       # last choice: beside a way or along the side fence near the street
        L=len(bset)*.66;opt=[]
        for ln,w in((O.get('dl'),O.get('dw',0)),(O.get('wl'),O.get('ww',0))):
            if not ln:continue
            lg=LineString(ln)
            for s in np.arange(.8,lg.length,.4):
                p_=lg.interpolate(s);q_=lg.interpolate(max(0,s-.4));t=np.array((p_.x-q_.x,p_.y-q_.y));t/=np.hypot(*t)+1e-6
                for sd in(1,-1):nn=np.array((-t[1],t[0]))*sd;opt.append((np.array((p_.x,p_.y))+nn*(w/2+.58),t,-nn))
        for p in r['pc']:
            if p['lab'][0]!='r':
                for s in np.arange(L/2+.3,p['L']-L/2-.2,.7):opt.append((np.array(pt(p,s,.74)),np.array(p['t']),-np.array(p['o'])))
        for c,t,nn in opt[:240]:
            if oc.free(c[0],c[1],L+.02,.8,math.atan2(t[1],t[0]),1,3):O['b']=[0,c[0],c[1],nn[0],nn[1],t[0],t[1],''.join(bset),rng.randrange(999)];oc.put(c[0],c[1],L,.72,math.atan2(t[1],t[0]));return True
        return False
    ((putbins() or wallbins()) if rng.random()<.62 else (wallbins() or putbins())) or anybins()
    wg=next((t for t in gates if t[3]=='walk'),gates[0] if gates else None)
    if wg and not O.get('nohouse'):
        p,a,b,kd,x=wg;sd=1 if not(drv and same(drv['p'],p) and drv['s']>(a+b)/2) else -1;u=b+.42 if sd>0 else a-.42
        if u<.2 or u>p['L']-.2:sd=-sd;u=b+.42 if sd>0 else a-.42
        
        def okm(u_):q_=Point(*pt(p,u_,.28));return .2<u_<p['L']-.2 and all(k_[2].distance(q_)>k_[3]+.18 for k_ in WS)
        if not okm(u):
            for u_ in(a-.42,b+.42,a-.8,b+.8,a-1.2,b+1.2):
                if okm(u_) and not any(k-.1<u_<m+.1 for k,m,_ in x['gt']):u=u_;break
        fen=any(f[1]&4 for f in O['f']);cv=not any(k<=u<=m for k,m in x.get('sn',[]));ty=rng.choice([0,1,2,3,4,5]) if fen and cv and CAT[st['f']]['f']!='hedge' else rng.choice([0,3,5]);ty=ty if ty in(1,2,4) or okm(u) else rng.choice([1,2,4]);e=.03 if ty in(1,2,4) else .28;c=pt(p,u,e);O['m']=[ty,c[0],c[1],gy(*c),p['o'][0],p['o'][1],rng.randrange(999),1 if ty in(1,2,4) else 0]
        if e>.1:oc.put(c[0],c[1],.4,.4)
    # ---- number and lamp at the door
    if door:
        d=door;hw=d[4]/2
        def clear(u,y):return all(math.dist((WI[int(i)][0],WI[int(i)][1]),(d[0]-d[3]*u,d[1]+d[2]*u))>WI[int(i)][4]/2+.22 or abs(WI[int(i)][6]+WI[int(i)][5]/2-y)>WI[int(i)][5]/2+.2 for i in WIT.query(Point(d[0],d[1]).buffer(2.4))) and W.top[W.ij(d[0]-d[2]*.5-d[3]*u,d[1]-d[3]*.5+d[2]*u)]>210
        y0=d[6] if d[6] is not None else gy(d[0]+d[2]*.5,d[1]+d[3]*.5)+.1;sides=[s for s in(1,-1) if clear(s*(hw+.36),y0+1.6)];rng.shuffle(sides)
        if sides and not any(HU.distance(Point(*PLA_[int(i)][:2]))<.6 for i in PLT.query(HU.buffer(.6))):O['hn']=[d[0],d[1],d[2],d[3],sides[0]*(hw+.36),y0+1.62,rng.randrange(6)]
        O['la']=[d[0],d[1],d[2],d[3],(-sides[0] if len(sides)>1 else (sides[0] if sides else 0))*(hw+.3),y0+(1.95 if sides else 2.32),rng.randrange(6)] if rng.random()<.8 else None
    # ---- balcony
    bal=[]
    for i in WIT.query(HU.buffer(.6)):
        w=WI[int(i)];p=Point(w[0],w[1])
        if HU.boundary.distance(p)>.5 or not 2.55<w[8]<4.5 or w[4]<.85 or w[5]<.75:continue
        fl=w[6]-.84;gr=w[6]-w[8];bw=max(w[4]+.75,min(3.4,w[4]+rng.uniform(.8,1.9)));bd=rng.uniform(.85,1.3);ok=True
        for u in np.linspace(-bw/2,bw/2,5):
            a,b=W.ij(w[0]-w[2]*.4-w[3]*u,w[1]-w[3]*.4+w[2]*u),W.ij(w[0]+w[2]*(bd*.7)-w[3]*u,w[1]+w[3]*(bd*.7)+w[2]*u)
            if not W.ok(*a) or not W.ok(*b) or W.top[a]/100<w[8]+w[5]+.12 or W.top[b]/100>w[8]-1.0:ok=False;break
        bp_=Polygon([(w[0]+w[2]*e_-w[3]*u_,w[1]+w[3]*e_+w[2]*u_) for u_,e_ in((-bw/2,.1),(bw/2,.1),(bw/2,bd),(-bw/2,bd))])
        if not ok or fl-gr<2.25 or not g.buffer(-.4).contains(bp_) or any(p_.intersects(bp_) for _,p_ in shp):continue
        if ver and door and math.dist((w[0],w[1]),(door[0],door[1]))<ver['hw']+bw/2+.2 and w[2]*door[2]+w[3]*door[3]>.7:continue
        if bd>1.12 and any(k_[2].distance(Point(w[0]+w[2]*bd-w[3]*s*(bw/2-.05),w[1]+w[3]*bd+w[2]*s*(bw/2-.05)))<k_[3]+.1 for s in(-1,1) for k_ in WS):bd=1.08
        bal.append((rng.random()+.5*dot((w[2],w[3]),inw)+.25*min(w[4],2),w,fl,bw,bd))
    if bal and rng.random()<.5:
        _,w,fl,bw,bd=max(bal,key=lambda t:t[0]);O['ba']=[w[0],w[1],w[2],w[3],w[4],w[5],w[6],fl,round(bw,2),round(bd,2),gy(w[0]+w[2]*bd,w[1]+w[3]*bd),rng.randrange(9),rng.randrange(999)]
        for s in(-1,1):oc.put(w[0]+w[2]*bd-w[3]*s*(bw/2-.1),w[1]+w[3]*bd+w[2]*s*(bw/2-.1),.2,.2)
    # ---- terrace
    ter=None;b_=None
    for h in hs[:3]:
        for a,t,nn,L in edges(h):
            for w,d in((4.6,3.3),(3.8,2.9),(3.1,2.5)):
                if L<w*.75:continue
                for s in np.arange(min(w/2,L/2),max(L-w/2,L/2)+.01,.6):
                    c=a+t*s+nn*(d/2+.1);an=math.atan2(t[1],t[0])
                    if not oc.free(c[0]+nn[0]*.07,c[1]+nn[1]*.07,w-.04,d-.2,an,2,5):continue
                    m=W.fill(rect(c[0],c[1],w,d,math.degrees(an)))>0;v=float(W.ev[m].mean())+.4*dot(nn,inw)+.05*w+rng.random()*.1
                    if b_ is None or v>b_[0]:b_=(v,c,t,nn,w,d,an)
    if b_ and rng.random()<.9:
        _,c,t,nn,w,d,an=b_;k=rng.choice([1,1,0,12,12,6,8,10]);col=colour(W,rect(c[0],c[1],w,d,math.degrees(an)));kk,cc=pave(col,rng,False) if col else (k,[rng.choice([168,176,150]),rng.choice([162,150,142]),rng.choice([152,134,130])])
        if k==12:cc=rng.choice([[150,112,78],[128,98,74],[164,132,96],[120,112,102]])
        kk=k if col is None or k==12 else (kk if kk!=11 else 1)
        O['p'].append([kk,cc,d,lines([tuple(c-t*w/2),tuple(c+t*w/2)],d,.035 if kk!=12 else .06,.9)]);ter=(c,t,nn,w,d,an);tc=Occ(W,oc.m);oc.put(c[0],c[1],w,d,an,.15)
    n_=0;used=set()
    def add(k,x,z,yaw):O['o'].append([OID[k],round(float(x),2),round(float(z),2),gy(x,z)+(.04 if ter and rect(ter[0][0],ter[0][1],ter[3],ter[4],math.degrees(ter[5])).contains(Point(x,z)) else 0),int(round(math.degrees(yaw)))%360,rng.randrange(999)]);used.add(k)
    # yaw: direction the thing looks to, counted from east to north
    if ter:
        c,t,nn,w,d,an=ter;big=w>4;ya=math.atan2(nn[1],nn[0]);L1=['dining','lounge','dining','plastic_set','lounge','beer_set'] if big else ['bistro','hollywood','bistro','bench_wood','winebarrel'];rng.shuffle(L1);main=None
        for nm in L1+['bistro','bench_wood','winebarrel']:
            for off,v in((-.5 if big else -.3,0),(-.2,-.1),(.2,0),(.5,0),(0,.25)):
                if main is None and ok_(tc,nm,c+t*off+nn*v,ya,1,5):main=nm;mp=c+t*off+nn*v
        if main:
            t0_=Occ(W,tc.m);add(main,*mp,ya);put_(tc,main,mp,ya,.05);k=rng.random()
            if big and k<.45 and main!='beer_set' and ok_(t0_,'pergola',c,ya,2,1):add('pergola',*c,ya)
            elif k<.8:
                nm='cantilever' if big and rng.random()<.5 else 'parasol'
                for q in (mp,mp+nn*.9,mp-t*1.2,mp+t*1.2,mp+t*1.2+nn*.8):
                    if ok_(t0_,nm,q,ya,3,1,0.,False) and (nm=='parasol' and main in('dining','plastic_set') and q is mp or ok_(tc,nm,q,ya,0,5,0.)):add(nm,*q,ya);put_(tc,nm,q,ya,.02);break
        gk=rng.choice(['gasgrill','kettle','gasgrill','kettle','hose','pots',None]);q=c+t*(w/2-.65)+nn*(-d/2+.5)
        if gk and w>3.4 and ok_(tc,gk,q,ya,1,5):add(gk,*q,ya);put_(tc,gk,q,ya,.03)
        q=c+t*(w/2-.55)+nn*(d/2-.4)
        if rng.random()<.6 and ok_(tc,'pots',q,ya,0,5):add('pots',*q,ya)
    base=math.atan2(*[list(edges(hs[0]))[0][1][i] for i in(1,0)]) if list(edges(hs[0])) else 0.;hc=np.array(HU.centroid.coords[0]);x0,z0,x1,z1=g.bounds
    def garden(names,k,rear,tries=70):
        m=0
        for nm in names:
            if m>=k:break
            if nm in used:continue
            for _ in range(tries):
                x,z=rng.uniform(x0,x1),rng.uniform(z0,z1);i=W.ij(x,z)
                if not W.ok(*i) or not ins[i]:continue
                v=np.array((x,z))-hc;s=dot(v,inw)
                if rear and s<-1.5+rng.random()*3:continue
                if not rear and s>-1.5:continue
                if W.nh[i]>150 and rng.random()<.75:continue
                ya=base+rng.randrange(4)*math.pi/2+(rng.uniform(-.25,.25) if rng.random()<.5 else 0)
                if nm in('bench_wood','bench_iron','hollywood','strandkorb','loungers','playhouse','greenhouse','gazebo'):                 # look to the house or into the garden
                    f=-v/ (np.hypot(*v)+.1);ya=min((base+j*math.pi/2 for j in range(4)),key=lambda t:-(math.cos(t)*f[0]+math.sin(t)*f[1]))+rng.uniform(-.2,.2)
                if ok_(oc,nm,(x,z),ya):add(nm,x,z,ya);put_(oc,nm,(x,z),ya,.2);m+=1;break
        return m
    ar=g.area;L_=ZONE['gard'][:];rng.shuffle(L_)
    if pq:
        for nm in('loungers','shower','parasol'):
            for _ in range(60):
                th=rng.uniform(0,6.28);x=pq['x']+math.cos(th)*(max(pq['w'],pq['d'])/2+1.6);z=pq['z']+math.sin(th)*(max(pq['w'],pq['d'])/2+1.6);ya=math.atan2(pq['z']-z,pq['x']-x)
                if ok_(oc,nm,(x,z),ya) and ok_(oc,nm,(x,z),ya,0,1,0.,False):add(nm,x,z,ya);put_(oc,nm,(x,z),ya,.15);break
    if not O.get('nohouse'):
        garden(L_,int(np.clip(ar/170,2,7)),True);F_=ZONE['front'][:];rng.shuffle(F_);garden(F_,rng.choice([1,1,2,2,3]),False,50)
        WL_=ZONE['wall'][:];rng.shuffle(WL_);m=0;E=[(a,t,nn,L) for h in hs for a,t,nn,L in edges(h)];rng.shuffle(E)
        for nm in WL_:
            if m>=(2 if ar>450 else 1)+(rng.random()<.4):break
            if nm in used and nm!='pots':continue
            u0,u1,v0,v1=FT[nm][:4];w=u1-u0;ok=False
            for a,t,nn,L in E:
                if L<w+.4 or ok:continue
                ss=[.45,L-.45] if nm=='barrel' else list(np.arange(w/2+.3,L-w/2-.2,.5))
                rng.shuffle(ss)
                for s in ss[:6]:
                    ya=math.atan2(nn[1],nn[0]);ud=np.array((-math.sin(ya),math.cos(ya)));c=a+t*s+nn*(.07-v0)-ud*(u0+u1)/2;m_=a+t*s+nn*.4
                    if door and math.dist(m_,(door[0],door[1]))<w/2+1.:continue
                    if any(math.dist(m_,(A.DO[int(i)][0],A.DO[int(i)][1]))<w/2+A.DO[int(i)][4]/2+.35 for i in A.DT.query(Point(*m_).buffer(3)) if A.DO[int(i)][9]<1.8):continue
                    if (lambda q:oc.free(q[0]+nn[0]*.07,q[1]+nn[1]*.07,max(.12,q[2]-.14),q[3],q[4],1,5))(spot(nm,c[0],c[1],ya,.02)):add(nm,*c,ya);put_(oc,nm,c,ya,.05);m+=1;ok=True;break
        if door and rng.random()<.55:
            d=door;u=(d[4]/2+.75)*rng.choice([1,-1]);e=.45 if not(ver and ver['k']=='v') else ver['d']+.5;c=(d[0]+d[2]*e-d[3]*u,d[1]+d[3]*e+d[2]*u)
            if ok_(oc,'pots',c,math.atan2(d[3],d[2]),0,5):add('pots',*c,math.atan2(d[3],d[2]));put_(oc,'pots',c,math.atan2(d[3],d[2]))
        if dl and rng.random()<.3:
            D_=ZONE['drive'][:];rng.shuffle(D_);lg=LineString(dl)
            for nm in D_:
                w,d=OBJ[nm];ok=False
                for _ in range(40):
                    s=rng.uniform(1.5,max(1.6,lg.length));p_=lg.interpolate(s);q_=lg.interpolate(max(0,s-.5));t=np.array((p_.x-q_.x,p_.y-q_.y));t/=np.hypot(*t)+1e-6;sd=rng.choice([1,-1]);nn=np.array((-t[1],t[0]))*sd;c=np.array((p_.x,p_.y))+nn*(drv['w']/2+max(FT[nm][3],-FT[nm][2],FT[nm][1],-FT[nm][0])*(1. if nm in('basket',) else .62)+.2+rng.random()*.5)
                    ya=math.atan2(-nn[1],-nn[0]) if nm=='basket' else math.atan2(-t[1],-t[0]);ok=ok_(oc,nm,c,ya)
                    if ok:add(nm,*c,ya);put_(oc,nm,c,ya);break
                if ok:break
        if wk and rng.random()<.24 and not wk.get('alone'):               # small lamps along the path
            lg=LineString(O['wl']);k=int(lg.length/2.6)
            for i in range(1,k):
                p_=lg.interpolate(i*lg.length/k);q_=lg.interpolate(i*lg.length/k+.2);t=np.array((q_.x-p_.x,q_.y-p_.y));t/=np.hypot(*t)+1e-6;c=np.array((p_.x,p_.y))+np.array((-t[1],t[0]))*(wk['w']/2+.22)*(1 if i%2 else -1);i_=W.ij(*c);(add('lamp',*c,0.) if W.ok(*i_) and not hard[i_] and ins[i_] and not any(k_[2].distance(Point(*c))<k_[3]-.12 for k_ in WS) and all(LineString([v[:2] for v in f_[2]]).distance(Point(*c))>.2 for f_ in O['f']) and all(LineString(h_[3]).distance(Point(*c))>h_[2]/2+.1 for h_ in O['h']) else 0)
        if rng.random()<.3:                                                # satellite dish under the eaves
            for a,t,nn,L in E:
                s=rng.uniform(.4,L-.4);c=a+t*s;i=W.ij(*(c-nn*.5))
                if W.ok(*i) and W.top[i]>300:O['o'].append([OID['dish'],float(c[0]),float(c[1]),gy(*c)+min(W.top[i]/100-.45,4.6),int(math.degrees(math.atan2(nn[1],nn[0])))%360,rng.randrange(999)]);break
    if float(((W.top>220)&(ins>0)).sum()*.04)<18:                          # a building plot without a house: fence, gate and drive only
        O['o']=[];O['b']=[];O['nohouse']=True;ter=None
        for k_ in('m','hn','la','ba','v','st','nd','pl'):O.pop(k_,None)
        pg=None;O['p']=O['p'][:2] if dl is not None else []
    O['ways']=[list(map(tuple,p.exterior.coords)) for w in ways for p in (w.geoms if hasattr(w,'geoms') else [w]) if p.geom_type=='Polygon'];O['ter']=[tuple(v) for v in rect(ter[0][0],ter[0][1],ter[3],ter[4],math.degrees(ter[5])).exterior.coords] if ter else None;O['shp']=[list(p.exterior.coords) for _,p in shp];O['c']=r['cc'];O['cut']=cutm;O['pgv']=list(pg.buffer(.5).exterior.coords) if pg else None
    return O
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='b':
    init()
    with Pool(8,initializer=init) as P:Z=[q for q in P.map(passB,range(len(R)),chunksize=6) if q]
    pickle.dump(Z,open('plan2b.pkl','wb'));c=collections.Counter(list(OBJ)[o[0]] for z in Z for o in z['o'])
    print('plots',len(Z),'fence runs',sum(len(z['f']) for z in Z),'fence m',round(sum(math.dist(f[2][0][:2],f[2][-1][:2]) for z in Z for f in z['f'])),'hedge m',round(sum(math.dist(h[3][0],h[3][-1]) for z in Z for h in z['h'])),'gates',sum(len(z['g']) for z in Z),'sheds',sum(len(z['s']) for z in Z),'balconies',sum('ba' in z for z in Z),'verandas',sum(1 for z in Z if z.get('v') and z['v']['k']=='v'),'terraces',sum(1 for z in Z if z['ter']),'bins',sum(1 for z in Z if z['b']),'letter boxes',sum('m' in z for z in Z),'numbers',sum('hn' in z for z in Z),'pools',sum('pl' in z for z in Z),'fence cut for a way',round(sum(z['cut'] for z in Z),1),'m, sheds dropped',sum(z.get('drop',0) for z in Z),'gates without leaf',sum(z.get('nl',0) for z in Z),'steps',sum('st' in z for z in Z),'old walls opened',[(z['adr'],z['openw']) for z in Z if z.get('openw')])
    print('kinds of things',len(c),'things',sum(c.values()),sorted(c.items(),key=lambda t:t[1]))
