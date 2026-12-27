"""Fresh deterministic audit of the actual 1.4 browser distribution and both native zones."""
import json,re,gzip,struct,csv,math,collections
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image
from navigation import world
ROOT=Path(__file__).resolve().parents[1];B=ROOT/'browser';QA=ROOT/'Northern/QA'
S=(B/'index.html').read_text();J=json.loads(re.search(r'if\(!window.__noboot\)start\((\{[^\n]*\})\)',S)[1])
stats=collections.Counter();details=[];surfs=[];heights=[];objects=[];lamp=[]
def decode(raw):
 n=struct.unpack_from('<I',raw,4)[0];j=json.loads(raw[8:8+n]);base=(8+n+3)&~3
 return j,base
for key,r in J['chunks'].items():
 for lod,i in [('near',0),('far',3)]:
  b=(B/r[i]).read_bytes();assert len(b)==r[i+1];raw=gzip.decompress(b);assert len(raw)==r[i+2] and raw[:4]==b'BDC2'
  j,base=decode(raw);assert j['c']==list(map(int,key.split(',')))
  for name,(offset,count,t,*enc) in j['a'].items():
   assert offset>=0 and count>=0;size=(count*2 if enc and enc[0]=='d' else count if enc and enc[0]=='p' else count*(4 if t in ('f4','i4','u4') else 2 if t in ('i2','u2') else 1))
   assert base+offset+size<=len(raw),(key,name)
  if 'si' in j['a']:
   o,c,t,*_=j['a']['si'];assert c%3==0
   if c:
    a=np.frombuffer(raw,'u1',c*(4 if t=='u4' else 2),base+o).astype('i8');d=a[:c]+a[c:2*c]*256
    if t=='u4':d+=a[c*2:c*3]*65536+a[c*3:]*16777216
    h=np.cumsum(d==0)-(d==0);ix=h-d;assert ix.min()>=0 and ix.max()<j['a']['sp'][1]//3,(key,lod)
   stats['triangles_'+lod]+=c//3
  stats['packed_'+lod]+=1
  if lod=='near':
   for at,v in J.get('surfaceFixes',{}).get(key,[]):
    assert 0<=at<65536 and at+len(v)<=65536 and all(0<=x<=255 for x in v)
    stats['surface_patch_pixels']+=len(v)
for k in (0,1):
 j,g=world(k);z0=k*1228.8
 p=g('sp').reshape(-1,3);sn=g('sn').reshape(-1,4);si=g('si');uv=g('su').reshape(-1,2)
 stats['native_objects']+=len(j['objs']);stats['native_instances']+=len(g('id'))//11
 stats['native_ground_triangles']+=len(g('gi'))//3
 h=(g('hg').reshape(1025,1025).astype('f')-30000)/1000;heights.append(h)
 a=np.fromfile(ROOT/f'Assets/Data/Zones/0_{k}/surface.bytes','u1').reshape(2048,2048)&15;surfs.append(a)
 for o in j['objs']:
  x,y,z=o[6];objects.append((x,z+z0,o[1]))
  if o[1]!='building' or o[4]<0:continue
  base=j['cells'][o[4]][0];ix=np.concatenate([si[at:at+c] for at,c in o[5]])+base
  if not len(ix):continue
  stats['buildings_'+str(k)]+=1
  # Tiled faces with zero UV extent indicate a genuine material defect.
  t=ix.reshape(-1,3);mat=sn[t[:,0],3].astype('u1');t=t[mat<32]
  if len(t):
   dd=np.ptp(uv[t].astype('i4'),axis=1).max(1);cnt=int((dd==0).sum())
   stats['uv_constant_triangles_'+str(k)]+=cnt
   if cnt>0:details.append(dict(kind='constant_uv',zone=k,id=o[0],x=x,z=z+z0,count=cnt))
 cc=g('cc').reshape(-1,5);tr=cKDTree(cc[:,:2]);ids=g('id').reshape(-1,11)
 for model in j['models']:
  if not model['name'].startswith('lamp'):continue
  rows=ids[model['o']:model['o']+model['n']];ds,ii=tr.query(rows[:,[0,2]])
  for r,d,i in zip(rows,ds,ii):
   ok=bool(d<=.15 and cc[i,3]<=r[1]+.3 and cc[i,4]>=r[1]+.7)
   lamp.append(dict(x=float(r[0]),z=float(r[2]+z0),model=model['name'],collider=ok))
stats['lamp_instances']=len(lamp);stats['lamp_colliders_present']=sum(l['collider'] for l in lamp)
# Reassess known native scene issues against committed data; preserve photo-confirmed fixtures.
flags=[]
for o in csv.DictReader(open(QA/'scene.csv',encoding='utf-8-sig'),delimiter=';'):
 if o['kind']!='на проезжей части':continue
 x,z=float(o['x']),float(o['z']);i=int((614.4-z)/.6);j=int((614.4+x)/.6)
 a=int(surfs[0][i,j]);flags.append(dict(id=o['object'],x=x,z=z,surface=a,status='review actual lane vs paved margin; video-confirmed object retained'))
stats['scene_carriageway_flags']=len(flags)
# Check every 25x25m square in both 1km² regions from actual rasters,
# including physical seam, elevation range, class coverage and object counts.
cells=[];O=np.array([(x,z) for x,z,_ in objects if -500<=x<500 and -500<=z<1500])
bins=np.zeros((80,40),'i4')
for x,z in O:bins[int((z+500)//25),int((x+500)//25)]+=1
for iy,z in enumerate(range(-500,1500,25)):
 for ix,x in enumerate(range(-500,500,25)):
  xs,zs=np.meshgrid(np.linspace(x+.5,x+24.5,9),np.linspace(z+.5,z+24.5,9));Hs=[];ss=[]
  for a,b in zip(xs.ravel(),zs.ravel()):
   k=int(b>=614.4);r=int(np.clip(round((614.4+1228.8*k-b)/1.2),0,1024));c=int(np.clip(round((a+614.4)/1.2),0,1024))
   Hs.append(heights[k][r,c]);ss.append(int(surfs[k][int(np.clip((614.4+1228.8*k-b)/.6,0,2047)),int(np.clip((a+614.4)/.6,0,2047))]))
  assert np.isfinite(Hs).all() and all(0<=q<=7 for q in ss)
  cells.append([ix,iy,x,z,round(float(min(Hs)),3),round(float(max(Hs)),3),int(bins[iy,ix]),*np.bincount(ss,minlength=8).tolist()])
stats['cells_25m']=len(cells);stats['terrain_sample_points']=len(cells)*81
stats['edge_height_max_mm']=round(float(np.max(np.abs(heights[0][0]-heights[1][-1]))*1000),4)
assert stats['edge_height_max_mm']==0 and stats['packed_near']==stats['packed_far']==256
with open(QA/'cells_1_4.csv','w') as f:
 w=csv.writer(f);w.writerow(['ix','iz','x','z','min_elevation','max_elevation','objects','grass','asphalt','setts','paving','loose','forest','other','building']);w.writerows(cells)
report=dict(stats=dict(stats),flags=flags,uv_notes=details,lamp_missing=[l for l in lamp if not l['collider']],known_source_issues=json.loads((QA/'checks.json').read_text())['objectIssues'],limitations=['No new photos or raw OSM way data available; game links C, not mapped reality. Native Unity scene not executed. Terrain/visual survey fidelity cannot be established by structural audit.'])
(QA/'full_1_4.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print(json.dumps(report['stats'],indent=2))
