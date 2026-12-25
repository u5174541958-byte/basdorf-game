"""python3 build.py [-a]  -> web/world.bin, web/tex.bin, data/world.pkl (objects for the audit)"""
import sys,time,os,pickle;T0=time.time();ARG=sys.argv[1:]
from sites10 import *
import adapt as AD,streets as SV,plants as PL,trees as TR,cars as CA,export as X
from legacy import SR,RW,ST
sys.path.insert(1,'/home/claude/v08/gen');from town import Town
LAYERS=AD.atlas_layers();W=World();T=road_table();lap=lambda n:print(f'{time.time()-T0:5.0f}s',n,flush=True)
def zone_ok(o,ring):return cv2.pointPolygonTest(np.array(ring,np.float32),(float(o[0]),float(o[1])),False)>0
G={g['n']:g for g in json.load(open(DATA+'groups.json'))}
# ---------- models from pictures of the earlier rounds
CARS=[]
def rec(s,d,a,r,kind=None,paint_=None):
    p=SR.W(s,d);f=math.sin(a)*np.array(SR.u)+math.cos(a)*np.array(SR.n);CARS.append((float(p[0]),float(p[2]),math.atan2(f[0],f[1]),4.4))
SR.car=rec;t=Town('/home/claude/unity07/basdorf-game-unity-0.7/Assets/Resources');cwd=os.getcwd();os.chdir('/home/claude/v08/gen');SR.shop_front(t);SR.dm(t);SR.carpark();SR.street(t)
LAMPS=[];ST.lampg=lambda x,z,h=3.6:LAMPS.append((x,-z));SHR=[]
ST.fontane();ST.spark();ST.station();ST.planter=ST.bench=lambda *a,**k:None;q_=len(ST.BX),len(ST.POLE);HE=ST.square();del ST.BX[q_[0]:],ST.POLE[q_[1]:];SQ=[(66.5,391.8),(72.,382.)];LAMPS[:]=[l for l in LAMPS if not(56<l[0]<80 and 379<l[1]<400)]+[(59.4,392.1),(64.3,393.7),(69.,395.2),(63.5,387.2),(68.2,388.8),(68.1,382.3),(63.2,380.6),(72.8,383.6)];os.chdir(cwd)
def nearest(v,k):return v
sd=lambda x,z:SR.L(np.array([[x,z]],float))[0]
def shop_drop(st,P):
    m=P.mean(0);s,d=sd(m[0],m[2]);fl=np.ptp(P[:,1])<.02 and m[1]<.12
    return fl and SV.F(m[0],m[2])<-.15       # carriageway paint comes from the measured strips
def rewe(W):
    b=[q[:,[0,2]] for q in [p for b in B for p in b['G'] if zone_ok(b['c'],G['rewe']['p'])]]
    W.begin('REWE, dm und Parkplatz','building','LGB LoD2, Nutzerfotos',True,9999,75);base=AD.Base(b,G['rewe']['y'],2.4);AD.take(W,SR.Q,SR.BX,base,shop_drop);AD.colliders(W,SR.WALL,SR.POLE)
rewe(W)
def group_rings(n):return [q[:,[0,2]] for b in B if zone_ok(b['c'],G[n]['p']) for q in b['G']]
def split_q(L,f):
    a,b=[],[]
    for q in L:(a if f(q[1] if isinstance(q[1],np.ndarray) else np.asarray(q[0])[None]) else b).append(q)
    return a,b
cen=lambda P:np.asarray(P,float).reshape(-1,3).mean(0)
q1,qr=split_q(ST.Q,lambda P:cen(P)[2]>200 and cen(P)[0]<-100);b1,br=split_q(ST.BX,lambda P:cen(P)[2]>200 and cen(P)[0]<-100)
W.begin('Bahnhof Basdorf','building','LGB LoD2/bDOM, Nutzerfotos 04.2022',True,9999,75);AD.take(W,q1,b1,AD.Base(group_rings('bahnhof'),G['bahnhof']['y'],1.0))
for X_,a_,b_,t_ in((-178.7,317.5,336.7,1.70),(-172.8,319.9,330.1,1.88)):          # posts under the two long bicycle rails
    for i in range(int((b_-a_)/2.3)+1):z_=a_+.06+(b_-a_-.12)*i/int((b_-a_)/2.3);y_=ground(X_,z_)-.05;W.box((X_,(y_+t_)/2,z_),0,(.05,t_-y_,.05),(150,154,158),GALV,1)
