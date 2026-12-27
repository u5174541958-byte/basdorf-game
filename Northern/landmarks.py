"""BASDORF 1.7: measured site footprints and approximate equipment, not copied imagery.
Run with the same LGB cache as the northern environment pipeline.
"""
import csv,json,math
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import Polygon,Point,box
from scipy.ndimage import map_coordinates
from navigation import world
from prepare import load,data
from refine_world import chunk_manifest

W,N=load('osm.json')
h=[(world(i)[1]('hg').reshape(1025,1025).astype(float)-30000)/1000 for i in (0,1)]
bdom=np.load(data/'bdom.npy',mmap_mode='r')
def ground(x,z):
 k=int(z>=614.4)
 return float(map_coordinates(h[k], [[(614.4+1228.8*k-z)/1.2],[(x+614.4)/1.2]],order=1)[0])
def measured(x,z):
 return float(map_coordinates(bdom,[[(1500-z)*5-.5],[(x+500)*5-.5]],order=1)[0])-62-ground(x,z)
rows={}; report=[]; csvrows=[[],[]]
def key(x,z): return math.floor(x/153.6),math.floor(z/153.6)
def group(name,ix,iz):
 return rows.setdefault(f'{ix},{iz}',{}).setdefault(f'landmark_{name}_{ix}_{iz}',dict(id=f'landmark_{name}_{ix}_{iz}',tri=[],walls=[],roofs=[]))
def tri(name,P,normal,color,mat=64,roof=False):
 P=np.array(P,dtype=float);n=np.cross(P[1]-P[0],P[2]-P[0]);l=np.linalg.norm(n)
 if l<1e-8:return
 n/=l
 if n@normal<0:P=P[[0,2,1]];n=-n
 ix,iz=key(*P[:,[0,2]].mean(axis=0));g=group(name,ix,iz)
 r=[mat,*color,*n.round(5).tolist(),*P.round(4).ravel().tolist()];g['tri'].append(r)
 if roof:g['roofs'].append(r[7:])
 csvrows[int(iz>=4)].append([g['id'],ix,iz,*r])
def quad(name,P,n,col,mat=64,roof=False):
 for ids in ((0,1,2),(0,2,3)):tri(name,[P[i] for i in ids],n,col,mat,roof)
def slab(name,poly,col,y,step=2.4,roof=False):
 a,b,c,d=poly.bounds
 for x in np.arange(math.floor(a/step)*step,c,step):
  for z in np.arange(math.floor(b/step)*step,d,step):
   p=poly.intersection(box(x,z,x+step,z+step))
   for q in sh.constrained_delaunay_triangles(p).geoms:
    tri(name,[(a,y(a,b),b) for a,b in list(q.exterior.coords)[:3]],(0,1,0),col,roof=roof)
def line(name,a,b,width,col):
 a,b=np.array(a),np.array(b);d=b-a;d=np.array([-d[1],d[0]])/np.linalg.norm(d)*width/2
 quad(name,[(x,ground(x,z)+.085,z) for x,z in [a-d,b-d,b+d,a+d]],(0,1,0),col)
