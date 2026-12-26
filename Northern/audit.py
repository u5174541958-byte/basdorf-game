"""Spatial and packed-data checks. Source polygons are independent of the Unity scene audit."""
from native import *
from shapely import Point,STRtree
from scipy.spatial import cKDTree
import re,shutil
report=root/'Northern'/'QA';report.mkdir(exist_ok=True)
def save(name,value):
 (report/name).write_text(json.dumps(value,ensure_ascii=False,separators=(',',':'),default=lambda v:v.tolist()))
L=load('objects.json');C=collections.Counter(o['kind'] for o in L)
assert len(L)==len(set(v['id'] for v in L))
NJ,B=chunks.read(new/'world.bytes')
def verts(o):
 v,x,z=NJ['cells'][o[4]][:3];idx=np.concatenate([B['si'][s:s+n] for s,n in o[5]])+v
 return B['sp'].reshape(-1,3)[idx]/200+[x,0,z+Z]
checks={};issues=[]
def flag(k,id,x,z):issues.append(dict(kind=k,id=id,x=round(x,3),z=round(z,3)))
def ends(a,val):
 p=a['gp'].reshape(-1,3)[a['gi'].reshape(-1,3)];p=p[(p[:,:,2]==val).sum(1)==2];e=p[p[:,:,2]==val].reshape(-1,2,3)[:,:,:2]
 return {tuple(sorted(map(tuple,s.tolist()))) for s in e if s[0,0]!=s[1,0]}
ea=ends(A,30720);eb=ends(B,-30720);checks['meshEdges']=[len(ea),len(eb),len(ea^eb)]
checks['physics']={k:int(np.abs(A[k][:1025].astype(int)-B[k][-1025:]).max()) for k in ('hg','hf','hk')}
checks['surfaceMismatch']=int((np.fromfile(old/'surface.bytes','u1')[:2048]!=np.fromfile(new/'surface.bytes','u1')[-2048:]).sum())
checks['railMaxMetres']={}
for id,p in oldrail().items():
 t=np.concatenate([verts(o) for o in NJ['objs'] if o[0].startswith('rail '+id+'x')])
 checks['railMaxMetres'][id]=round(float(cKDTree(t).query(p)[0].max()),6)
checks['edgeMaterials']=[]
for i,k,t,w,l in roads():
 for q in get_parts(l.intersection(LineString([(-500,E),(500,E)]))):
  if q.is_empty:continue
  x=q.x;col=xy(x,E)[1];oldkind=int(np.fromfile(old/'surface.bytes','u1')[col]%16)
  checks['edgeMaterials'].append([i,k,round(x,3),w,round(groundY(x,E),3),oldkind])
  if oldkind in (0,5) and k!='rail':flag('verify parent material',i,x,E)
from extras import evidence
city.extend(evidence())
f={b['id']:polygon(b) for b in city};tree=STRtree(list(f.values()));keys=list(f)
packed={o[0]:o for o in NJ['objs'] if o[1]=='building'};cityids=set(f)
assert len(packed)==C['LoD2']+C['survey']+C['LoD1'] and set(packed)<=cityids
checks['overlap']=0;checks['collidersMissing']=0
for id,o in packed.items():
 geom=f[id]
 for j in tree.query(geom,predicate='intersects'):
  if id>keys[j] and geom.intersection(tree.geometries[j]).area>.15:
   flag('footprint overlap',id+' '+keys[j],*geom.centroid.coords[0]);checks['overlap']+=1
 if not o[8]:flag('no wall',id,*geom.centroid.coords[0]);checks['collidersMissing']+=1
 assert np.isfinite(verts(o)).all()
ak=0;akdiff=0
for el in ET.parse(cache/'GebaeudeBauwerk_0_1000.xml').findall('.//{*}GebaeudeBauwerk'):
 id=el.findtext('{*}oid');rings=el.findall('.//{*}exterior//{*}posList')
 if not rings:continue
 poly=unary_union([Polygon(local(*np.fromstring(q.text,sep=' ').reshape(-1,2).T)).buffer(0) for q in rings])
 if not poly.intersects(bounds):continue
 ak+=1
 if id[:16] not in f and (poly.area>0 and poly.intersection(unary_union([tree.geometries[j] for j in tree.query(poly)])).area/poly.area<.65):
  flag('ALKIS unmatched',id,*poly.centroid.coords[0]);akdiff+=1
checks['ALKIS']=[ak,akdiff]
bar=STRtree(list(f.values())+[p.buffer(w/2) for _,_,_,w,p in roads()])
coll=cKDTree(B['cc'].reshape(-1,5)[:,:2])
for obj in L:
 x,z=obj['x'],obj['z'];k=obj['kind'];id=obj['id']
 if k in ('tree','shrub','bus_stop','street_lamp'):
  if len(bar.query(Point(x,z),predicate='intersects')):flag('position conflict',id,x,z)
  if k!='shrub' and coll.query([x,z-Z])[0]>.01:flag('post collider',id,x,z)
 if k in ('LoD2','survey','LoD1'):
  if obj['baseDelta'][0]<-.35:flag('source base below terrain',id,x,z)
  v=obj.get('foundation')
  if v and (v['unmatched'] or abs(v['exposedLength']-v['coveredLength'])>.001):
   flag('foundation coverage',id,x,z)
  if not v and obj['baseDelta'][1]>.35:flag('foundation review',id,x,z)
  if obj['areaError']>.01:flag('triangulation',id,x,z)
 if 'path' in obj and k!='fence':
  curve=LineString(obj['path'])
  for j in tree.query(curve,predicate='intersects'):flag('line crosses footprint',id+' '+keys[j],*curve.intersection(tree.geometries[j]).centroid.coords[0])
