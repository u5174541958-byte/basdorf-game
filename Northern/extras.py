"""Secondary evidence only. Preserve unconfirmed sites in the register, not as invented buildings."""
from native import *
from shapely import contains_xy
def evidence():
 out=[];unresolved=[]
 for el in ET.parse(cache/f'GebaeudeBauwerk_{x0}_{z0}.xml').findall('.//{*}GebaeudeBauwerk'):
  id=el.findtext('{*}oid');src=id[:16]
  if any(b['id']==src for b in city):continue
  rings=el.findall('.//{*}exterior//{*}posList')
  if not rings:continue
  p=local(*np.fromstring(rings[0].text,sep=' ').reshape(-1,2).T)
  poly=Polygon(p);x,z=poly.centroid.coords[0]
  if not poly.intersects(bounds):continue
  a,b,c,d=poly.bounds
  xx,zz=np.meshgrid(np.arange(a,c,.2),np.arange(b,d,.2))
  m=contains_xy(poly.buffer(-.5),xx,zz);xx=xx[m];zz=zz[m]
  if not len(xx):continue
  h=raster('bdom')[np.clip(((1500-zz)*5).astype(int),0,4999),np.clip(((500+xx)*5).astype(int),0,4999)]-62
  lo=groundY(x,z)
  med=float(np.median(h));fn=next((t.text for t in el if t.text and re.fullmatch(r'\d{5}_\d{4}',t.text)),'')
  if b<E or med-lo<1.6 or fn.startswith('51001') or len(rings)>1 or np.percentile(h,85)-np.percentile(h,15)>3:
   unresolved.append([id,x,z,fn,round(med-lo,2),round(float(np.percentile(h,99)-lo),2)]);continue
  # Fit to inner samples in bDOM, excluding outlying returns.
  sel=abs(h-med)<.85
  co=np.linalg.lstsq(np.c_[xx[sel]-x,zz[sel]-z,np.ones(sum(sel))],h[sel],rcond=None)[0]
  top=(p-[x,z])@co[:2]+co[2]
  if src=='DEBBAL600000cls5':
   # LoD1 solid embedded in the official archive. No semantic LoD2 surfaces for this footprint.
   with zipfile.ZipFile(cache/'lod2_33394-5842.zip') as arc:
    e=ET.fromstring(arc.read(next(n for n in arc.namelist() if n.endswith('gml'))))
    q=e.find('.//{*}Building[@{http://www.opengis.net/gml}id="'+src+'"]')
    polys=[]
    for r in q.findall('.//{*}lod1Solid//{*}LinearRing'):
     g=np.fromstring(' '.join(t.text for t in r),sep=' ').reshape(-1,3)
     polys.append(np.c_[local(*g[:,:2].T)[:,0],g[:,2]-62,local(*g[:,:2].T)[:,1]])
    if polys:
     faces=[['WallSurface' if np.ptp(g[:,1])>.1 else ('RoofSurface' if g[0,1]>lo+1 else 'GroundSurface'),[g.tolist()]] for g in polys]
     out.append(dict(id=src,tile='LoD1 33394-5842',fn=fn,center=[x,z],faces=faces,extent=list(poly.bounds)));continue
  if min(top)-lo<1.5 or max(top)-lo>9:continue
  ground=np.c_[p[:,0],np.full(len(p),lo),p[:,1]].tolist();roof=np.c_[p[:,0],top,p[:,1]].tolist()
  faces=[['GroundSurface',[ground]],['RoofSurface',[roof]]]
  for i in range(len(p)-1):faces.append(['WallSurface',[[ground[i],ground[i+1],roof[i+1],roof[i],ground[i]]]])
  out.append(dict(id=src,tile='ALKIS + bDOM',fn=fn,center=[x,z],faces=faces,extent=list(poly.bounds)))
 write('unresolved.json',unresolved)
 return out
import re