q2,q3=split_q(qr,lambda P:cen(P)[2]>372);b2,b3=split_q(br,lambda P:cen(P)[2]>372)
W.begin('Fontanestrasse Nordzeile und Netto','building','LGB LoD2, Nutzerfotos',True,9999,75);AD.take(W,q2,b2,AD.Base(group_rings('nordzeile'),G['nordzeile']['y'],2.0))
W.begin('Fontanestrasse Suedzeile und Sparkasse','building','LGB LoD2, Nutzerfotos',True,9999,75);AD.take(W,q3,b3,AD.Base(group_rings('suedzeile'),G['suedzeile']['y'],2.0))
W.begin('Vorplaetze','furniture','Nutzerfotos',True);AD.colliders(W,ST.WALL,ST.POLE)
for x,y,z,w,h,tn in ST.PL:W.put('shrub1',x,ground(x,z)+y-h*.9,z,(x*7+z)%6.28,w*1.15,h*1.3,(255,252,230))
for a,b in HE:PL.hedge_run(W,a[[0,2]],b[[0,2]],1.05,.8,'hedge1')
for x,z in [tuple(SV.lane(q,.3)) for q in LAMPS]:W.put('lamp_globe',x,ground(x,z),z,0.);W.cyl(x,z,.08,ground(x,z)-.5,ground(x,z)+3.6)
for k,s0,d0,q in SR.PLANT:
    x,_,z=SR.W(s0,d0);r=random.Random(int(s0*7+d0*3))
    if k=='pot':W.put('shrub4',x,ground(x,z)+.5,z,r.random()*6,.32,.42,(255,255,255))
    elif k=='flower':
        for e in(-.45,0,.45):p=SR.W(s0+e,d0);W.put('shrub1',p[0],ground(p[0],p[2])+q-.12,p[2],r.random()*6,.24,.20,(255,226,214))
    else:
        w,h=q
        for j in range(int(w*h/3.2)):p=SR.W(s0+r.uniform(-.44,.44)*w,d0+r.uniform(-.40,.40)*h);a=r.uniform(.34,.62);W.put(r.choice(['shrub1','shrub2','shrub3']),p[0],ground(p[0],p[2]),p[2],r.random()*6,a,a*.75,(250,250,226))
lap('photo models of earlier rounds')
skip=build_=None
TR.models(W);SV.lamp_models(W);CA.models(W);__import__('person').models(W);skip=__import__('sites10').build(W);lap('new places')
PH=np.zeros((4096,4096),np.uint8)
for o in W.objs:
    if o.kind!='building':continue
    for v in o.tri[0]:
        p=v['p'].reshape(-1,3,3);k=p[...,1].max(1)-ground(p[:,:,0].mean(1),p[:,:,2].mean(1))>1.8
        if k.any():cv2.fillPoly(PH,list(PL.HS.PX(p[k][:,:,[0,2]])),1,8,4)
def covered(rings):
    m=np.zeros((4096,4096),np.uint8);[cv2.fillPoly(m,[PL.HS.PX(np.asarray(q))],1,8,4) for q in rings];return float(PH[m>0].mean()) if m.any() else 0.
PH=cv2.morphologyEx(PH,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));print('photo zones keep generic:',end=' ')
for i,b in enumerate(B):
    c=b['c'];l=sd(*c)
    if i in skip:continue
    zn=any(zone_ok(c,G[n]['p']) for n in('nordzeile','suedzeile','bahnhof')) or -41<l[0]<66 and -33<l[1]<98 and b['fn']!='1010';cv=covered([q[:,[0,2]] for q in b['G']]) if zn else 0.
    if zn and cv<.45:print(b['id'][-9:],c.round().tolist(),round(cv,2),end='; ')
    if zn and cv>=.45:
        W.begin('Umriss '+b['id'][-9:],'collider','LGB LoD2',True)
        for q in b['G']:W.wall(q[:,[0,2]],min(ground(*p) for p in q[:,[0,2]])-.5,np.concatenate(b['R'] or b['W'])[:,1].min()+.0)
        W.st['LoD2 replaced by photo models']+=1;continue
    sp=None
    if min(np.hypot(*(c-q)) for q in SR.NEW)<6:sp=dict(wall=((232,231,226),PLASTER),trim=(94,72,58),win=[9,10,4])
    if np.hypot(*(c-(147,-328)))<7:sp=dict(wall=((214,158,120),PLASTER),win=[0,1,4])
    if np.hypot(*(c-(200.8,-246.9)))<6:sp=dict(wall=((234,233,228),PLASTER))
    if np.hypot(*(c-(177.3,-249.6)))<6:sp=dict(wall=((226,202,160),PLASTER))
    if b['id'].endswith('00000clmT'):                                    # chimney with three flues, seen on the aerial photo
        building(W,i,b,dict(name='Schornstein Heizwerk 00000clmT',wall=((184,180,172),CONC),trim=(120,118,114),over=.05),('windows','plinth'));top=max(p[:,1].max() for p in b['R']);a_=math.radians(-17.6)
        for u in(-1.05,0,1.05):W.box((c[0]*0+367.31+u*math.cos(a_),top+.10,361.22-u*math.sin(a_)),a_,(.70,.36,.70),(58,56,54),MATT,0,'u')
        continue
    building(W,i,b,sp)
