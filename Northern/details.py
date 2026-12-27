"""Subtract overlapping coplanar areas in the display mesh only. The CityGML remains the reference."""
from native import *
from shapely import STRtree,Point
from shapely.geometry import MultiPoint
import mapbox_earcut as ear
def merge(W):
 tris=[];paths=[];seen=set();dup=0
 for o in W.objs:
  if o.kind!='building':continue
  rows=o.tri[0];o.tri[0]=[]
  for q in rows:
   for t in q.reshape(-1,3):
    p=np.rint(t['p'].astype(float)*200)/200;k=tuple(map(tuple,p));k=min(k,k[1:]+k[:1],k[2:]+k[:2])
    if k in seen:dup+=1;continue
    seen.add(k);tris.append((o,t,p));paths.append(MultiPoint(p[:,[0,2]]).convex_hull)
 tree=STRtree(paths);P=np.array([p for _,_,p in tris])
 normals=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-10)
 clips=0
 for i,(o,t,p) in enumerate(tris):
  n=normals[i];js=tree.query(paths[i],predicate='dwithin',distance=.016);js=js[js<i]
  js=js[(normals[js]@n>.9991)&(np.abs((P[js]-p[0])@n).max(1)<.013)]
  if len(js)==0:o.tri[0].append(t);continue
  ax=np.delete([0,1,2],np.argmax(abs(n)));uv=p[:,ax];shape=Polygon(uv);area=shape.area
  for j in js:
   if not area:break
   other=Polygon(P[j][:,ax])
   if not other.area or shape.intersection(other).area<.0005:continue
   shape=shape.difference(other)
  if shape.area==area:o.tri[0].append(t);continue
  clips+=1
  for poly in get_parts(shape):
   if poly.area<.0002:continue
   rings=[np.array(r.coords)[:-1] for r in [poly.exterior,*poly.interiors]]
   v=np.concatenate(rings);weights=np.linalg.solve(np.c_[uv,np.ones(3)].T,np.c_[v,np.ones(len(v))].T).T
   for ix in ear.triangulate_float64(v,np.cumsum(list(map(len,rings)),dtype='u4')).reshape(-1,3):
    q=t.copy();q['p']=weights[ix]@p;q['uv']=weights[ix]@t['uv']
    a,b,c=q['p'];sign=np.cross(b-a,c-a)@n
    if abs(sign)>1e-5:o.tri[0].append(q if sign>0 else q[::-1])
 print('display faces: identical',dup,'clipped',clips)
def garden(W,add,barriers):
 # Low crown candidates. Measured NIR support is required at every candidate.
 hi=image(raster('bdom'),2048)-image(raster('dgm'),2048)
 d=image(raster('dop'),2048);v=d[:,:,3].astype('f');r=d[:,:,2].astype('f')
 hi=cv2.GaussianBlur(hi,(0,0),.7)
 ok=((v-r)>.22*(v+r))&(hi>.65)&(hi<2.8)&(raster('kind')==0)&(raster('buildings')==0)
 rng=random.Random(44);n=0
 for i,j in zip(*np.where(ok[1::3,1::3])):
  i=i*3+1;j=j*3+1;x=(j+.5)*.6-E;z=Z+E-(i+.5)*.6
  if not live.contains(Point(x,z)) or len(barriers.query(Point(x,z),predicate='dwithin',distance=1.1)):continue
  m=rng.choice(J['models'][14:18]);h=float(hi[i,j])
  W.put(m['name'],x,groundY(x,z)-.06,z-Z,rng.random()*6.28,min(.94,h*.65)/m['w'],h/m['h'])
  add('NIR:'+str(n),'shrub','C','bDOM/DOP',x,z,h=round(h,2));n+=1
 fences(W,add,barriers)
def fences(W,add,barriers):
 for id,p,t in ways:
  if t.get('barrier')!='fence':continue
  g=LineString(p).intersection(live)
  if not g.length:continue
  blocked=unary_union([barriers.geometries[j] for j in barriers.query(g,predicate='dwithin',distance=.35)]).buffer(.35)
  for m,line in enumerate(get_parts(g.difference(blocked))):
   if line.length<.6:continue
   key='fence:'+id+':'+str(m);x,z=line.centroid.coords[0]
   add(key,'fence','B','OSM',x,z,path=list(line.coords),detail='C')
   prev=None
   for i,dist in enumerate(np.linspace(0,line.length,1+math.ceil(line.length/2.5))):
    x,z=line.interpolate(dist).coords[0];pt=np.array([x,groundY(x,z),z-Z])
    if i%16==0:W.begin(key+'-'+str(i),'fence','OSM',False,210)
    W.tube(pt-Y*.08,pt+Y*1.12,.038,.038,0x646960,GALV,6)
    if prev is not None:
     for h in (.28,.72,1.05):W.tube(prev+Y*h,pt+Y*h,.023,.023,0x79796c,GALV,5)
     W.wseg(prev[[0,2]],pt[[0,2]],min(prev[1],pt[1])-.12,prev[1]+1.12,pt[1]+1.12)
    prev=pt