for row in csv.DictReader(open(root/'Audit/audit.csv',encoding='utf-8-sig'),delimiter=';'):
 if float(row['z'])>=500:flag(row['kind'],row['object'],float(row['x']),float(row['z']))
checks['length_m']={k:round(sum(l.intersection(live).length for _,kind,_,_,l in roads() if kind==k),2) for k in set(v[1] for v in roads())}
checks['osm1km_m']={k:round(sum(l.length for _,kind,_,_,l in roads() if kind==k),2) for k in checks['length_m']}
checks['counts']=dict(C)
checks['windows']=sum(o.get('windows',0) for o in L);checks['doors']=sum(o.get('door',0) for o in L)
foundation=[o for o in L if 'foundation' in o]
checks['foundations']={
 'buildings':len(foundation),
 'legacyReview':sum(o['foundation']['legacyMinBaseDelta'][0]<-.35 or o['foundation']['legacyMinBaseDelta'][1]>.35 for o in foundation),
 'patches':sum(o['foundation']['patches'] for o in foundation),
 'exposedLength':round(sum(o['foundation']['exposedLength'] for o in foundation),3),
 'coveredLength':round(sum(o['foundation']['coveredLength'] for o in foundation),3),
 'unmatched':sum(o['foundation']['unmatched'] for o in foundation),
 'sourceMatchError':max(o['foundation']['sourceMatchError'] for o in foundation),
 'sourceBelowTerrain':sum(o['baseDelta'][0]<-.35 for o in foundation),
 'entireBaseBelowTerrain':sum(o['baseDelta'][1]<-.35 for o in foundation),
 'sourceAboveTerrain':sum(o['baseDelta'][1]>.35 for o in foundation)}
with open(report/'foundations.csv','w',encoding='utf-8',newline='') as stream:
 w=csv.writer(stream);w.writerow(['id','x','z','min_delta_m','max_delta_m','patches','covered_m','grade','review'])
 for o in foundation:
  a,b=o['baseDelta'];v=o['foundation']
  w.writerow([o['id'],o['x'],o['z'],a,b,v['patches'],v['coveredLength'],'C',
   'whole base below terrain' if b<-.35 else 'partial embedment' if a<-.35 else 'above terrain skirt' if b>.35 else 'within 0.35 m'])
checks['sourceDates']={}
for name in jobs:
 if name.endswith('.zip'):
  with zipfile.ZipFile(cache/name) as a:
   text=' '.join(a.read(i).decode(errors='ignore') for i in a.namelist() if i.endswith('.html'))
   checks['sourceDates'][name]=re.findall(r'20\d\d-\d\d-\d\d',text)[:5]
checks['objectIssues']=dict(collections.Counter(v['kind'] for v in issues))
save('checks.json',checks);save('issues.json',issues)
objtree=STRtree([f[o['id']] if o['kind'] in ('LoD2','existing','LoD1','survey') else LineString(o['path']) if 'path' in o else Point(o['x'],o['z']) for o in L])
def geoB(x,z,w):return [geo(x+a,z+b) for a,b in [(0,0),(w,0),(w,w),(0,w)]]
def features(shape):return [L[j] for j in sorted(objtree.query(shape,predicate='intersects'))]
sectors=[];cells=[];D=raster('dgm');src=[B,A]
def sample(x,z):
 q=A if z<E else B;i=round(((E if z<E else Z+E)-z)/1.2);j=round((x+E)/1.2);idx=i*1025+j
 return (int(q['hg'][idx])-30000-int(q['hk'][idx])*(q['hf'][idx]<0))/1000
for i in range(10):
 for j in range(10):
  x=-500+i*100;z=500+j*100;shape=box(x,z,x+100,z+100);rows=features(shape)
  flags=[idx for idx,e in enumerate(issues) if shape.covers(Point(e['x'],e['z']))]
  id=f'N{i}{j}';sectors.append(dict(id=id,xz=shape.bounds,lonlat=geoB(x,z,100),objects=[v['id'] for v in rows],sources=sorted({'DGM1','DOP20','bDOM','ALKIS'}|{v['source'] for v in rows}),status='parent+import' if j<=1 else 'import',audit='spatial',issues=flags,estimated=[v['id'] for v in rows if v['grade'] in ('B','C','D') or 'facade' in v]))
  for ii in range(4):
   for jj in range(4):
    a=x+ii*25;b=z+jj*25;tile=box(a,b,a+25,b+25);d=D[1475-b:1500-b,a+500:a+525]
    assert d.shape==(25,25) and np.isfinite(d).all()
    y=np.array([[sample(a+r,b+s) for r in range(0,26,2)] for s in range(0,26,2)])
    assert np.isfinite(y).all()
    cells.append([id,a,b,len(features(tile)),round(float(d.min()),3),round(float(d.max()),3),round(float(abs(y+62-d[::-2,::2]).max()),3),[t for t in flags if tile.covers(Point(issues[t]['x'],issues[t]['z']))]])
assert len(cells)==1600
save('sectors.json',sectors);save('cells.json',cells);save('objects.json',L)
shutil.copyfile(cache/'sources_0_1000.json',report/'sources.json');shutil.copyfile(root/'Audit/audit.csv',report/'scene.csv')
print({k:v for k,v in checks.items() if k not in ('sourceDates','edgeMaterials')});print(checks['edgeMaterials'])