lap('LoD2 buildings')
XT=[(j,e) for j,e in enumerate(poi['extra']) if not(e.get('bad') or e['train'])]+[(10000+k,e) for k,e in enumerate(json.load(open(DATA+'osm_only.json')))]
for j,e in XT:
    cx,cz=e['c'];l=sd(cx,-cz)
    if (any(zone_ok((cx,-cz),G[n]['p']) for n in('nordzeile','suedzeile','bahnhof')) or -41<l[0]<66 and -36<l[1]<98) and covered([[(a_,-b_) for a_,b_ in e['p']]])>.3 or -41<l[0]<50 and -33<l[1]<98 or -200<cx<-183 and -300<cz<-240 or -184<cx<-166 and -342<cz<-250 or -160<cx<-128 and -345<cz<-300:continue
    shed(W,j,e)
lap('structures')
# ---------- streets
S,X_,t0=SV.markings(W,T);SV.signals(W,S,X_,t0);SV.lamps(W,T);SV.names(W,T,TOP);SV.covers(W,T);lap('streets')
def railway(W):
    v=World();v.begin('s','rail');[v.box((0,.055,(k-1.5)*.65),0,(2.5,.13,.26),(150,146,138),CONC,0,'u') for k in range(4)];W.models['sleeper']=dict(lod=[np.concatenate(v.o.tri[0])],dist=[95],noshadow=1)
    for g,w,k,n,i in roads(('rail',)):
        q,d,s=rs(smooth(g,2),2.6)
        for k_,(a,b,da,db) in enumerate(zip(q,q[1:],d,d[1:])):
            if k_%24==0:W.begin(f'Gleis {i}-{k_//24}','rail','OpenStreetMap',True,900,120)
            if np.abs(a).max()>610:continue
            ya,yb=ground(*a),ground(*b)
            for s_ in(-1,1):
                na,nb=np.array((da[1],-da[0]))*s_*.7175,np.array((db[1],-db[0]))*s_*.7175
                for o0,o1,y0,y1,c in((-.035,.035,.27,.27,(150,148,146)),(-.035,-.035,.12,.27,(96,72,56)),(.035,.035,.27,.12,(96,72,56))):
                    P=[np.array((a[0]+na[0]*(1+o0/.7175),ya+y0,a[1]+na[1]*(1+o0/.7175))),np.array((b[0]+nb[0]*(1+o0/.7175),yb+y0,b[1]+nb[1]*(1+o0/.7175))),np.array((b[0]+nb[0]*(1+o1/.7175),yb+y1,b[1]+nb[1]*(1+o1/.7175))),np.array((a[0]+na[0]*(1+o1/.7175),ya+y1,a[1]+na[1]*(1+o1/.7175)))];N=Y if o0!=o1 else np.array((na[0],0,na[1]))*(1 if o0>0 else -1);W.poly(outward(P,N),[(0,0)]*4,c,GALV if o0!=o1 else MATT,0,nrm(N))
            m=(a+b)/2;W.put('sleeper',m[0],(ya+yb)/2,m[1],math.atan2(da[0],da[1]))
        W.st['rail m']+=s[-1]
