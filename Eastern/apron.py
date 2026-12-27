"""Repair paths across x=500 in the SW overlap. Keep pre-existing buildings and roads."""
from source import *
from refine_world import chunk_manifest
p,s,i,n,m=chunk_manifest()
d=zones/'0_0'
def backup(name):
 dest=cache/('south17_'+name)
 if not dest.exists():dest.write_bytes((d/name).read_bytes())
 return dest
a=np.fromfile(backup('surface.bytes'),'u1').reshape(2048,2048)
t=np.array(Image.open(backup('classes_1.png')))
m['eastFixes']={}
for ch in [0,1,2]:
 draw=np.zeros_like(a)
 for key,g in [('57742353',2),('59996494',2),('1301087609',0),('747176648',1)]:
  if g!=ch:continue
  l=sh.LineString(ws[key][0]).intersection(sh.box(496,-502,615,614.4))
  for path in sh.get_parts(l):
   pts=np.rint((np.array(path.coords)*[1,-1]+E)/.6-.5).astype('i')
   cv2.polylines(draw,[pts],False,1,4 if ch==1 else 2)
 dist=cv2.distanceTransform(draw,2,5)-cv2.distanceTransform(1-draw,2,5)
 allow=~np.isin(a&15,[1,2,3,7])
 v=np.uint8(np.clip(128+dist*12,0,255))
 use=allow&(dist>=-3)&(v>t[:,:,ch])
 t[:,:,ch][use]=v[use];a[(draw==1)&allow]=[1,3,4][ch]
 for z in range(-4,4):
  sl=np.s_[(3-z)*256:(4-z)*256,-256:]
  idx=np.flatnonzero(use[sl])
  for b in np.split(idx,np.where(np.diff(idx)>1)[0]+1):
   if len(b):m['eastFixes'].setdefault('3,'+str(z),[]).append([ch,int(b[0]),v[sl].flat[b].tolist()])
a.tofile(d/'surface.bytes');Image.fromarray(t).save(d/'classes_1.png')
p.write_text(s[:i]+json.dumps(m,ensure_ascii=False,separators=(',',':'))+s[i+n:])
