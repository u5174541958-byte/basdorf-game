"""Convert the official rasters and vector extracts to a reusable metric cache."""
from get import *
import cv2,collections
from shapely.geometry import LineString,Polygon
cv2.setNumThreads(3)
data=cache/f'work{x0}_{z0}';data.mkdir(exist_ok=True)
def write(key,ob):(data/key).write_text(json.dumps(ob,ensure_ascii=False,default=lambda v:v.tolist()))
def load(key):return json.loads((data/key).read_text())
def raster(kind,n):
 dst=data/(kind+'.npy')
 if dst.exists():return
 a=np.zeros((n,n,4) if kind=='dop' else (n,n),np.uint8 if kind=='dop' else np.float32)
 u=(np.arange(n)+.5)*1000/n-500
 ok=np.zeros((n,n),np.uint8)
 for tile in tiles:
  with zipfile.ZipFile(cache/f'{kind}_{tile}.zip') as f:
   name=next(s for s in f.namelist() if s.endswith('.tif'))
   step,_,_,_,E,N=map(float,f.read(name[:-3]+'tfw').split())
   assert step==(1. if kind=='dgm' else .2)
   im=cv2.imdecode(np.frombuffer(f.read(name),np.uint8),-1)
   if kind=='dop':assert im.shape[2]==4
   for j in range(0,n,160):
    e,t=trans(x0+u,z0-u[j:j+160,None])
    i=(e-E)/step;k=(N-t)/step
    m=(i>=-.5)&(k>=-.5)&(i<im.shape[1]-.5)&(k<im.shape[0]-.5)
    if not m.any():continue
    a[j:j+160][m]=cv2.remap(im,i.astype('f'),k.astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[m]
    ok[j:j+160][m]=1
 assert ok.min() and np.isfinite(a).all() and (kind=='dop' or 0<a.min()<a.max()<300)
 print(kind,a.shape,a.min(),a.max(),flush=True)
 np.save(dst,a)
def vectors():
 r=ET.parse(cache/osm)
 tags=lambda w:{t.get('k'):t.get('v') for t in w.findall('tag')}
 nd={v.get('id'):local(*utm(float(v.get('lon')),float(v.get('lat')))).round(4) for v in r.findall('node')}
 ways=[];nodes=[]
 for w in r.findall('way'):
  t=tags(w);p=[nd[q.get('ref')] for q in w.findall('nd')]
  if len(p)>1 and any(k in t for k in ('highway','railway','amenity','barrier','building','landuse','natural','leisure','surface')):ways.append([w.get('id'),p,t])
 for w in r.findall('node'):
  t=tags(w)
  if t:nodes.append([w.get('id'),nd[w.get('id')],t])
 write('osm.json',[ways,nodes])
def city():
 B={}; seen=0; domain=box(x0-500,z0-500,x0+500,z0+500)
 for tile in tiles:
  with zipfile.ZipFile(cache/f'lod2_{tile}.zip') as f:
   for file in f.namelist():
    if not file.endswith('.gml'):continue
    r=ET.fromstring(f.read(file))
    assert 'ETRS89_UTM33' in r.find('.//{*}Envelope').get('srsName')
    for b in r.iterfind('.//{*}Building'):
     bid=b.get('{http://www.opengis.net/gml}id')
     if bid in B:seen+=1;continue
     faces=[];foot=[]
     for s in b.iter():
      typ=s.tag.split('}')[-1]
      if typ not in ('WallSurface','RoofSurface','GroundSurface','ClosureSurface','OuterCeilingSurface','OuterFloorSurface'):continue
      for pol in s.findall('.//{*}Polygon'):
       rings=[]
       for ring in pol.findall('.//{*}LinearRing'):
        pts=np.fromstring(' '.join(t.text for t in ring if t.tag.split('}')[-1] in ('pos','posList')),sep=' ').reshape(-1,3)
        if len(pts)<4:continue
        assert np.all((pts[:,0]>300000)&(pts[:,0]<500000)) and np.all(pts[:,1]>5800000)
        x,z=local(*pts[:,:2].T).T
        rings.append(np.c_[x,pts[:,2]-62,z].round(4))
       if not rings:continue
       if typ=='GroundSurface':foot.append(rings[0][:,[0,2]])
       faces.append([typ,rings])
     if not faces:continue
     pts=np.concatenate(foot or [q[0][:,[0,2]] for k,q in faces])
     lo=pts.min(0);hi=pts.max(0)
     if not domain.intersects(box(*lo,*hi)):continue
     B[bid]=dict(id=bid,tile=tile,fn=b.findtext('.//{*}function',''),center=(lo+hi)/2,faces=faces,extent=[*lo,*hi])
 write('city.json',list(B.values()));print('CityGML',len(B),seen)
if __name__=='__main__':
 vectors();city()
 for k,n in [('dgm',1000),('bdom',5000),('dop',5000)]:raster(k,n)