RAILS=[(q,d) for g,w,k,n,i in roads(('rail',)) for q,d,_ in [rs(smooth(g,2),2.)]];RQ=np.concatenate([q for q,_ in RAILS]);RD=np.concatenate([d for _,d in RAILS]);RT_=__import__('scipy.spatial',fromlist=['x']).cKDTree(RQ)
def track_at(W,c,f,L):
    """side shift that puts a train on the mapped track; draws the siding when the map has none"""
    r=np.array((f[1],-f[0]));o=[]
    for t in np.arange(-L/2,L/2+.1,4.):
        p=c+f*t;m=[(abs((RQ[i]-p)@r),(RQ[i]-p)@r) for i in RT_.query_ball_point(p,3.) if abs(RD[i]@f)>.985]
        if m:o.append(min(m)[1])
    n=len(np.arange(-L/2,L/2+.1,4.))
    if len(o)>.6*n and np.ptp(o)<1.3:W.st['trains set on mapped track']+=1;return c+r*float(np.median(o))
    W.st['sidings added']+=1;W.begin('Abstellgleis %.0f %.0f'%(c[0],c[1]),'rail','TrueDOP20, Lage unter dem Zug',False,900,120);k=int((L+6)/2.6)
    for a in range(k):
        p,q=c+f*(-L/2-3+(L+6)*a/k),c+f*(-L/2-3+(L+6)*(a+1)/k);y0,y1=ground(*p),ground(*q)
        for s_ in(-1,1):
            for u0,u1,h0,h1,cc,N in((-.035,.035,.27,.27,(150,148,146),Y),(-.035,-.035,.12,.27,(96,72,56),-np.array((r[0],0,r[1]))),(.035,.035,.27,.12,(96,72,56),np.array((r[0],0,r[1])))):
                A,B_=p+r*(s_*.7175+u0),p+r*(s_*.7175+u1);C,D=q+r*(s_*.7175+u1),q+r*(s_*.7175+u0);W.poly(outward([(A[0],y0+h0,A[1]),(D[0],y1+h0,D[1]),(C[0],y1+h1,C[1]),(B_[0],y0+h1,B_[1])],N),[(0,0)]*4,cc,GALV if h0==h1 else MATT,0,N)
        for u in(.12,.37,.62,.87):m=p+(q-p)*u;W.put('sleeper',m[0],y0+(y1-y0)*u,m[1],math.atan2(f[0],f[1]))
    return c
