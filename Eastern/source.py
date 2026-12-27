"""Reproject two contiguous survey windows into the existing physical streamer grid."""
import os,sys,json,collections,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(1,str(root/'Northern'))
from frame import geo
from navigation import world
import numpy as np,cv2,shapely as sh
from PIL import Image
cache=Path(os.environ.get('BASDORF_CACHE',root.parent/'geo-cache'))
qa=root/'Eastern/QA'
zones=root/'Assets/Data/Zones'
E=614.4;D=1228.8
inputs=[cache/f'work1000_{z}' for z in [0,1000]]
def read(p):return json.loads(p.read_text())
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'),default=lambda q:q.tolist()))
ws={};ns={};bs={}
for folder in inputs:
 w,n=read(folder/'osm.json')
 ws.update({i:(p,t) for i,p,t in w});ns.update({i:(p,t) for i,p,t in n})
 bs.update({b['id']:b for b in read(folder/'city.json')})
def foot(b):return sh.union_all([sh.Polygon(np.array(q[0])[:,[0,2]]).buffer(0) for f,q in b['faces'] if f=='GroundSurface'])
def suffix(k):return cache/f'east{k}'
def roads():
 widths=dict(residential=5.4,living_street=4.5,service=3.2,track=3,footway=1.8,path=1.55,cycleway=2,unclassified=5,tertiary=6,secondary=7.6,rail=3.4)
 for i,(p,t) in ws.items():
  k=t.get('highway',t.get('railway'))
  if k not in widths or t.get('area')=='yes':continue
  try:w=float(t['width'].replace(' m',''))
  except (ValueError,KeyError):w=widths[k]
  l=sh.LineString(p)
  if not l.intersects(sh.box(500,-500,1500,1500)):continue
  yield i,k,t,w,l
if __name__=='__main__':
 limits=[]
 for i in range(4):
  x=1000*(i//2)-500;z=1000*(i%2)-500
  limits.append(dict(zone=i,xz=[x,z,x+1000,z+1000],lonlat=[geo(a,b) for a,b in [(x,z),(x+1000,z),(x+1000,z+1000),(x,z+1000)]]))
 dump(qa/'bounds.json',limits)
 src={r['file']:r for z in [0,1000] for r in read(cache/f'sources_1000_{z}.json')}
 assert all(r['available'] for r in src.values())
 dump(qa/'sources.json',list(src.values()))
 j,g=world(0);western=str(j['objs']);del j,g
 current={k:b for k,b in bs.items() if k not in western and not foot(b).is_empty and foot(b).intersects(sh.box(500,-500,1500,1500))}
 print(len(bs),len(current),collections.Counter(b['fn'] for b in current.values()))
 assert all(b['center'][0]>614.4 for b in current.values())
 dump(qa/'inventory.json',[dict(id=k,x=b['center'][0],z=b['center'][1],tile=b['tile'],existing=k in western,grade='B',facade='C') for k,b in bs.items()])
 for k in [0,1]:
  f=suffix(k);f.mkdir(exist_ok=True)
  city=[]
  for b in current.values():
   if int(b['center'][1]>=E)!=k:continue
   b['center'][0]-=D;b['extent'][0]-=D;b['extent'][2]-=D
   for _,q in b['faces']:
    for ring in q:
     for pt in ring:pt[0]-=D
   city.append(b)
  dump(f/'city.json',city)
 print(len(src),'sources')
