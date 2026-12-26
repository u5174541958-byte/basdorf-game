"""Download intersecting grids only. Keep the originals and retrieval metadata outside the project."""
from frame import *
import subprocess,hashlib,zipfile,concurrent.futures,xml.etree.ElementTree as ET,json,os
from shapely.geometry import Polygon,box
cache=Path(os.environ.get('BASDORF_CACHE',root.parent/'geo-cache'));cache.mkdir(exist_ok=True,parents=True)
x0,z0=map(int,os.environ.get('CENTER','0,1000').split(','))
corners=[(x0+x,z0+z) for x,z in [(-500,-500),(500,-500),(500,500),(-500,500)]]
area=Polygon([trans(*p) for p in corners]); a,b,c,d=area.bounds
tiles=[f'33{i}-{j}' for i in range(int(a//1000),int(c//1000)+1) for j in range(int(b//1000),int(d//1000)+1) if area.intersection(box(1000*i,1000*j,1000*i+1000,1000*j+1000)).area>0]
paths=dict(lod2='3d_gebaeude/lod2_gml',dgm='dgm/tif',dop='dop/rgbi_tif',bdom='bdom/tif')
jobs={f'{k}_{t}.zip':f'https://data.geobasis-bb.de/geobasis/daten/{p}/{k}_{t}.zip' for k,p in paths.items() for t in tiles}
lo,la=np.array([geo(*p) for p in corners]).T
osm=f'osm_{x0}_{z0}.xml'
jobs[osm]=f'https://api.openstreetmap.org/api/0.6/map?bbox={lo.min()-.00055:.7f},{la.min()-.0004:.7f},{lo.max()+.00055:.7f},{la.max()+.0004:.7f}'
for k in ('GebaeudeBauwerk','Nutzung'):
 jobs[f'{k}_{x0}_{z0}.xml']=f'https://isk.geobasis-bb.de/ows/alkis_vereinf_wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=ave:{k}&bbox={int(a)},{int(b)},{int(c)+1},{int(d)+1},urn:ogc:def:crs:EPSG::25833'
def fetch(name):
 dest=cache/name
 if dest.exists():return
 tmp=dest.with_suffix('.tmp');hdr=dest.with_suffix('.http')
 try:
  subprocess.run(['curl','-fLsS','--max-time','210','--retry','3','--retry-delay','3','-A','BasdorfOpenMap/1.0','-D',str(hdr),'-o',str(tmp),jobs[name]],check=True)
  if name.endswith('.zip'):
   with zipfile.ZipFile(tmp) as z:
    if z.testzip():raise ValueError('CRC error')
  else:
   if ET.parse(tmp).getroot().tag.split('}')[-1] not in ('osm','FeatureCollection'):raise ValueError('WFS unavailable')
  tmp.replace(dest);print(name,dest.stat().st_size,flush=True)
 except Exception as exc:print(name,str(exc)[:65],flush=True)
def metadata():
 rows=[]
 for name,url in jobs.items():
  p=cache/name; h=p.with_suffix('.http')
  row=dict(file=name,url=url,available=p.exists())
  if p.exists():
   row['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
   if h.exists():row['headers']=[s for s in h.read_text(errors='ignore').splitlines() if s.lower().startswith(('last-modified:', 'date:','etag:'))]
   if name.endswith('.zip'):row['files']={i.filename:list(i.date_time[:3]) for i in zipfile.ZipFile(p).infolist()}
  rows.append(row)
 (cache/f'sources_{x0}_{z0}.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':
 print(tiles,flush=True)
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(fetch,jobs))
 metadata()