def train(W,e):
    """parked rolling stock, position and length from the 2026 surface model, generic body"""
    ax=math.radians(e['a']);f=np.array((math.cos(ax),0,-math.sin(ax)));r=np.array((f[2],0,-f[0]));c2=track_at(W,np.array((e['c'][0],-e['c'][1]),float),np.array((f[0],f[2])),e['L']);c=np.array((c2[0],0,c2[1]));n=max(1,round(e['L']/17.5));l=e['L']/n;W.begin('Zug '+str(round(c[0]))+' '+str(round(c[2])),'train','LGB bDOM, Aufbau allgemein',False,9999,60);y=ground(c[0],c[2])+.27
    sec=[(1.30,.42),(1.42,.75),(1.44,1.35),(1.44,2.75),(1.38,3.15),(1.05,3.62),(.45,3.82)];wh=(214,217,219);bl=(36,82,158)
    P=lambda u,x,h:c+f*u+r*x+Y*(y+h)
    for i in range(n):
        a,b=(i*l-e['L']/2)+.28,((i+1)*l-e['L']/2)-.28;y=(ground(*(c+f*(a+2.6))[[0,2]])+ground(*(c+f*(b-2.6))[[0,2]]))/2+.27      # every car on its own bit of track
        for s in(1,-1):
            for (x0,h0),(x1,h1) in zip(sec,sec[1:]):N=r*s*(h1-h0)+Y*(x0-x1);W.poly(outward([P(a,x0*s,h0),P(b,x0*s,h0),P(b,x1*s,h1),P(a,x1*s,h1)],N),[(0,0)]*4,wh if h0>1.2 or h0<.7 else bl,SEMI,0,nrm(N))
            m=int((b-a)/2.1)
            for k in range(m):
                u=a+(b-a)*(k+.5)/m;o=r*s*1.457;dr=k in(int(m*.27),int(m*.73));hh=(.95,2.55) if not dr else (.45,2.75);w=1.45 if not dr else 1.25;q=[P(u-w/2,0,hh[0])+o,P(u+w/2,0,hh[0])+o,P(u+w/2,0,hh[1])+o,P(u-w/2,0,hh[1])+o] if dr else [P(u-w/2,0,1.62)+o,P(u+w/2,0,1.62)+o,P(u+w/2,0,2.62)+o,P(u-w/2,0,2.62)+o];W.poly(outward(q,r*s),[(0,0)]*4,bl if dr else (40,44,48),SEMI if dr else CARGLASS,0,r*s)
                if dr:o=r*s*1.475;q=[P(u-.42,0,1.5)+o,P(u+.42,0,1.5)+o,P(u+.42,0,2.55)+o,P(u-.42,0,2.55)+o];W.poly(outward(q,r*s),[(0,0)]*4,(40,44,48),CARGLASS,0,r*s)
        W.poly(outward([P(a,-.45,3.82),P(b,-.45,3.82),P(b,.45,3.82),P(a,.45,3.82)],Y),[(0,0)]*4,(166,170,172),SEMI,0,Y);W.box(P((a+b)/2,0,3.95),math.atan2(-f[2],f[0]),((b-a)*.35,.28,1.5),(150,154,156),SEMI,0)
        for u,s in((a,-1),(b,1)):
            ring=[P(u,x,h) for x,h in sec]+[P(u,-x,h) for x,h in sec[::-1]];W.poly(outward(ring,f*s),[(0,0)]*len(ring),wh if (i==0 and s<0) or (i==n-1 and s>0) else (60,62,66),SEMI,0,f*s)
            if (i==0 and s<0) or (i==n-1 and s>0):
                o=f*s*.012;W.poly(outward([P(u,-1.15,1.75)+o,P(u,1.15,1.75)+o,P(u,.98,2.95)+o,P(u,-.98,2.95)+o],f*s),[(0,0)]*4,(20,22,24),CARGLASS,0,f*s);[W.box(P(u,q,1.15)+o,math.atan2(-r[2],r[0]),(.30,.16,.04),(236,236,226),SEMI,0) for q in(-.95,.95)]
        for u in(a+2.6,b-2.6):
            W.box(P(u,0,.32),math.atan2(-f[2],f[0]),(2.9,.36,2.),(46,48,50),DARK,0)
            for q in(-.95,.95):
                for s in(1,-1):W.tube(P(u+q,s*.62,.40),P(u+q,s*.80,.40),.42,.42,(74,70,68),GALV,10,0,True)
        W.box(P((a+b)/2,0,.38),math.atan2(-f[2],f[0]),((b-a)*.45,.5,2.2),(58,60,62),DARK,0);W.box(P((a+b)/2,0,.46),math.atan2(-f[2],f[0]),(b-a-.04,.10,2.58),(40,42,44),DARK,0)
    q=[c+f*u*e['L']/2+r*v*1.5 for u,v in((-1,-1),(1,-1),(1,1),(-1,1))];W.wall([p[[0,2]] for p in q],y-.6,y+3.8);W.st['trains']+=1
railway(W)
for e in poi['extra']:
    if e['train'] and not e.get('bad') or -272<e['c'][0]<-168 and e['L']/e['W']>6 and not e.get('bad'):train(W,e)
lap('railway')
# ---------- furniture from OpenStreetMap, business names, house numbers
RW.J['poi']=[p for p in RW.J['poi'] if p['t'].get('highway')!='traffic_signals'];RW.Q.clear();RW.BX.clear();RW.WALL.clear();RW.POLE.clear()
D_=dict(C=lambda x,z:max(0,SV.F(x,z)),B=lambda x,z:PL.fz(PL.dB,x,z,.3),F=lambda x,z:9.,R=lambda x,z:PL.fz(PL.dR,x,z,.3),K=lambda x,z:9.,H=lambda x,z:9.,V=lambda x,z:max(0.,-float(PL.T1[int(np.clip((E_-z)/.6,0,2047)),int(np.clip((x+E_)/.6,0,2047)),:2].max())*2.5))
at_=lambda k,x,z:D_[k](x,z)
def near(x,z,mx=4.5):
    q=kerbside((x,z),.6)
    return tuple(q) if np.hypot(q[0]-x,q[1]-z)<mx and PL.fz(PL.dB,q[0],q[1],.3)>.25 else None
