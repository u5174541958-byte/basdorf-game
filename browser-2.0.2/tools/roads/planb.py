# second part: street names, stops, level crossings, islands, posts and rails, cabinets, hydrants, covers and other small things
from plan import *
import plan as PA
U=NEWU=[]
# ======== street names where none stand yet
OLDN="Ahornstraße Akazienstraße Am_Amselsang Am_Drosselschlag Am_Hagen Am_Markt Am_Parkplatz Am_Waldschlößchen Am_hohen_Graben An_der_Wildbahn Anemonenweg Bahnstraße Birkenstraße Blumenstraße Buchenstraße Dahlienweg Dimitroffstraße Erich-Weinert-Straße Erlenstraße Fingerhutsteig Fliederstraße Fontanestraße Fuchsienstraße Georges-Brassens-Platz Goethestraße Heinrich-Heine-Ring Hortensienstraße Im_Grund Im_Porst Karl-Marx-Platz Kleiststraße Lindengrund Lärchenweg Löwenzahnring Mühlenbecker_Damm Nelkenstraße Prenzlauer_Straße Primelstraße Puschkinweg Rautensteig Rosengarten Rosenstraße Rüsternstraße Schillerstraße Summter_Straße Tannenstraße Tulpenstraße Wacholderweg Waldheimstraße Weidengasse Wildrosenweg Zedernweg Zinnienweg".replace('_',' ').split(' ')
OLDN=[n.replace('_',' ') for n in "Ahornstraße Akazienstraße Am_Amselsang Am_Drosselschlag Am_Hagen Am_Markt Am_Parkplatz Am_Waldschlößchen Am_hohen_Graben An_der_Wildbahn Anemonenweg Bahnstraße Birkenstraße Blumenstraße Buchenstraße Dahlienweg Dimitroffstraße Erich-Weinert-Straße Erlenstraße Fingerhutsteig Fliederstraße Fontanestraße Fuchsienstraße Georges-Brassens-Platz Goethestraße Heinrich-Heine-Ring Hortensienstraße Im_Grund Im_Porst Karl-Marx-Platz Kleiststraße Lindengrund Lärchenweg Löwenzahnring Mühlenbecker_Damm Nelkenstraße Prenzlauer_Straße Primelstraße Puschkinweg Rautensteig Rosengarten Rosenstraße Rüsternstraße Schillerstraße Summter_Straße Tannenstraße Tulpenstraße Wacholderweg Waldheimstraße Weidengasse Wildrosenweg Zedernweg Zinnienweg".split()]
EX=[]
for x,z,v,u,nx,nz in OS:
    if v<900:
        i=int(v//64)*4+int(u//512)
        if i<len(OLDN):EX.append((x,z,OLDN[i]))
DI=json.load(open('/home/claude/w203/browser-2.0.2/dist/districts.json'))
for l in DI.values():
    for r in l:
        if r[0]=='street':[EX.append((r[1],r[3],n)) for n in r[4]]
print('existing plates',len(EX));NM=collections.Counter();skip=0
for j in J:
    A=[a for a in j['A'] if a['name']];S=[]
    for a in A:
        if a['name'] not in S:S.append(a['name'])
    if len(S)<2:continue
    p=j['p'];near={n for x,z,n in EX if math.hypot(x-p[0],z-p[1])<19}
    if set(S)&near and len(set(S)-near)==0:skip+=1;continue
    best=None
    for i,a in enumerate(A):
        b=A[(i+1)%len(A)]
        if a['name']==b['name']:continue
        g=(b['ang']-a['ang'])%360
        if g>175 or g<20:continue
        ea=edge(p+a['dir']*7,a['dir'],1);eb=edge(p+b['dir']*7,b['dir'],-1);na=right(a['dir']);nb=-right(b['dir'])
        try:
            M=np.array([a['dir'],-b['dir']]).T;s,t=np.linalg.solve(M,nb*(eb+.9)-na*(ea+.9))
        except Exception:continue
        if not(0<s<25 and 0<t<25):continue
        c=p+a['dir']*s+na*(ea+.9);bis=c-p;bis=bis/np.hypot(*bis);q=spot(c,right(bis),bis,along=(0,.6,-.6,1.2,-1.2,2,-2,3,-3),off=(0,.5,1.,1.6,2.4,-.4),c=.35,edge=.5)
        if q is None:continue
        cost=math.hypot(*(q-c))+(kind(*q)==3)*.8+(sd(*q)>-.4)*3
        if best is None or cost<best[0]:best=(cost,q,a,b)
    if best is None:MISS.append(('Strassenname '+'/'.join(S),tuple(p.round(1))));continue
    _,q,a,b=best;l=[[a['name'],round((a['ang'])%180,1)]]
    if b['name'] not in near or a['name'] not in near:l.append([b['name'],round(b['ang']%180,1)])
    l=[v for v in l if v[0] not in near] or l;add('nm',q,0,l,rad=.05);[NM.update([v[0]]) for v in l]
print('new name posts',LOG['nm'],'names',len(NM),'junctions with plates',skip)
# ======== bus stops
def stop_(t,o,side,code,bays,sh_t,post_t,plan_t=None):pass
dk=L1.dir(2235);add('sh',L1.at(2229.6,-8.),yaw(right(dk)),3,'H2',rad=2.);add('hs',L1.at(2225.,-4.6),yaw(dk),'H2',rad=.06);add('wb',L1.at(2234.2,-7.4),yaw(right(dk)),0,rad=.25)
add('sh',L1.at(2231.4,6.05),yaw(-right(dk)),3,'H2',rad=2.);add('hs',L1.at(2236.6,4.75),yaw(-dk),'H2',rad=.06);add('wb',L1.at(2227.6,6.),yaw(-right(dk)),0,rad=.25)
if 1:
    d=L1.dir(866);q=spot(L1.at(866.,-10.2),d,-right(d),along=(0,2,-2,4,-4,6),off=(0,-1.,1.,2.),c=1.3,edge=1.5);print('shelter west',q)
    if q is not None:add('sh',q,yaw(right(d)),3,'H1',rad=2.)
    d=L1.dir(909);q=spot(L1.at(909.6,6.9),d,right(d),along=(0,2,-2,4,-4),off=(0,.5,-.5,1.),c=1.2,edge=1.4);print('shelter east',q)
    if q is not None:add('sh',q,yaw(-right(d)),3,'H1',rad=2.)
ds=vec(-10.);add('sh',(330.43,304.16),yaw(-right(vec(-10.4))),3,'H3',rad=2.);add('hs',(329.1,298.6),169.,'H3',rad=.06);add('wb',(331.4,300.2),260.,0,rad=.25)
# ======== level crossings: signals 7/8 north and south at the main road, 9/10 at Muehlenbecker Damm
def BU(q,a,g,cross=1):add('bs',q,a,g,cross,rad=.1)
def BM(q,a,l):add('bm',q,a,l,rad=.35)
db=yaw(L1.dir(1356));B=L1.at
BU(B(1349.8,4.55),db+180,7);BU(B(1343.6,-4.7),db+180,7);BU(B(1362.1,-4.6),db,7);BU(B(1369.2,4.5),db,7)
BM(B(1354.3,4.7),db-90,4.6);BM(B(1346.2,-4.6),db+90,4.2);BM(B(1357.6,-4.6),db+90,4.6);BM(B(1366.4,4.6),db-90,4.2);BM(B(1345.2,-7.4),db+90,2.3);BM(B(1353.4,-8.3),db+90,2.3);BM(B(1358.4,7.9),db-90,2.3);BM(B(1369.4,8.2),db-90,2.3)
for (t,o),(t2,o2) in(((1350.4,-9.1),(1354.6,-9.3)),((1342.,-8.6),(1345.4,-8.6)),((1357.,9.1),(1360.4,9.3)),((1366.6,9.3),(1370.4,9.3)),((1351.,5.2),(1353.6,5.2)),((1358.4,-5.1),(1361.4,-5.1))):
    a,b=B(t,o),B(t2,o2);add('ra',a,yaw(b-a),round(float(np.hypot(*(b-a))),2),1,rad=.0)
def MBW(p,look):return np.array(p,float)
mw=vec(225);me=vec(62)            # direction of travel towards the crossing seen from outside
BU((-209.6,480.2),yaw(-vec(33)),9,1) if 0 else None
BU((-207.4,461.4),200.,9);BU((-212.6,479.6),212.,9);BU((-187.6,482.6),62.,9);BU((-188.2,492.2),66.,9)
BM((-207.2,465.4),287.,4.6);BM((-209.,481.9),130.,4.2);BM((-190.9,481.2),330.,4.4);BM((-190.6,492.4),152.,4.4)
# ======== traffic islands: outline in (t,o), signs at both ends
def strips(F,poly,st):
    """polygon in the frame (t,o) as cross strips [left x,z, right x,z] that follow the ground"""
    P=Polygon(poly);a,_,b,_=P.bounds;R=[];n=max(2,int(math.ceil((b-a)/st)))
    for i in range(n+1):
        t=min(max(a+(b-a)*i/n,a+.02),b-.02);g=P.intersection(LineString([(t,-20),(t,20)]));lo,hi=g.bounds[1],g.bounds[3];R.append([round(float(v),2) for v in (*F.at(t,lo),*F.at(t,hi))])
    return R
add('is',L1.at(2190.,1.),0,strips(L1,((2178.6,.35),(2201.6,.35),(2201.4,.9),(2198.5,1.6),(2195.6,2.),(2192.9,2.72),(2187.7,2.78),(2184.6,2.7),(2181.5,2.2),(2179.2,1.4)),1.),[strips(L1,q,.6) for q in(((2184.7,.5),(2187.8,.5),(2187.8,2.55),(2185.6,2.35),(2184.8,1.5)),((2192.6,.5),(2195.7,.5),(2195.6,1.5),(2194.8,2.2),(2192.6,2.5)))],[[*[round(float(v),2) for v in L1.at(2185.4,.95)],round(yaw(-L1.dir(2185)),1)],[*[round(float(v),2) for v in L1.at(2195.,.95)],round(yaw(L1.dir(2195)),1)]],rad=0.)
de=DW.dir(1563)
add('is',DW.at(1562.,0),0,strips(DW,((1556.8,-.2),(1557.6,-.75),(1560.,-.85),(1564.,-.85),(1566.4,-.75),(1567.2,-.2),(1566.4,.4),(1564.,.5),(1560.,.5),(1557.6,.4)),1.),[strips(DW,q,.6) for q in(((1557.2,-.2),(1557.9,-.62),(1560.4,-.7),(1560.4,.35),(1557.9,.28)),((1563.6,-.7),(1566.1,-.62),(1566.8,-.2),(1566.1,.28),(1563.6,.35)))],[[*[round(float(v),2) for v in DW.at(1558.6,-.18)],round(yaw(-de),1)],[*[round(float(v),2) for v in DW.at(1565.4,-.18)],round(yaw(de),1)]],rad=0.)
# ======== timber posts with rails, bollards, chains
def rails(F,t0,t1,o,step,kindn,side=1):
    n=max(1,round((t1-t0)/step));run=[]
    for i in range(n+1):
        t=t0+(t1-t0)*i/n;q=F.at(t,o)
        good=sd(*q)<-.25 and clear(*q)>.3 and not onway(*q,.5)
        if good:run.append(q)
        if (not good or i==n) and run:
            if len(run)>1:add('tr',run[0],0,[[round(float(v),2) for v in q] for q in run],kindn,rad=.1);[NEW.append((*map(float,q),.12)) for q in run[1:]]
            run=[]
rails(L1,2107.6,2132.9,5.25,2.75,0);rails(L1,2141.,2157.,5.6,2.75,0)
rails(DW,569.,590.,-4.3,2.4,0);rails(DW,592.8,650.,-4.7,2.4,0);rails(DW,600.,655.,4.7,2.4,0);rails(DW,508.,566.,4.2,2.4,0)
def bol(P,k):
    for p in P:
        if ok(*p,.22,.2):add('bo',p,0,k,rad=.1)
bol([L1.at(391.+i*1.35,10.9+i*.0) for i in range(0,1)],2)
fl=next(a for j in J for a in j['A'] if a['name']=='Fliederstraße' and any(b['name']=='Prenzlauer Straße' for b in j['A']))
for i in range(12):
    p,d,n=beside(fl,12.+i*1.45,-1,.75);bol([p],0)
bn=[w_ for w_ in WY.values() if w_.name=='Bahnstraße'];Bp=np.concatenate([w_.P for w_ in bn])
c=[]
for z in np.arange(176.,231.,3.4):
    i=int(np.argmin(np.abs(Bp[:,1]-z)));x=Bp[i,0]
    for e in np.arange(1.,6,.1):
        if sd(x-e,z)<0:break
    p=(x-e-.7,z)
    if ok(*p,.25,.3):c.append(p)
    elif len(c)>1:add('ch',c[0],0,[[round(float(v),2) for v in q] for q in c],rad=.08);[NEW.append((*map(float,q),.1)) for q in c];c=[]
if len(c)>1:add('ch',c[0],0,[[round(float(v),2) for v in q] for q in c],rad=.08);[NEW.append((*map(float,q),.1)) for q in c]
bol([(9.5,1443.),(12.8,1444.4),(16.1,1445.6),(19.4,1446.8),(22.6,1448.),(25.9,1449.1)],1);bol([(104.2,108.6)],3);bol([(333.8,-473.6)],3)
bol([DW.at(549.+i*4.6,-3.9) for i in range(5)],1)
for p,a in(((226.3,218.6),72.),((-189.4,-503.6),95.),((-173.,-501.9),95.)):add('cy',p,a,rad=.0)
for p,a,l in(((184.4,-342.5),350.,3.4),((263.1,-270.9),348.,3.4)):
    if clear(*p)>.5:add('lg',p,a,l,rad=.2)
# ======== furniture of OpenStreetMap that the game does not have yet
def osmp(k,v):return [(p,t) for i,(p,t) in N.items() if inn(p) and t.get(k)==v and abs(p[0]-500)<1010 and abs(p[1]-500)<1010]
def face(p):
    b=min((math.hypot(*(w_.P-np.array(p)).T[:, i]) if 0 else float(np.hypot(*(w_.P-np.array(p)).T).min()),k) for k,w_ in WY.items() for i in(0,));w_=WY[b[1]];i=int(np.hypot(*(w_.P-np.array(p)).T).argmin());return yaw(w_.P[i]-np.array(p))
got=collections.Counter()
for k,v,kn,r in(('amenity','bench','be',.55),('amenity','waste_basket','wb',.25),('amenity','clock','cl',.1)):
    for p,t in osmp(k,v):
        if clear(*p)<.35:got[v+' there already']+=1;continue
        q=spot(p,vec(face(p)+90),vec(face(p)),along=(0,.5,-.5,1,-1),off=(0,-.4,.4),c=r,edge=.4)
        if q is None:got[v+' no room']+=1;continue
        add(kn,q,face(q),0,rad=r);got[v]+=1
for p in((-371.6,-53.9),(-370.0,-53.),(-368.6,-51.4)):add('rc',p,face(p),0,rad=.8) if clear(*p)>.7 else got.update(['glass there'])
for p in((-365.1,-42.2),(-121.2,726.1),(308.4,353.9)):add('rc',p,face(p),1,rad=.8) if clear(*p)>.7 else got.update(['clothes there'])
print(got)
# cycle route arms: node, place, arms (picture, direction)
for p,node,arms in(((-165.1,1029.4),'23',[['B1',262],['B2',262],['B3',352],['B5',172]]),((25.4,365.9),'24',[['B4',252],['B3',342],['B5',162]]),((76.8,267.2),'24',[['B4',342],['B6',75],['B5',165]]),((117.7,321.5),'',[['B6',72],['B4',252]]),((-5.1,277.2),'',[['B4',258],['B6',78]]),((-166.6,338.5),'',[['B3',10],['B5',172]])):
    q=spot(p,vec(0),vec(90),along=(0,.6,-.6,1.2,-1.2,2,-2),off=(0,.6,-.6,1.2,-1.2),c=.3,edge=.45)
    if q is None:MISS.append(('Radwegweiser',p));continue
    add('cw',q,0,node,arms,rad=.05)
for p in((-182.6,1034.3),):
    q=spot(p,vec(0),vec(90),c=.4);add('hw',q,0,[[262,'Zühlsdorf'],[352,'Wandlitz'],[172,'Schönwalde']],rad=.08)
for p,a in(((-169.1,339.2),None),):
    if clear(*p)>.6:add('ib',p,face(p),'map',rad=.4)
print(LOG);print('no room',MISS);NN=dict(NM)
if __name__=='__main__':
    json.dump(sorted(NM),open('names.json','w'),ensure_ascii=False);json.dump(dict(O=O,stop=[[a['name'],t] for a,t in STOPL]),open('objects2.json','w'));print(len(O),sorted(NM.items(),key=lambda a:-a[1]))
