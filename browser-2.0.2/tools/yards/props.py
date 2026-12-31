# parcels -> properties (one household), their neighbours and street sides
import pickle,json,math,collections,numpy as np
from base import *
D=pickle.load(open('base.pkl','rb'));F,B,U=D['F'],D['B'],D['U']
HOUSE={'Wohnhaus','Wohngebäude','Doppelhaushälfte','Reihenhaus','Einfamilienhaus','Wohngebäude mit Handel und Dienstleistungen','Wohnheim'}
PUB={'Allgemein bildende Schule','Kinderkrippe, Kindergarten, Kindertagesstätte','Hotel, Motel, Pension','Bürogebäude','Gebäude für Handel und Dienstleistungen','Gebäude für soziale Zwecke','Kirche','Feuerwehr','Geschäftsgebäude','Gebäude für öffentliche Zwecke','Verwaltungsgebäude','Rathaus','Seniorenheim','Pflegeheim','Kapelle','Gebäude für religiöse Zwecke','Gaststätte, Restaurant'}
P=[];
for a,g in F:
    if g.area<15 or not AREA.intersects(g):continue
    g=g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area);P.append(dict(id=a.get('flstkennz','').strip('_'),adr=(a.get('lagebeztxt') or '').split(';')[0].strip(),g=g.buffer(0)))
UT=STRtree([g for _,g in U])
for p in P:
    c=collections.Counter()
    for i in UT.query(p['g']):c[U[i][0].get('nutzart')]+=U[i][1].intersection(p['g']).area
    p['use']=c.most_common(1)[0][0] if c else None;p['ushare']={k:v/p['g'].area for k,v in c.items()}
PT=STRtree([p['g'] for p in P]);par=list(range(len(P)))
def find(i):
    while par[i]!=i:par[i]=par[par[i]];i=par[i]
    return i
bld=[]
for a,g in B:
    if not AREA.intersects(g):continue
    s=sorted(((P[i]['g'].intersection(g).area/g.area,int(i)) for i in PT.query(g)),reverse=True);s=[q for q in s if q[0]>.02]
    if s:bld.append(dict(f=a.get('funktion'),g=g,s=s,a=g.area,nm=a.get('gebnutzbez') or a.get('name')))
ROAD={'Straßenverkehr','Weg','Platz','Bahnverkehr'};dw=collections.Counter()
for b in bld:
    if b['f'] in HOUSE:dw[b['s'][0][1]]+=1
isroad=lambda i:P[i]['use'] in ROAD and dw[i]==0
# one building across parcels
for b in bld:
    if b['a']<14:continue
    m=[i for f,i in b['s'] if f>.13 and f*b['a']>5 and not isroad(i)]
    if len(m)>1:
        hs=[i for i in m if dw[i]>0]
        if len(hs)>1 and b['f'] not in HOUSE:m=[m[0]]+[i for i in m[1:] if dw[i]==0]          # a shared garage row does not join two households
        for i in m[1:]:par[find(i)]=find(m[0])
num=lambda s:s.split(',')[0].strip().lower()
hasnr=lambda s:any(c.isdigit() for c in s)
# parcels of the same address that touch
for i,p in enumerate(P):
    if not hasnr(p['adr']) or isroad(i):continue
    for j in PT.query(p['g'].buffer(.3)):
        j=int(j)
        if j>i and num(P[j]['adr'])==num(p['adr']) and not isroad(j) and p['g'].distance(P[j]['g'])<.3:par[find(i)]=find(j)
# house-less parcels join the neighbour with the longest common line
grp=collections.defaultdict(list)
for i in range(len(P)):grp[find(i)].append(i)
hs={r for r,l in grp.items() if any(dw[i] for i in l)}
bchg={i:0. for i in range(len(P))}
for b in bld:
    for f,i in b['s']:bchg[i]+=f*b['a']
RESU={'Wohnbaufläche','Fläche gemischter Nutzung'}
for it in range(2):
    for r,l in list(grp.items()):
        if r in hs or any(isroad(i) for i in l):continue
        ar=sum(P[i]['g'].area for i in l)
        if ar>1700 or sum(P[i]['ushare'].get(u,0)*P[i]['g'].area for i in l for u in RESU)<.55*ar:continue
        g=unary_union([P[i]['g'] for i in l]).buffer(.25);best=None
        for j in PT.query(g):
            q=find(int(j))
            if q==find(r) or q not in hs:continue
            L=P[j]['g'].boundary.intersection(g).length
            if L>4 and (best is None or L>best[0]):best=(L,q)
        if best:par[find(r)]=best[1]
    grp=collections.defaultdict(list)
    for i in range(len(P)):grp[find(i)].append(i)
    hs={r for r,l in grp.items() if any(dw[i] for i in l)}
R=[]
for r in sorted(hs):
    l=grp[r];g=unary_union([P[i]['g'].buffer(.12) for i in l]).buffer(-.12)
    if g.geom_type!='Polygon':g=max(g.geoms,key=lambda q:q.area)
    g=Polygon(g.exterior).simplify(.06)
    bs=[b for b in bld if b['g'].representative_point().within(g)];h=[b for b in bs if b['f'] in HOUSE];
    if not h:continue
    big=max(b['a'] for b in h);pub=[b for b in bs if b['f'] in PUB and b['a']>70];tot=sum(b['a'] for b in h)
    adr=next((P[i]['adr'] for i in l if hasnr(P[i]['adr']) and dw[i]),next((P[i]['adr'] for i in l if hasnr(P[i]['adr'])),''))
    priv=big<=330 and not pub and g.area<16500 and len(h)<=4 and tot<640 and (g.area<7500 or big<200) and not adr.startswith(('Prenzlauer Straße 89','Prenzlauer Straße 97 a, 97 b','Prenzlauer Straße 71 a','Prenzlauer Straße 15')) and adr!=''
    R.append(dict(id=P[l[0]]['id'],adr=adr,g=g,big=big,nh=len(h),priv=priv,parc=len(l),house=max(h,key=lambda b:b['a'])['g'],b=[(b['f'],round(b['a'])) for b in bs],mix=any(b['f']=='Wohngebäude mit Handel und Dienstleistungen' for b in h)))
road=unary_union([P[i]['g'].buffer(.05) for i in range(len(P)) if isroad(i)])
pickle.dump(dict(P=P,R=R,road=road,bld=bld),open('props.pkl','wb'))
pr=[r for r in R if r['priv'] and AREA.contains(r['g'].representative_point())]
print('parcels',len(P),'properties with a dwelling',len(R),'private',len(pr),'of several parcels',sum(r['parc']>1 for r in pr),'two and more houses',sum(r['nh']>1 for r in pr),'without number',sum(not hasnr(r['adr']) for r in pr))
print('area',np.percentile([r['g'].area for r in pr],[1,10,50,90,99]).round(),'not private',[(r['adr'],round(r['big']),r['nh'],round(r['g'].area)) for r in R if not r['priv']][:60])