W.begin('Hydranten','marking','OpenStreetMap',True,120);RW.furniture(at_,'C','B','F',None,lambda x,z,q,key,a=0:SV.disc(W,(x,z),q,key),near);n=len(RW.BX);W.begin('Strassenmoebel','furniture','OpenStreetMap',True,260,70);AD.take(W,RW.Q,RW.BX,AD.Base());AD.colliders(W,RW.WALL,RW.POLE);RW.Q.clear();RW.BX.clear();RW.WALL.clear();RW.POLE.clear()
bw=[(float(np.concatenate(b['R'])[:,1].min()-ground(*b['c'])) if b['R'] else 3.,q[:,[0,2]].astype(np.float32)) for b in B for q in b['G'] if np.abs(b['c']).max()<560];rf=lambda o:float(min(max(0,SV.F(*o)),40));RW.signs(bw,rf);W.begin('Firmenschilder','sign','Namen: OpenStreetMap; Gestaltung neutral',True,300,120);AD.take(W,RW.Q,RW.BX,AD.Base());RW.Q.clear();RW.BX.clear();RW.numbers(bw,rf);W.begin('Hausnummern','sign','OpenStreetMap',True,70);AD.take(W,RW.Q,RW.BX,AD.Base(),cls=1);RW.Q.clear();RW.BX.clear();lap('furniture and names')
RW.stadium();Q=[q for q in RW.Q if not(q[4]==0xa35a4a)];BX_=list(RW.BX)
for w in RW.J['way']:
    if w['t'].get('leisure')!='swimming_pool':continue
    p=np.array([RW.U(q) for q in w['p']],np.float32);c_=lambda q:cen(q[1]) if isinstance(q[1],np.ndarray) else np.asarray(q[0],float)
    if max(abs(p.mean(0)))>505:continue
    yy=max(ground(*v) for v in p);inn=lambda v:cv2.pointPolygonTest(p,(float(v[0]),float(v[2])),True)>-.7;q1_=[q for q in Q if inn(cen(q[1]))];b1_=[b for b in BX_ if inn(b[0])];Q=[q for q in Q if not inn(cen(q[1]))];BX_=[b for b in BX_ if not inn(b[0])];W.begin('Pool %.0f %.0f'%tuple(p.mean(0)),'furniture','OpenStreetMap',True,300);AD.take(W,q1_,b1_,AD.Base([p],yy,1.2))
    p_=[p[i] for i in range(len(p)) if np.hypot(*(p[i]-p[i-1]))>.1];ds=[nrm(p_[(i+1)%len(p_)]-p_[i]) for i in range(len(p_))]
    for i,a_ in enumerate(p_):                 # rim down to the lower ground; a side is longer only where it turns a corner
        b_=p_[(i+1)%len(p_)];l_=float(np.hypot(*(b_-a_)));d_=ds[i];e0,e1=[.165*min(1.,math.tan(math.acos(max(-1.,min(1.,float(d_@q))))/2)) for q in(ds[i-1],ds[(i+1)%len(p_)])];h_=yy+.18-min(ground(*a_),ground(*b_))+.25;m_=(a_-d_*e0+b_+d_*e1)/2
        W.box((m_[0],yy+.18-h_/2,m_[1]),math.atan2(-d_[1],d_[0]),(l_+e0+e1,h_,.33),(196,192,182),CONC,0,'tu')
W.begin('Sportplatz','furniture','OpenStreetMap, TrueDOP20',True,500,160);AD.take(W,Q,BX_,AD.Base());AD.colliders(W,RW.WALL,RW.POLE)
# ---------- parked cars at stalls that were occupied on the photo
for x,z,a,L,c in RW.stalls():CARS.append((x,z,math.atan2(math.cos(a),-math.sin(a)),L))
for x,z,a in((-155.6,274.2,1.45),(-155.4,268.4,1.45),(-155.9,281.0,1.45),(-166.4,302.6,0.),(-165.8,288.0,0.),(-165.2,270.4,0.05),(-56.6,317.5,1.35),(-55.6,314.6,1.35),(-54.4,309.2,1.35),(-53.9,306.8,1.35),(-53.3,304.2,1.35)):CARS.append((x,z,a,4.4))
CARS.append((-165.4,276.8,0.03,5.4))
for j in VEHICLES:                                                        # vans and campers that the surface model showed as small boxes
    if j==559:continue
    e=poi['extra'][j];r=cv2.minAreaRect((np.array(e['p'],float)*[1,-1]).astype(np.float32));q=cv2.boxPoints(r);d=max((q[1]-q[0],q[2]-q[1]),key=lambda v:np.hypot(*v));CARS.append((float(r[0][0]),float(r[0][1]),math.atan2(float(d[0]),float(d[1])),5.4))
