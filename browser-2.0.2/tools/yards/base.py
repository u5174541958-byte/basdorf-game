# parcels, land use, official buildings, game buildings
import xml.etree.ElementTree as ET,json,pickle,numpy as np,collections,math,sys
sys.path.insert(0,'/home/claude/basdorf-check/Northern')
from frame import local
from shapely.geometry import Polygon,Point,LineString,MultiPolygon,box,shape
from shapely.ops import unary_union,polygonize,linemerge
from shapely.strtree import STRtree
from shapely import make_valid
Pd='/home/claude/plots/';tg=lambda q:q.tag.split('}')[-1];AREA=box(-505,-505,1505,1505)
def read(k):
    out=[]
    for m in ET.parse(Pd+k+'.xml').getroot().iter():
        if tg(m)!=k:continue
        a={tg(q):(q.text or '').strip() for q in m if (q.text or '').strip()};ps=[]
        for p in m.iter():
            if tg(p) in('Polygon','PolygonPatch'):
                R=[]
                for r in p:
                    if tg(r) in('exterior','interior'):
                        v=np.array(' '.join(x.text for x in r.iter() if tg(x) in('posList','pos')).split(),float).reshape(-1,2);R.append(local(v[:,0],v[:,1]))
                if R and len(R[0])>3:ps.append(Polygon(R[0],R[1:]))
        if ps:out.append((a,unary_union([p.buffer(0) for p in ps])))
    return out
if __name__=='__main__':
    F=read('Flurstueck');B=read('GebaeudeBauwerk');U=read('Nutzung')
    EX=pickle.load(open('extract.pkl','rb'))
    # game buildings: rings of walls higher than 1.7 m
    seg=collections.defaultdict(list)
    for q in EX['W']:
        a=q[2:]
        if max(a[5],a[6])-a[4]>1.7:seg[q[0]].append(((round(a[0],2),round(a[1],2)),(round(a[2],2),round(a[3],2))))
    from game import M
    sv=0
    for k,l in M['surveyBuildings'].items():
        for h in l:
            for w in h['walls']:
                w=w if not isinstance(w[0],list) else w
                a,b,c,d,e,f,g=w
                if max(f,g)-e>1.7:seg['s'+k].append(((round(a,2),round(b,2)),(round(c,2),round(d,2))));sv+=1
    polys=[];ring=0
    for k,l in seg.items():
        # consecutive segments form rings as in the engine
        cur=[]
        for a,b in l:
            if cur and math.dist(cur[-1],a)<.05:cur.append(b)
            else:
                cur=[a,b]
            if len(cur)>3 and math.dist(cur[0],cur[-1])<.06:
                p=Polygon(cur)
                if not p.is_valid:p=make_valid(p).buffer(0)
                if p.area>1.2:polys.append(p);ring+=1
                cur=[]
        for p in polygonize(unary_union([LineString(s) for s in l if s[0]!=s[1]])):
            if p.area>1.2:polys.append(p)
    GB=unary_union([p.buffer(.03) for p in polys]);GB=[p for p in (GB.geoms if hasattr(GB,'geoms') else [GB]) if p.area>1.5]
    print('game building bodies',len(GB),'rings',ring,'survey walls',sv,'area',round(sum(p.area for p in GB)))
    T=STRtree(GB);miss=[]
    for a,g in B:
        if not AREA.contains(g.representative_point()):continue
        c=sum(GB[i].intersection(g).area for i in T.query(g))/max(g.area,.01)
        if c<.4:miss.append((g.area,a.get('funktion'),c,[round(v) for v in g.representative_point().coords[0]]))
    print('official buildings in the area',sum(AREA.contains(g.representative_point()) for a,g in B),'missing in the game',len(miss),collections.Counter(m[1] for m in miss).most_common(12),'area',round(sum(m[0] for m in miss)))
    print(sorted(miss,reverse=True)[:12])
    print(collections.Counter(a.get('nutzart') or a.get('bez') for a,_ in U).most_common(30));print(U[0][0])
    pickle.dump(dict(F=F,B=B,U=U,GB=GB),open('base.pkl','wb'))