def block(name,x,z,y,w,d,h,col,angle=0,collision=False):
 a=np.array([math.cos(angle),math.sin(angle)]);b=np.array([-a[1],a[0]])
 p=np.array([x,z])+np.array([a*u*w/2+b*v*d/2 for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 def V(i,dy):return [p[i,0],y+dy,p[i,1]]
 quad(name,[V(i,h) for i in range(4)],(0,1,0),col)
 for i in range(4):
  j=(i+1)%4;dv=p[j]-p[i];quad(name,[V(i,0),V(j,0),V(j,h),V(i,h)],(dv[1],0,-dv[0]),col)
  if collision:group(name,*key(x,z))['walls'].append([*p[i].tolist(),*p[j].tolist(),y,y+h,y+h])
def px(points,x0,z0):return [(x0+x/10,z0-z/10) for x,y in points for z in [y]]
def ow(i):return next(Polygon(p) for k,p,t in W if k==i)

# Asphalt within footprint seen on DOP20, not the surrounding vegetation.
osmpark=ow('68953139')
park=Polygon(px([(365,161),(478,199),(539,367),(468,608),(246,539)],-164,789)).intersection(osmpark)
assert park.is_valid and park.area>650
slab('skate_asphalt',park,[91,95,96],lambda x,z:ground(x,z)+.045)
# Ramp silhouettes digitized from aerial. Geometry is a measured footprint + approximate profile.
ramps=[
 ('bank_north',[(380,175),(419,188),(403,223),(368,210)],'bank'),
 ('bank_west',[(350,255),(377,276),(365,315),(336,303)],'bank'),
 ('funbox',[(317,356),(355,375),(339,435),(295,419)],'table'),
 ('bank_southwest',[(264,479),(312,495),(303,522),(254,507)],'bank'),
 ('bank_east',[(446,351),(461,356),(448,410),(432,405)],'bank'),
 ('bank_east_small',[(442,412),(453,417),(446,435),(434,430)],'bank'),
 ('rail_east',[(463,456),(470,459),(461,488),(454,485)],'low'),
 ('quarter_south',[(416,560),(438,554),(433,592),(405,583)],'quarter')]
for name,pix,profile in ramps:
 p=np.array(px(pix,-164,789))
 poly=Polygon(p)
 if not osmpark.buffer(.1).covers(poly):raise ValueError(name)
 # Robust percentile of DSM minus original game ground, avoid single shadow/tree pixels.
 a,b,c,d=poly.bounds
 samples=[measured(x,z) for x in np.arange(a,c,.3) for z in np.arange(b,d,.3) if poly.contains(Point(x,z))]
 H=float(np.clip(np.percentile(samples,75),.36,1.65))
 if profile=='low':H=min(H,.45)
 def V(u,v):
  a,b=p[0]*(1-v)+p[3]*v,p[1]*(1-v)+p[2]*v
  x,z=a*(1-u)+b*u
  t= max(0,1-abs(v-.5)/.5*1.7) if profile=='table' else (v*v if profile=='quarter' else v)
  return [x,ground(x,z)+.065+H*t,z]
 for i in range(8):
  a,b=i/8,(i+1)/8
  quad(name,[V(0,a),V(1,a),V(1,b),V(0,b)],(0,1,0),[164,167,166],roof=True)
  for u,sg in [(0,-1),(1,1)]:
   a0,b0=V(u,a),V(u,b);a1=[a0[0],ground(a0[0],a0[2])+.04,a0[2]];b1=[b0[0],ground(b0[0],b0[2])+.04,b0[2]]
   n=np.cross(np.array(b0)-a0,[0,1,0])*sg
   quad(name,[a1,b1,b0,a0],n,[121,125,124])
   if max(a0[1]-a1[1],b0[1]-b1[1])>.35:group(name,*key(*((np.array(a0)+b0)/2)[[0,2]]))['walls'].append([a0[0],a0[2],b0[0],b0[2],min(a1[1],b1[1]),a0[1],b0[1]])
 for v in [0,1]:
  a,b=V(0,v),V(1,v);a0=[a[0],ground(a[0],a[2])+.04,a[2]];b0=[b[0],ground(b[0],b[2])+.04,b[2]]
  n=np.cross(np.array(b)-a,[0,1,0])*(1 if v else -1)
  quad(name,[a0,b0,b,a],n,[121,125,124])
  if max(a[1]-a0[1],b[1]-b0[1])>.35:group(name,*key(*((np.array(a)+b)/2)[[0,2]]))['walls'].append([a[0],a[2],b[0],b[2],min(a0[1],b0[1]),a[1],b[1]])
 report.append(dict(id=name,grade='B footprint (DOP20), C profile and height approximation',footprint=p.round(3).tolist(),height=round(H,2)))

# Parking rows: endpoints and gaps digitized from orthophoto. Lines only; no fictional cars or furniture.
parking=ow('34297697'); count=0
for start,end,gaps in [((420,69),(275,530),[(.49,.62)]),((527,151),(395,596),[(.21,.32),(.59,.70)]),((676,115),(565,464),[(.76,.92)])]:
 for t in np.arange(0,1.001,26/math.dist(start,end)):
  if any(a<t<b for a,b in gaps):continue
  p=np.array(start)+(np.array(end)-start)*t;q=p+[45,14]
  a,b=px([p,q],-190,734)
  if parking.buffer(.75).covers(sh.LineString([a,b])):
   line('netto_parking',a,b,.105,[226,223,208]);count+=1
report.append(dict(id='netto_parking',osm='34297697',grade='B layout from DOP20; C exact line placement',lines=count))
# Three roof fixtures visible in DOP20, attached to the existing LoD2 planes.
store=next(b for b in load('city.json') if b['id']=='DEBBAL600000cmgm')
fixtures=[]
for x,z,w,d in [(-157,649,.7,.65),(-168,622.7,.65,.65),(-170,619.5,.85,.7)]:
 for typ,qs in store['faces']:
  if typ!='RoofSurface':continue
  p=np.array(qs[0]);f=Polygon(p[:,[0,2]])
  if not f.covers(Point(x,z)):continue
  c=np.linalg.lstsq(np.c_[p[:,[0,2]],np.ones(len(p))],p[:,1],rcond=None)[0];y=np.dot(c,[x,z,1])
  block('netto_roof',x,z,y-.20,w,d,.58,[181,185,184],.32)
  fixtures.append([x,z,round(float(y),3)])
  break
report.append(dict(id='netto_roof',lod2='DEBBAL600000cmgm',grade='B location (DOP20), A roof plane (LoD2), C height/shape of fixtures',fixtures=fixtures))
# Raised half barriers. Pole bases from aerial shadow/visible fixtures; north signal appearance corroborated by KartaView.
crosses=[
 ('north_crossing', [(-124.9,813),(-110.5,810.1),(-108.5,798.5),(-118,793.4)], (0.32,-.95), 3.8, '262443171'),
 ('south_crossing', [(-214.8,467.3),(-214.2,477.8),(-190,492.0),(-190.1,482.4)], (.76,.65), 4.0, '840621196')]
for name,posts,d,L,node in crosses:
 angle=math.atan2(d[1],d[0])
 for j,(x,z) in enumerate(posts):
  y=ground(x,z)
  block(name,x,z,y-.08,.48,.54,.88,[119,124,119],angle,True)
  block(name,x,z,y+.78,.20,.20,.2,[73,75,72],angle)
  # Vertical open boom. Alternating red reflector and off-white paint.
  for i in range(8):
   block(name,x,z,y+.92+i*L/8,.115,.10,L/8,[196,42,38] if i%2 else [232,232,218],angle)
  # signal mast next to the barrier (unlit signal housing; static open crossing).
  dx,dz=d;side=1 if j in (0,2) else -1
  sx,sz=x-dx*.55*side,z-dz*.55*side
  sy=ground(sx,sz)
  block(name,sx,sz,sy-.06,.11,.11,2.4,[139,143,143],angle,True)
  block(name,sx,sz,sy+2.10,.28,.26,.38,[49,50,48],angle)
  block(name,sx+dx*.145*side,sz+dz*.145*side,sy+2.17,.045,.18,.18,[89,28,25],angle)
 report.append(dict(id=name,osm=node,grade='B crossing position and barrier type; C geometry; signals static',posts=posts))
# Road stop stripes observed in the northern aerial. No deck covering original track mesh.
for a,b in [((-122.7,814.5),(-119.4,815.6)),((-114.5,799.1),(-111.0,800.3))]:line('north_crossing',a,b,.35,[225,223,213])

# Both versions consume exactly the same geometry. Leave all pre-existing assets as-is.
p,s,i,n,m=chunk_manifest()
m['surveyBuildings']={k:[a for a in v if not a['id'].startswith('landmark_')] for k,v in m['surveyBuildings'].items()}
for k,v in rows.items():m['surveyBuildings'].setdefault(k,[]).extend(v.values())
# Filled colliders avoid a player spawning inside a hollow barrier base.
m['landmarkCollision']={}
for row in report:
 if 'posts' not in row:continue
 for x,z in row['posts']:
  ix,iz=key(x,z);y=ground(x,z)
  m['landmarkCollision'].setdefault(f'{ix},{iz}',[]).append([x,z,.24,y-.08,y+.88])
m['landmarkPark']=[[round(x,3),round(z,3)] for x,z in park.exterior.coords]
# Remove only decorative grass/shrubs whose root is inside the confirmed paved area.
for k,v in m.get('environment',{}).items():m['environment'][k]=[r for r in v if not (park.contains(Point(r[1],r[3])) and r[0]==57)]
m['build']='BASDORF 1.7 Landmarks'
p.write_text(s[:i]+json.dumps(m,separators=(',',':'),ensure_ascii=False)+s[i+n:])
for k,rs in enumerate(csvrows):
 with open(f'Assets/Data/Zones/0_{k}/landmarks.csv','w') as f:csv.writer(f,lineterminator='\n').writerows(rs)
Path('Northern/QA/landmarks.json').write_text(json.dumps(report,indent=2))
print('parts',list(rows),'triangles',sum(len(r) for r in csvrows),'parking lines',count,'skate asphalt area',round(park.area,1))
