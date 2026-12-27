"""BASDORF 1.4 browser detail pass. Works from committed BDW1 and OSM audit only.
No new survey claims. Source geometry and existing colliders are preserved.
The four old-side footpath links are provisional gameplay connections.
"""
from pathlib import Path
import json,re,math,heapq,collections,gzip,struct,hashlib
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
from navigation import world,rail_mask,PALETTE
ROOT=Path(__file__).resolve().parents[1]; B=ROOT/'browser'; E=614.4; S=.6; N=2048
Q=ROOT/'Northern/QA'
ROUTES=json.loads((Q/'objects.json').read_text())
routes=[o for o in ROUTES if o.get('kind') in ('path','track','footway','cycleway','service','residential','secondary')]
FOUR={'25271487','77687375','1195274207','1450203975'}
def px(x,z,k):return (x+E)/S-.5,(E+k*2*E-z)/S-.5
def xy(j,i,k):return (j+.5)*S-E,E+k*2*E-(i+.5)*S
def linepts(p,step=.5):
 p=np.asarray(p);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 t=np.linspace(0,d[-1],max(2,math.ceil(d[-1]/step)+1))
 return np.stack([np.interp(t,d,p[:,i]) for i in (0,1)],1)
def raster_line(im,points,k,width):
 d=ImageDraw.Draw(im);q=[px(*p,k) for p in points];w=max(1,round(width/S));d.line(q,fill=255,width=w,joint='curve')
 for x,y in (q[0],q[-1]):d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255)
def sdf(a):return ndimage.distance_transform_edt(a)-ndimage.distance_transform_edt(~a)
def read_zone(k):
 j,g=world(k);d=ROOT/f'Assets/Data/Zones/0_{k}'
 im=lambda n:np.asarray(Image.open(d/n).convert('RGB')).copy()
 return j,g,np.fromfile(d/'surface.bytes','u1').reshape(N,N)&15,im('classes_1.png'),im('classes_2.png'),np.asarray(Image.open(d/'ground_colour.jpg').resize((N,N),Image.Resampling.BILINEAR)).copy()

