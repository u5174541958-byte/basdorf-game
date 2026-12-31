# every property outline cut into pieces: street side, private neighbour, other land; one owner per shared line
import pickle,json,math,collections,numpy as np,sys
from base import *
from shapely.geometry import Point,LineString,Polygon
from shapely.strtree import STRtree
from shapely import contains_xy,prepare
D=pickle.load(open('props.pkl','rb'));Pp,R,road=D['P'],D['R'],D['road']
OT=json.load(open('oldtown_mask.json')) if False else None
R=[r for r in R if r['priv'] and AREA.contains(r['g'].representative_point())]
# the village green (own hand-made scene) stays as it is
VG=box(-201,1204,-88,1428)
for r in R:r['og']=r['g'];r['old']=r['g'].intersection(VG).area/r['g'].area if r['g'].intersects(VG) else 0
# very large plots: only the part around the house gets a fence of its own
for r in R:
    if r['g'].area>4200:
        q=r['g'].intersection(r['house'].centroid.buffer(48));q=q if q.geom_type=='Polygon' else max(q.geoms,key=lambda t:t.area);r['g']=q.simplify(1.2);r['cut']=1
# in many streets the carriageway lies on private land: a fence stands beside the asphalt, not on the property line
from shapely.ops import unary_union
KD=np.load('kind.npy')
# land use of the survey: streets and lanes that run over private parcels
RU=unary_union([g for a_,g in pickle.load(open('base.pkl','rb'))['U'] if a_.get('nutzart') in('Straßenverkehr','Weg','Platz') and 'Begleit' not in (a_.get('bez') or '')]);nu=0;au=0.
RUL=[g for g in (RU.geoms if hasattr(RU,'geoms') else [RU])];RUT=STRtree(RUL)
for r in R:
    if r['old']>.2 or r.get('cut'):continue
    q=unary_union([RUL[int(i)].intersection(r['g']) for i in RUT.query(r['g'])])
    if q.is_empty:continue
    q=q.buffer(-.3).buffer(.32)
    if q.area<3:continue
    v=r['g'].difference(q);l=[t for t in (v.geoms if hasattr(v,'geoms') else [v]) if t.geom_type=='Polygon'];v=next((t for t in l if t.contains(r['house'].centroid)),None)
    if r['adr']=='Bahnstraße 18':v=r['g'].difference(Polygon([(-175,46),(-144.8,46.6),(-146.9,83),(-175,83)]))          # the side street lies on this parcel, the map also counts its garden as street
    if v is None or v.area<.5*r['g'].area:print('street over a plot, left as it is',r['adr'],round(q.area),round(r['g'].area));continue
    v=Polygon(v.exterior).simplify(.06);nu+=1;au+=r['g'].area-v.area;r['g']=v;r['road']=1
print('plots with a street or lane of the land use map on them',nu,'area',round(au))
P0=STRtree([r['g'] for r in R]);RDP=STRtree([p['g'] for p in Pp if p['use'] in('Straßenverkehr','Weg','Platz')])
street=lambda q:RUT.query(Point(*q),predicate='intersects').size>0 or RDP.query(Point(*q),predicate='intersects').size>0
def kd(x,z):
    i,j=int((1523.4-z)/.6),int((x+523.2)/.6);return KD[i,j] if 0<=i<3412 and 0<=j<3412 else 0
def ccw(g):
    c=list(g.exterior.coords)[:-1];a=sum(c[i][0]*c[(i+1)%len(c)][1]-c[(i+1)%len(c)][0]*c[i][1] for i in range(len(c)));return c if a>0 else c[::-1]
