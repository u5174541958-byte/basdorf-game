"""Three OSM footprints corroborated by DOP20/bDOM. No invented facade openings."""
import json,csv,math
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry.polygon import orient
from scipy.ndimage import map_coordinates
from navigation import world
from prepare import load,cache,data
from refine_world import chunk_manifest
Q=Path('Northern/QA')
W,_=load('osm.json');A=json.loads((Q/'objects.json').read_text())
rgb=np.load(data/'dop.npy',mmap_mode='r');H=np.load(data/'bdom.npy');j,g=world(1)
height=(g('hg').reshape(1025,1025).astype(float)-30000)/1000
def ground(x,z):return map_coordinates(height,[(1843.2-np.array(z))/1.2,(np.array(x)+614.4)/1.2],order=1)
approved=['987285767','1095550054','1132435720']
rows={};report=[];csvrows=[]
for k in approved:
 p,t=next((orient(sh.Polygon(p),1),t) for id,p,t in W if id==k);x,z=p.centroid.coords[0];a,b,c,d=p.bounds
 l,r=np.meshgrid(np.arange(int((a+500)*5),math.ceil((c+500)*5)),np.arange(int((1500-d)*5),math.ceil((1500-b)*5)))
 inside=sh.contains_xy(p.buffer(-.5),(l+.5)/5-500,1500-(r+.5)/5);l,r=l[inside],r[inside];xx=(l+.5)/5-500;zz=1500-(r+.5)/5
 pix=rgb[r,l].astype(float);Y=H[r,l]-62;X=np.c_[xx-x,zz-z,np.ones(len(xx))];v=pix[:,3]<1.4*pix[:,2]+10
 co=np.linalg.lstsq(X[v],Y[v],rcond=None)[0];good=v&(abs(X@co-Y)<.3);co=np.linalg.lstsq(X[good],Y[good],rcond=None)[0];err=abs(X@co-Y)
 assert good.mean()>.9 and np.percentile(err,90)<.2
 def top(x0,z0):return float(np.dot([x0-x,z0-z,1],co))
 pts=np.asarray(p.exterior.coords);lo=ground(pts[:,0],pts[:,1])-.12
 assert all(top(a,b)-h>1.5 for (a,b),h in zip(pts,lo))
 road=min(p.distance(sh.LineString(o['path']).buffer(o['width']/2)) for o in A if 'path' in o and o.get('width') and o['kind'] in ['secondary','residential','service','footway','path','rail','track']);assert road>2
 ix,iz=math.floor(x/153.6),math.floor(z/153.6);assert all(math.floor(a/153.6)==ix and math.floor(b/153.6)==iz for a,b in pts)
 rc=np.rint(np.clip(np.median(pix[good,:3],axis=0)[::-1]*1.17+12,49,224)).astype(int).tolist()
 tris=[];walls=[];roofs=[]
 def triangle(P,normal,mat,col):
  P=np.array(P);n=np.cross(P[1]-P[0],P[2]-P[0]);n/=np.linalg.norm(n)
  if n@normal<0:P=P[[0,2,1]];n=-n
  row=[mat,*col,*np.round(n,5).tolist(),*np.round(P.ravel(),4).tolist()]
  tris.append(row);csvrows.append([k,ix,iz,*row])
  return P
 for q in sh.constrained_delaunay_triangles(p).geoms:
  P=[[a,top(a,b),b] for a,b in list(q.exterior.coords)[:3]]
  roofs.append(triangle(P,[0,1,0],4,rc).ravel().tolist())
 for i in range(len(pts)-1):
  a,b=pts[i];c,d=pts[i+1];A0=[a,lo[i],b];B0=[c,lo[i+1],d];A1=[a,top(a,b),b];B1=[c,top(c,d),d];n=[d-b,0,a-c]
  triangle([A0,B0,B1],n,64,[150,150,150]);triangle([A0,B1,A1],n,64,[150,150,150])
  walls.append([a,b,c,d,float(min(lo[i:i+2])),A1[1],B1[1]])
 rows.setdefault(f'{ix},{iz}',[]).append(dict(id=k,tri=tris,walls=walls,roofs=roofs))
 report.append(dict(id=k,x=x,z=z,footprint=pts.tolist(),source='https://www.openstreetmap.org/way/'+k,grade='B footprint, B height/roof tone, D facade neutral',roofRGB=rc,roofCoverage=float(good.mean()),roofP90=float(np.percentile(err,90)),roadClearance=road))
with open('Assets/Data/Zones/0_1/survey_buildings.csv','w') as f:csv.writer(f,lineterminator='\n').writerows(csvrows)
(Q/'survey_buildings.json').write_text(json.dumps(report,indent=2))
p,s,i,n,m=chunk_manifest();m['surveyBuildings']=rows;m['build']='BASDORF 1.6 Buildings';p.write_text(s[:i]+json.dumps(m,separators=(',',':'),ensure_ascii=False)+s[i+n:])
