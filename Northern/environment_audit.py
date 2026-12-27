"""Audit all 1.5 placements against the actual packed browser data and model core."""
from pathlib import Path
import math,json,struct,gzip,collections
import numpy as np
from refine_world import chunk_manifest,decode_grid
ROOT=Path(__file__).resolve().parents[1]
B=ROOT/'browser';_,_,_,_,m=chunk_manifest()
def unpack(path):
 r=gzip.decompress(path.read_bytes());n=struct.unpack_from('<I',r,4)[0];return r,json.loads(r[8:8+n]),(8+n+3)&~3
r,j,b=unpack(B/m['core'][0]);assert len(r)==m['core'][2]
def arr(k):
 o,c,t,*_=j['a'][k];return np.frombuffer(r,'<'+t,c,b+o)
positions=arr('mp').reshape(-1,3);indices=arr('mi');assert indices.max()<len(positions)
natives=44;names=[x['name'] for x in j['models']]
for model in j['models'][natives:]:
 for a,c in model['lod']:
  assert c>0 and c%3==0 and a+c<=len(indices)
  tri=positions[indices[a:a+c]].reshape(-1,3,3).astype(float);norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);assert np.count_nonzero(np.linalg.norm(norm,axis=1)==0)<len(tri)*.02,model['name']
counts=collections.Counter();ncoll=0;bad=[];detailed=0
for key,rows in m['environment'].items():
 i,k=map(int,key.split(','));seen=set()
 assert key in m['chunks']
 path=B/m['chunks'][key][0];raw,h,base=unpack(path)
 masks=decode_grid(raw,h,base,'mk').reshape(4,256,256).copy()
 for at,v in m.get('surfaceFixes',{}).get(key,[]):masks[2].flat[at:at+len(v)]=np.maximum(masks[2].flat[at:at+len(v)],v)
 def surf(x,z):
  a=int(math.floor((x-i*153.6)/.6));b=int(math.floor(((k+1)*153.6-z)/.6))
  if not 0<=a<256 or not 0<=b<256:return False
  return bool(np.any(masks[:,b,a]>128))
 for R in rows:
  idx,x,y,z,yaw,sx,sy,sz=R;assert idx>=natives and idx<len(names)
  assert all(map(math.isfinite,R)) and min(sx,sy,sz)>0
  assert -500<x<500 and -500<z<1500 and (math.floor(x/153.6),math.floor(z/153.6))==(i,k)
  assert tuple(R) not in seen;seen.add(tuple(R));counts[names[idx]]+=1
 for x,z,radius,y0,y1 in m.get('environmentCollision',{}).get(key,[]):
  ncoll+=1;assert radius>0 and y1>y0
  # Center + 12 points along collision footprint. Do not count neighbouring-part points
  # outside this tile here; placement generation checked the full zone.
  for a in range(13):
   dx,dz=(0,0) if a==0 else (math.cos(a*math.tau/12)*radius,math.sin(a*math.tau/12)*radius)
   if surf(x+dx,z+dz):bad.append([key,x,z,radius,a]);break
   detailed+=1
report=dict(counts=dict(counts),total=sum(counts.values()),solid=ncoll,collision_footprint_samples=detailed,transport_overlap=bad,models=len(j['models'])-natives,original_parts=len(m['chunks']))
print(json.dumps(report,indent=2));(ROOT/'Northern/QA/environment_audit.json').write_text(json.dumps(report,indent=2)+'\n')
assert not bad, bad[:20]