nc=0;ar=0.;dm=0.;who=[]
for n,r in enumerate(R):
    if r['old']>.2 or r.get('cut') or r['adr']=='Am Drosselschlag 3':continue
    c=ccw(r['g']);cutp=[]
    for i in range(len(c)):
        a,b=np.array(c[i]),np.array(c[(i+1)%len(c)]);L=float(np.hypot(*(b-a)))
        if L<.8:continue
        t=(b-a)/L;o=np.array((t[1],-t[0]));m=max(3,int(L/.5));D=[]
        for j in range(m+1):
            p=a+t*L*j/m;q=p+o*.7
            if kd(*q)!=1 and kd(*(p+o*.25))!=1 or not(street(q) or street(p+o*1.6)) or any(int(k)!=n and R[int(k)]['g'].contains(Point(*q)) for k in P0.query(Point(*q))):D.append(0.);continue
            e=0.;gap=0
            for v in np.arange(.15,6.,.15):
                if kd(*(p-o*v))==1:e=v;gap=0
                else:
                    gap+=1
                    if gap>3:break
            D.append(e if e<3.5 else 0.)
        D=np.array(D);j=0
        while j<=m:
            if D[j]>.3:
                k=j
                while k<m and D[k+1]>.3:k+=1
                if (k-j)*L/m>=min(5.,.7*L):
                    h=np.array([np.median(D[max(j,q-2):min(k,q+2)+1]) for q in range(j,k+1)])+.42;S=[a+t*L*q/m for q in range(j,k+1)]
                    ln=LineString([tuple(p-o*d) for p,d in zip(S,h)]).simplify(.3);u,v=max(-.02,j*L/m-.5),min(L+.02,k*L/m+.5)
                    pts=[tuple(a+t*u+o*.05),tuple(a+t*v+o*.05),tuple(a+t*v-o*h[-1])]+list(ln.coords)[::-1]+[tuple(a+t*u-o*h[0])];q=Polygon(pts).buffer(0);cutp.append(q);dm=max(dm,float(h.max()))
                j=k+1
            else:j+=1
    if cutp:
        from shapely.ops import unary_union
        q=r['g'].difference(unary_union(cutp));q=q if q.geom_type=='Polygon' else max(q.geoms,key=lambda t:t.area)
        q=Polygon(q.exterior).simplify(.08)
        d=r['g'].area-q.area
        if q.is_valid and d>1. and q.contains(r['house'].centroid) and d<.35*r['g'].area:nc+=1;ar+=d;who.append((round(d),r['adr']));r['g']=q;r['road']=1
# thin tongues that the cutting leaves behind
for r in R:
    if not r.get('road'):continue
    q=r['g'].buffer(-.45,join_style=2,mitre_limit=8).buffer(.45,join_style=2,mitre_limit=8);q=q if q.geom_type=='Polygon' else max(q.geoms,key=lambda t:t.area)
    q=Polygon(q.exterior).simplify(.22)
    if q.is_valid and q.contains(r['house'].centroid) and q.area>.93*r['g'].area:r['g']=q.intersection(r['og']) if q.intersection(r['og']).geom_type=='Polygon' else r['g']
print('plots with carriageway on them',nc,'area',round(ar),'deepest',round(dm,1),sorted(who,reverse=True)[:14])
RT=STRtree([p['g'] for p in Pp]);PT=STRtree([r['g'] for r in R]);prepare(road)
isroad={i for i,p in enumerate(Pp) if p['use'] in('Straßenverkehr','Weg','Platz')}
STEP=.5
for n,r in enumerate(R):
    c=ccw(r['g']);r['ring']=c;pc=[]
    for i in range(len(c)):
        a,b=np.array(c[i]),np.array(c[(i+1)%len(c)]);L=float(np.hypot(*(b-a)))
        if L<.12:continue
        t=(b-a)/L;o=np.array((t[1],-t[0]))              # outward for a counter-clockwise ring in (east, north)
        m=max(1,int(round(L/STEP)));lab=[]
        for j in range(m):
            p=a+t*L*(j+.5)/m;l=None
            for d in(.45,1.1):
                q=p+o*d;pt=Point(*q);k=[int(z) for z in PT.query(pt) if z!=n and R[int(z)]['g'].contains(pt)]
                if k:l=('p',k[0]);break
                if (kd(*q)==1 or RUT.query(pt,predicate='intersects').size) and r.get('road'):l=('r',-1);break
                rr=[int(z) for z in RT.query(pt) if Pp[int(z)]['g'].contains(pt)]
                rr=[z for z in rr if not r['og'].contains(Pp[z]['g'].representative_point())] or rr
                if rr and rr[0] in isroad:l=('r',rr[0]);break
                if d>1 and l is None:l=('o',Pp[rr[0]]['use'] if rr else '?')
            lab.append(l)
        # single odd samples follow their neighbours
        for j in range(1,m-1):
            if lab[j-1]==lab[j+1]!=lab[j]:lab[j]=lab[j-1]
        s=0
        for j in range(1,m+1):
            if j==m or lab[j][0]!=lab[s][0] or (lab[j][0]=='p' and lab[j][1]!=lab[s][1]):
                pc.append(dict(a=(a+t*L*s/m).tolist(),b=(a+t*L*j/m).tolist(),t=t.tolist(),o=o.tolist(),lab=lab[s],e=i,L=L*(j-s)/m));s=j
    r['pc']=pc
c=collections.Counter()
for r in R:c['street side' if any(p['lab'][0]=='r' and p['L']>1.5 for p in r['pc']) else 'no street side']+=1
print(c,'pieces',sum(len(r['pc']) for r in R))
pickle.dump(dict(R=R,Pp=Pp,isroad=isroad),open('edges.pkl','wb'))
print([ (r['adr'],[round(v) for v in r['g'].centroid.coords[0]]) for r in R if not any(p['lab'][0]=='r' and p['L']>1.5 for p in r['pc'])][:40])
