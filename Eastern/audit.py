"""Measure built BDW1 grids, footprints and road centre samples. Does not certify visual QA."""
from source import *
from frame import local
import csv,gzip,struct,xml.etree.ElementTree as ET
H={};S={};ids=collections.Counter();modelnames=set()
for a in [0,1]:
 for b in [0,1]:
  f=zones/f'{a}_{b}'
  raw=gzip.decompress(b''.join(p.read_bytes() for p in sorted(f.glob('world-part*.bytes'))) if (f/'world-part0.bytes').exists() else (f/'world.bytes').read_bytes())
  assert raw[:4]==b'BDW1'
  n=struct.unpack_from('<I',raw,4)[0];j=json.loads(raw[8:8+n]);o,c,t=j['a']['hg']
  H[a,b]=np.frombuffer(raw,t,c,((8+n+3)&~3)+o).astype(int).reshape(1025,1025)
  S[a,b]=np.fromfile(f/'surface.bytes','u1').reshape(2048,2048)&15
  if a==0 and b==0:modelnames={m['name'] for m in j['models']}
  for r in j['objs']:ids[str(r[0])]+=1
  del raw,j
def xy(v,x,z,step):
 a=int(x>=E);b=int(z>=E);m=v[a,b]
 return m[int((D*b+E-z)/step),int((x-D*a+E)/step)]
delta={}
for k in range(2):
 delta['X614.4_'+str(k)]=int(abs(H[0,k][:,-1]-H[1,k][:,0]).max())
 delta['Z614.4_'+str(k)]=int(abs(H[k,0][0,:]-H[k,1][-1,:]).max())
items=sum([read(suffix(k)/'objects.json') for k in range(3)],[])
types=collections.Counter(q['kind'] for q in items)
plants=[q for q in items if q['kind'] in ('tree','shrub')]
build=[q for q in items if q['kind']=='LoD2']
homes={k:foot(b) for k,b in bs.items()}
mask=sh.STRtree(list(homes.values()))
points=sh.points([[q['x'],q['z']] for q in plants])
over=mask.query(points,predicate='within')[0]
r=read(qa/'routes.json');ext=sh.union_all([sh.box(E,-500,1500,1500),sh.box(500,E,E,1500)])
new={};obj=collections.defaultdict(collections.Counter)
def cell(x,z):return int((x-500)//25),int((z+500)//25)
for q in items:obj[cell(q['x'],q['z'])][q['kind']]+=1
bad=[];seams=[]
for row in r:
 line=sh.MultiLineString(row['paths'])
 d=line.intersection(ext).length
 if d>.01:new[row['id']]=d
 for p in sh.get_parts(line):
  for x,z in sh.get_coordinates(p.interpolate(np.arange(0,p.length,.6))):
   c=obj[cell(x,z)];c['samples']+=1
   if xy(S,x,z,.6) not in [1,2,3,4]:
    c['gap']+=1;bad.append([row['id'],round(x,2),round(z,2)])
  for axis,L in [('X500',[(500,-500),(500,1500)]),('X614',[(E,-500),(E,1500)]),('Z500',[(500,500),(1500,500)]),('Z614',[(500,E),(1500,E)])]:
   for pt in sh.get_parts(p.intersection(sh.LineString(L))):
    if pt.geom_type=='Point':seams.append([row['id'],axis,pt.x,pt.y,int(xy(S,pt.x,pt.y,.6))])
dump(qa/'exceptions.json',dict(road_samples=bad,plant_centers=[plants[i]['id'] for i in over],crossings=seams))
with open(qa/'cells.csv','w') as f:
 w=csv.writer(f);w.writerow('zone x z minNHN maxNHN road_samples outside_road buildings trees shrubs visual'.split())
 for b in range(80):
  for a in range(40):
   x=500+25*a;z=-500+25*b;c=obj[a,b]
   h=[xy(H,x+i,z+j,1.2) for i in range(0,25,2) for j in range(0,25,2)]
   w.writerow([2+b//40,x,z,min(h)/1000+32,max(h)/1000+32,c['samples'],c['gap'],c['LoD2'],c['tree'],c['shrub'],'unrated'])
alk={};bounds=sh.box(500,-500,1500,1500)
for file in cache.glob('GebaeudeBauwerk_1000_*.xml'):
 for a in ET.parse(file).findall('.//{*}GebaeudeBauwerk'):
  rings=[]
  for g in a.findall('.//{*}exterior//{*}posList'):
   ar=np.fromstring(g.text,sep=' ').reshape(-1,2)
   if len(ar)>=4:rings.append(sh.Polygon(local(*ar.T)).buffer(0))
  geom=sh.union_all(rings).intersection(bounds)
  if geom.area<.01:continue
  ix=mask.query(geom,predicate='intersects')
  ratio=geom.intersection(sh.union_all(mask.geometries[ix])).area/geom.area
  alk[a.findtext('{*}oid')]=dict(type=a.findtext('{*}funktion'),area=round(geom.area,2),coverage=round(ratio,3),x=round(geom.centroid.x,2),z=round(geom.centroid.y,2))
dump(qa/'alkis.json',alk)
missing=[k for k,v in alk.items() if v['coverage']<.5]
report=dict(cells=3200,grid_seam_max_mm=delta,items=types,roofs_without_surface=[q['id'] for q in build if not any(t=='RoofSurface' for t,_ in bs[q['id']]['faces'])],unique=len(set(q['id'] for q in build)),byZone=collections.Counter(2+int(q['z']>=500) for q in build),native_duplicate_or_absent=sum(ids[q['id']]!=1 for q in build),models_reused=sorted(set(q.get('model') for q in plants)&modelnames),plant_centers_in_buildings=len(over),plant_centers_on_road=sum(int(xy(S,q['x'],q['z'],.6) in (1,2,3,4)) for q in plants),ways=len(r),extended=len(new),extended_length_m=round(sum(new.values()),1),sample_count=sum(c['samples'] for c in obj.values()),off_surface=len(bad),seams=len(seams),off_surface_seams=[v for v in seams if v[-1] not in (1,2,3,4)],alkis=len(alk),alkis_low_overlap=missing)
dump(qa/'audit.json',report);print(str(report)[:1700])