__import__('solar').place(W);lap('solar')
W.begin('Parkende Autos','cars','Belegung: TrueDOP20 2026-05-01; Typen allgemein',True);occ=np.zeros((4096,4096),np.uint8);n=0;PC=[*TROLLEY]                      # the two trolley shelters stand on parking spaces
for x,z,a,L in CARS:
    if math.hypot(x-218.4,z+335.1)<6.5 or any(math.hypot(x-u,z-v)<1.9 for u,v in PC):continue
    r=random.Random(int(x*7+z*3));k='van' if L>5.2 else r.choices(['hatch','estate','suv','sedan','small','van'],[34,20,22,9,11,4])[0];PC.append((x,z));f=np.array((math.sin(a),math.cos(a)));y=ground(x,z);W.put('car_'+k,x,y,z,a+(math.pi if r.random()<.35 else 0),1.,1.,r.choice(CA.COL));t_=CA.T[k];W.cbox((x,y+.75,z),a,(t_['W'],1.5,t_['L']));q=np.array([(x,z)+f*u*2.6+np.array((f[1],-f[0]))*v*1.2 for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]);cv2.fillPoly(occ,[HS_PX(q)] if 0 else [PL.HS.PX(q)],1,8,4);n+=1
W.st['parked cars']=n;lap('cars')
# ---------- plants; nothing may stand on cars, masts or the forecourts
for s in W.objs:
    for c in s.col:
        if c[0]=='cyl' and s.kind in('signal','lamps'):cv2.circle(occ,tuple(int(v)>>4 for v in PL.HS.PX((c[1],c[2]))),4,1,-1)
for r in([(-160,344),(-148,345),(-145,313),(-160,309)],[(-184,345),(-164,345),(-164,313),(-184,313)],[(-160,309),(-147,309),(-149,286),(-160,286)]):cv2.fillPoly(occ,[PL.HS.PX(np.array(r))],1,8,4)
lot=[SR.W(*q)[[0,2]] for q in SR.LOT];cv2.fillPoly(occ,[PL.HS.PX(np.array(lot))],1,8,4)
O,HH=PL.place(W,occ)
for x,z,h in((-153.6,246.4,4.6),(-151.6,244.9,5.6),(-153.8,239.,5.2)):W.put('spruce2',x,ground(x,z),z,x%6,h/9*1.25,h/9,(196,226,238));W.cyl(x,z,.12,ground(x,z)-.5,ground(x,z)+2)
for n_ in list(W.inst):        # the four small standard trees of the Netto square are set by hand
    if n_[:3] in('fru','lin','map','oak','hor','bir','shr'):W.inst[n_]=[i for i in W.inst[n_] if i[5]<=.41 and n_=='maple1' and i[4]<.43 or min(math.hypot(i[0]-x,i[2]-z) for x,z in((61.9,392.6),(66.4,394.3),(65.5,380.9),(71.1,382.6)))>2.4 or i[1]>ground(i[0],i[2])+.4]
x,z=-172.3,331.5;W.put('spruce1',x,ground(x,z),z,1.,.62,.72,(214,232,236));lap('plants')
# ---------- fences on residential plot lines towards the street (cadastre); type assumed
hd=np.full((2048,2048),255,np.uint8);[cv2.line(hd,(int((a[0]+E_)/.6),int((E_-a[1])/.6)),(int((b[0]+E_)/.6),int((E_-b[1])/.6)),0,1) for a,b in HH];dh=cv2.distanceTransform(hd,cv2.DIST_L2,5)*.6;D_['H']=lambda x,z:PL.fz(dh,x,z,.6);D_['K']=lambda x,z:0. if PL.fz(occ,x,z,.3) else 9.
FL=RW.fences(at_,'C','B','H','F','R','K','V');run=None;KD=dict(mesh=('mat',1.2,(38,74,58)),picket=('picket',1.1,(110,84,60)),jaeger=('jaeger',1.0,(96,70,48)));ck=[]
def flush(r):
    if not r:return
    a,b,k=r
    if any(zone_ok(a,p) for p in([(-160,350),(-20,350),(-20,215),(-160,215)],)):return
    n,h,c=KD[k];c2=(52,58,62) if n=='mat' and int(abs(a[0])+abs(a[1]))%2 else c;W.begin('Zaun '+str(round(a[0]))+' '+str(round(a[1])),'fence','Lage: ALKIS; Bauart angenommen',False,230,60);AD.fence_run(W,a,b,'matA' if c2!=c else n,h,2.4,c2)