def obstacle(j,g,k,surface):
 # Protect every existing solid wall, post, footprint, rail and box in the old overlap.
 im=Image.new('L',(N,200));D=ImageDraw.Draw(im);Z=2*E*k
 for x,z,r,y0,y1 in g('cc').reshape(-1,5):
  if z+Z<490 or z+Z>616:continue
  x,y=px(x,z+Z,k);r=(r+.7)/S;D.ellipse((x-r,y-r,x+r,y+r),fill=255)
 for x,z,u,v,y0,a,b in g('cs').reshape(-1,7):
  if max(z,v)+Z<490 or min(z,v)+Z>616:continue
  D.line([px(x,z+Z,k),px(u,v+Z,k)],fill=255,width=4)
 for x,y,z,a,w,h,d in g('cb').reshape(-1,7):
  if z+Z<490 or z+Z>616:continue
  c,s=math.cos(a),math.sin(a);P=[px(x+u*w/2*c+v*d/2*s,z+Z-u*w/2*s+v*d/2*c,k) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
  D.polygon(P,fill=255)
 solid=np.asarray(im)>0
 solid|=ndimage.binary_dilation(surface[:200]==7,iterations=3)
 solid|=ndimage.binary_dilation(rail_mask(k)[:200],iterations=3)
 return solid

def route_link(start,heading,solid,surface):
 # A* in the existing technical band, nearest reachable mapped surface.
 # Route search uses a 1.2m grid with clearance on both sides.
 blocked=solid.reshape(100,2,1024,2).any((1,3))
 sg=surface[:200].reshape(100,2,1024,2)
 goals=np.isin(sg,[1,2,3,4]).any((1,3))&~blocked
 goals[:5]=False;goals[95:]=False
 for x in range(1024):
  if abs(xy(x*2,0,0)[0])>498:blocked[:,x]=True
 # start 2m south from shared seam in direction of existing north line
 p=np.asarray(start)-heading*2.;j,i=px(*p,0);a=(max(0,min(99,int(i//2))),max(0,min(1023,int(j//2))))
 if blocked[a]:
  yy,xx=np.where(~blocked[max(0,a[0]-2):a[0]+3,a[1]-3:a[1]+4]);assert len(yy),a
  q=np.argmin((yy-2)**2+(xx-3)**2);a=(max(0,a[0]-2)+int(yy[q]),a[1]-3+int(xx[q]))
 dist=ndimage.distance_transform_edt(~goals)
 cost={a:0.};parent={};heap=[(float(dist[a]),0.,a)];end=None
 while heap:
  _,g,p=heapq.heappop(heap)
  if g!=cost[p]:continue
  if goals[p]:end=p;break
  i,j=p
  for di,dj in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
   u,v=i+di,j+dj
   if not(0<=u<95 and 0<=v<1024) or blocked[u,v] or (di and dj and (blocked[u,j] or blocked[i,v])):continue
   n=(u,v);ng=g+math.hypot(di,dj)
   if ng<cost.get(n,1e9):cost[n]=ng;parent[n]=p;heapq.heappush(heap,(ng+dist[n],ng,n))
 assert end is not None, start
 q=[end]
 while q[-1]!=a:q.append(parent[q[-1]])
 q=q[::-1]
 # simplify only if line of sight doesn't run across obstacles
 def clear(a,b):
  t=np.linspace(0,1,1+max(abs(a[0]-b[0]),abs(a[1]-b[1]))*3)
  i=np.rint(a[0]+t*(b[0]-a[0])).astype(int);j=np.rint(a[1]+t*(b[1]-a[1])).astype(int)
  return not blocked[i,j].any()
 keep=[q[0]];n=0
 while n<len(q)-1:
  u=n+1
  while u+1<len(q) and clear(q[n],q[u+1]):u+=1
  keep.append(q[u]);n=u
 p=[tuple(start)]+[xy(j*2+.5,i*2+.5,0) for i,j in keep]
 return p

def decode_grid(raw,head,base,key):
 o,c,t,e,w=head['a'][key];assert t=='u1' and e=='g'
 d=np.frombuffer(raw,'u1',c,base+o).reshape(-1,w).astype('i4')
 return (d.cumsum(0).cumsum(1)&255).astype('u1')
def chunk_manifest():
 p=B/'index.html';s=p.read_text();i=s.index('if(!window.__noboot)start(')+len('if(!window.__noboot)start(');m,n=json.JSONDecoder().raw_decode(s[i:]);return p,s,i,n,m

def main():
 zones=[read_zone(k) for k in (0,1)]
 p,s,i,manifest_len,m=chunk_manifest()
 orig=[z[2].copy() for z in zones]
 masks=[Image.new('L',(N,N)) for k in range(2)]
 mainroad=Image.new('L',(N,N));other=Image.new('L',(N,N))
 solid=obstacle(*zones[0][:2],0,zones[0][2]);links=[];paths=[]
 for o in routes:
  if o['kind']=='secondary':raster_line(mainroad,o['path'],1,o['width']+1.5)
  elif o['kind'] not in ('path','footway','track','cycleway'):raster_line(other,o['path'],1,o['width']+11)
  if o['id'].split(':')[1] not in FOUR:continue
  pts=o['path'];pts=pts if abs(pts[0][1]-E)<.01 else pts[::-1];assert abs(pts[0][1]-E)<.01
  q=np.array(pts[1])-pts[0];q/=np.linalg.norm(q)
  line=route_link(pts[0],q,solid,zones[0][2])
  raster_line(masks[0],line,0,o['width']);raster_line(masks[1],pts,1,o['width'])
  links.append(dict(id=o['id'],grade='C: gameplay-only southern connection, northern OSM retained',points=np.round(line,3).tolist(),length_m=round(sum(math.dist(a,b) for a,b in zip(line,line[1:])),1)))
  paths.append(o)
 print('links',[(x['id'],x['length_m']) for x in links],flush=True)
 # Narrow path corrections are applied to the real packed surface masks before GPU upload
 # and to the physical surface/grass lookup generated from those masks.
 patch={}
 changes=[]
 land=[];far=[];height=[]
 for k,(j,g,surf,T1,T2,base) in enumerate(zones):
  pm=np.asarray(masks[k])>0
  # Preserve mapped buildings, rails, and existing stronger asphalt / paved surfaces.
  pm &= (surf!=7)
  pm &= ~rail_mask(k)
  d=sdf(pm)
  dst=np.uint8(np.clip(128+np.clip(d,-12,12)*12,0,255))
  # Fill only within the actual route corridor and its blend fringe.
  edits=(d>=-3)&(dst>T1[:,:,2])&~np.isin(surf,[1,2,3,7])
  changes.append(int(edits.sum()))
  T1[:,:,2]=np.where(edits,dst,T1[:,:,2])
  new=(T1[:,:,2]>128)&~np.isin(surf,[1,2,3,7])&pm
  surf[new]=4
  # Recompute actual patch rows by partition; runs encode row offset, values as integer array.
  for xx in range(8):
   for zz in range(8):
    r=(7-zz)*256;c=xx*256;a=edits[r:r+256,c:c+256];v=T1[r:r+256,c:c+256,2]
    if not a.any():continue
    runs=[]
    for y in range(256):
     inds=np.flatnonzero(a[y])
     for b in np.split(inds,np.where(np.diff(inds)>1)[0]+1):
      if len(b):runs.append([y*256+int(b[0]),v[y,b].tolist()])
    patch[f'{xx-4},{zz+8*k-4}']=runs
  # Real open-land classifier: large connected grass regions far from hard surfaces,
  # built footprints and forest. No invented farm type or crop rows.
  hard=np.isin(surf,[1,2,3,4,7]);wood=(surf==5)
  op=(surf==0)&(ndimage.distance_transform_edt(~(hard|wood))>16)
  cc,num=ndimage.label(op);counts=np.bincount(cc.ravel());valid=counts>=int(5000/(S*S));valid[0]=False
  fields=ndimage.gaussian_filter(valid[cc].astype('f'),5)
  forest=ndimage.gaussian_filter(wood.astype('f'),4)
  # Near and distant appearance use same physical palette and corrected masks.
  q=base.astype('f')/255;lin=q*q*(q*.305+.68)+q*.0125
  def st(a,e):return np.clip((a+e)/(2*e),0,1)
  d1=(T1.astype('f')/255-.5)*5;d2=T2.astype('f')/255
  a=st(d1[:,:,0],.5);c=st((d2[:,:,0]-.5)*5,.5)*(1-a);v=st(d1[:,:,1],.5)*(1-a)*(1-c);l=st(d1[:,:,2],1.5)*(1-a)*(1-c)*(1-v);w=1-a-c-v-l
  if k:
   z=E+2*E-(np.arange(N)+.5)*S;f=np.clip((z-E)/28,0,1);f=f*f*(3-2*f);gain=1-f[:,None]*(1-(a*.66+c*.66+v*.54+l*.57+w*.66));lin*=gain[:,:,None]
  target=a[:,:,None]*[.227,.231,.239]+c[:,:,None]*[.254,.258,.254]+v[:,:,None]*[.22,.216,.202]+l[:,:,None]*[.175,.172,.163]+w[:,:,None]*[.11,.156,.056]
  blend=(a*.8+c*.65+v*.65+l*.60+w*.32)[:,:,None];lin=lin*(1-blend)+target*blend
  # Material mean: same class palette, with grass/forest darkening.
  grey=(lin@np.array([.3,.5,.2]))[:,:,None]
  L=a[:,:,None]*(lin*.28+grey*.72)*.675+c[:,:,None]*(lin*.4+grey*.6)*.76+v[:,:,None]*lin*.80+l[:,:,None]*lin*.85
  f=d2[:,:,1:2];gr=lin*np.array([1.075,1.025,.965])*.80;fo=lin*.24+np.array([.105,.078,.045])*.7
  L+=w[:,:,None]*(gr*(1-f)+fo*f);L*=.55+.45*d2[:,:,2:3]
  # Eliminate stretched pixels outside the surveyed rectangle, not inside it.
  X=(np.arange(N)+.5)*S-E;Z=E+2*E*k-(np.arange(N)+.5)*S
  outside=np.maximum(np.maximum(np.abs(X[None,:])-500, -505-Z[:,None]),Z[:,None]-1500)
  skirt=np.clip(outside/24,0,1);skirt=skirt*skirt*(3-2*skirt)
  noise=1+.09*np.sin(X[None,:]*.048+Z[:,None]*.039)+.06*np.cos(X[None,:]*.033-Z[:,None]*.061)
  neutral=np.array([.081,.116,.044])*noise[:,:,None]
  L=L*(1-skirt[:,:,None])+neutral*skirt[:,:,None]
  fields*=1-skirt;forest*=1-skirt
  xx=np.linspace(0,1,4097);yy=xx*xx*(xx*.305+.68)+xx*.0125;srgb=np.interp(np.clip(L,0,1),yy,xx);far.append(Image.fromarray(np.uint8(np.round(srgb*255))).resize((512,512),Image.Resampling.BOX))
  # Height is real terrain sampled from the packed height raster, range -10..+12m.
  h=(g('hg').reshape(1025,1025).astype('f')-30000)/1000
  hm=np.array(Image.fromarray(h).resize((512,512),Image.Resampling.BILINEAR))
  henc=np.uint8(np.clip(np.round((hm+10)/22*255),0,255))
  fr=np.array(Image.fromarray(np.uint8(fields*255)).resize((512,512),Image.Resampling.BOX));wo=np.array(Image.fromarray(np.uint8(forest*255)).resize((512,512),Image.Resampling.BOX))
  land.append(Image.fromarray(np.stack([fr,wo,henc],2)))
  print('zone',k,'field area m2',int((fields>.5).sum()*S*S),'paths edits',changes[-1],flush=True)
 # One texture packs three continuous atlases; 512x3072, low GPU memory and no new per-chunk meshes.
 mark=np.asarray(mainroad)>0;mark&=~(np.asarray(other)>0)
 # Exact distance to the recorded road centreline, not a jagged raster edge.
 coords=(np.arange(512)+.5)*2*E/512-E
 X,Z=np.meshgrid(coords,E+2*E-(np.arange(512)+.5)*2*E/512)
 distance=np.full((512,512),8.,dtype='f')
 for o in routes:
  if o['kind']!='secondary':continue
  for a,b in zip(o['path'],o['path'][1:]):
   dx,dz=b[0]-a[0],b[1]-a[1];L=dx*dx+dz*dz
   if L<1e-8:continue
   t=np.clip(((X-a[0])*dx+(Z-a[1])*dz)/L,0,1)
   distance=np.minimum(distance,np.hypot(X-a[0]-t*dx,Z-a[1]-t*dz))
 encoded=np.uint8(np.round(distance/8*255))
 effect=[]
 for k in (0,1):
  a=np.asarray(masks[k])>0;mk=mark if k else np.zeros((N,N),bool)
  im=np.stack([np.uint8(mk)*255,np.uint8(a)*255,np.zeros((N,N),'u1')],2)
  e=np.array(Image.fromarray(im).resize((512,512),Image.Resampling.BOX));e[:,:,2]=encoded if k else 255
  effect.append(Image.fromarray(e))
 atlas=Image.new('RGB',(512,3072))
 for n,imgs in enumerate([far,land,effect]):
  atlas.paste(imgs[1],(0,n*1024));atlas.paste(imgs[0],(0,n*1024+512))
 atlas.save(B/'basdorf-detail.webp',lossless=True,method=6)
 # Unified minimap reflects the same new surface classification (including both sides).
 original=Image.open(B/'basdorf-map.webp').convert('RGB')
 maprgb=np.asarray(original).copy()
 for k,zone in enumerate(zones):
  surf=zone[2];new=(surf==4)&(orig[k]!=4);y=(1-k)*N;maprgb[y:y+N][new]=PALETTE[4]
 Image.fromarray(maprgb).save(B/'basdorf-map.webp',lossless=True,method=6)
 m['build']='BASDORF 1.4';m['detailAtlas']='basdorf-detail.webp';m['surfaceFixes']=patch
 m['pathLinks']=links
 p.write_text(s[:i]+json.dumps(m,ensure_ascii=False,separators=(',',':'))+s[i+manifest_len:])
 # Audit actual route centerline samples before/after, from classified packed surface.
 rows=[];missing0=missing1=0
 for o in routes:
  coords=linepts(o['path'],1.)
  counts=[]
  for ss in (orig,[z[2] for z in zones]):
   result=[]
   for x,z in coords:
    k=int(z>=E);u,v=px(x,z,k);c=int(ss[k][int(np.clip(round(v),0,N-1)),int(np.clip(round(u),0,N-1))]);result.append(c not in (0,5,7))
   counts.append(sum(result))
  rows.append(dict(id=o['id'],kind=o['kind'],length_m=o['length'],samples=len(coords),before=counts[0],after=counts[1]))
 report=dict(pathLinks=links,patchParts=len(patch),pixels=changes,routeCoverage=rows,routeCount=len(routes),routeLength_m=round(sum(o['length'] for o in routes),2))
 (Q/'refinement.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
 print('patch parts',len(patch),'atlas', (B/'basdorf-detail.webp').stat().st_size,flush=True)
if __name__=='__main__':main()