for a,b,k in FL:
    if run and run[2]==k and np.hypot(a[0]-run[1][0],a[1]-run[1][1])<.05 and np.cross(np.append(np.subtract(run[1],run[0]),0),np.append(np.subtract(b,a),0))[2]/(np.hypot(*np.subtract(run[1],run[0]))*np.hypot(*np.subtract(b,a))+1e-9)<.03:run=(run[0],b,k)
    else:flush(run);run=(a,b,k)
flush(run);lap('fences')
W.models['wheel']['n0']=0
print({k:round(v,1) for k,v in W.st.items()})
# ---------- sky visibility, export
if '-a' in ARG or not os.path.exists(DATA+'ao.npy'):
    from ground import C_
    g=cv2.resize(hm(),(2048,2048),interpolation=cv2.INTER_AREA);top=cv2.resize(np.where(TOP>-90,TOP,-50).astype(np.float32),(2048,2048),interpolation=cv2.INTER_AREA)
    for x,z,r,m in [(i[0],i[2],.33*i[4]*TR.SIZEM[n][1]*3,i[1]+i[5]*TR.SIZEM[n][0]*.62) for n in TR.SIZEM for i in W.inst[n]]:   # crowns count half
        j=(int((x+E_)/.6),int((E_-z)/.6));q=np.zeros_like(top) if 0 else None;y,x_=j[1],j[0];k=max(1,int(r/.6*.55));s=top[max(0,y-k):y+k+1,max(0,x_-k):x_+k+1];np.maximum(s,g[max(0,y-k):y+k+1,max(0,x_-k):x_+k+1]+(m-ground(x,z))*.42,out=s)
    top=np.maximum(top,g);o=np.zeros_like(g);C_.sky(np.ascontiguousarray(g),np.ascontiguousarray(top.astype(np.float32)),2048,.6,o);inside=cv2.resize((TOP>-90).astype(np.uint8),(2048,2048),interpolation=0)>0;q=o.copy();w=(~inside).astype(np.float32);b=cv2.GaussianBlur(o*w,(0,0),2)/np.maximum(cv2.GaussianBlur(w,(0,0),2),1e-3);q[inside]=b[inside];np.save(DATA+'ao.npy',cv2.GaussianBlur(q,(0,0),.8));lap('sky visibility')
AO=np.load(DATA+'ao.npy');np.save(DATA+'T2.npy',np.dstack([np.load(DATA+'T2a.npy'),np.clip(AO*255,0,255).astype(np.uint8)]))
import split;split.run(W);lap('split into objects')
import finish;finish.run(W);lap('finishing pass')
# wall shading: sky visibility in front of the surface, fading out with height
for o in W.objs:
    for k in range(4):
        if not o.tri[k]:continue
        v=np.concatenate(o.tri[k]);o.tri[k]=[v]
        if k==2:continue
        p=v['p'];f=samp_(AO.astype(np.float32),p[:,0]+v['n'][:,0]*.9,p[:,2]+v['n'][:,2]*.9,.6);h=np.clip((p[:,1]-ground(p[:,0],p[:,2]))/4.5,0,1);a=np.where(v['n'][:,1]>.3,.5+.5*f,f*(1-h)+h*(.55+.45*f));a=np.where(v['n'][:,1]<-.5,a*.72,a);m=v['m']!=76;v['c'][m,3]=np.clip(a[m]*255,40,255).astype(np.uint8)
lap('shading');meta=dict(start=[216.66,-337.83,-17.82],car=[218.4,-335.1,-103.247],build='0.9.5',streets=SV.labels())
J=X.export(W,ROOT+'web/world.bin',meta);im=lambda n:cv2.cvtColor(cv2.imread(ROOT+f'tex/{n}.png',-1),cv2.COLOR_BGRA2RGBA)
if '-t' in ARG or not os.path.exists(ROOT+'web/tex.bin'):X.tex_pack(ROOT+'web/tex.bin',[im('x0'),*LAYERS,im('x6')],[im('leaf'),cv2.cvtColor(cv2.imread(ROOT+'tex/leafn.png'),cv2.COLOR_BGR2RGB)])
pickle.dump([(o.name,o.kind,o.src,o.ok,o.col,[np.concatenate(t) if t else None for t in o.tri]) for o in W.objs],open(DATA+'world.pkl','wb'));pickle.dump(dict(W.inst),open(DATA+'inst.pkl','wb'));lap('done')
