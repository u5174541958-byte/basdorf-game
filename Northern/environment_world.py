"""Place original detail props using existing LGB/OSM scene and physical masks.
All additions not individually surveyed are visual/gameplay grade C.
No buildings, routes, rail lines or original mesh positions are changed.
"""
from pathlib import Path
import math,json,collections,csv,random
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
from navigation import world,rail_mask
from refine_world import chunk_manifest
from environment_assets import create_core
ROOT=Path(__file__).resolve().parents[1];N=2048;E=614.4;S=.6;PS=153.6
rng=random.Random(15027)
counts=collections.Counter();sample_counts=collections.Counter();chunks=collections.defaultdict(list);coll=collections.defaultdict(list);samples=[];accepted=[]
core,MI,CAT=create_core()
def key(x,z):return f'{math.floor(x/PS)},{math.floor(z/PS)}'
def emit(name,x,y,z,yaw=0,sx=1,sy=1,sz=1,grade='C',collision=None,source=''):
 if abs(x)>499.6 or not -499.6<z<1499.6:return False
 vals=[MI[name],round(float(x),3),round(float(y),3),round(float(z),3),round(yaw,4),round(sx,4),round(sy,4),round(sz,4)]
 chunks[key(x,z)].append(vals);counts[name]+=1
 if collision:coll[key(x,z)].append([round(float(x),3),round(float(z),3),round(collision[0],3),round(float(y),3),round(float(y+collision[1]),3)])
 sk=(name,z>614.4)
 if sample_counts[sk]<12:samples.append([name,round(float(x),3),round(float(z),3),grade,source]);sample_counts[sk]+=1
 return True
def pix(x,z,k):return int(math.floor((E+k*2*E-z)/S)),int(math.floor((x+E)/S))
def pos(i,j,k):return (j+.5)*S-E,E+k*2*E-(i+.5)*S
def valid(x,z,k):return abs(x)<499 and (-499<z<614.4 if k==0 else 614.4<=z<1499.0)
def getheight(h,x,z,k):
 u=(x+E)/1.2;v=(E+k*2*E-z)/1.2;i=int(u);j=int(v);f=u-i;g=v-j
 if not 0<=i<1024 or not 0<=j<1024:return -99
 a,b,c,d=h[j,i],h[j,i+1],h[j+1,i],h[j+1,i+1]
 if (i+j)%2==0:return float(a+(b-a)*f+(d-b)*g if f>g else a+(d-c)*f+(c-a)*g)
 return float(a+(b-a)*f+(c-a)*g if f+g<1 else d+(c-d)*(1-f)+(b-d)*(1-g))
def clearance(surf,rail,g,k):
 Z=2*E*k;img=Image.new('L',(N,N));D=ImageDraw.Draw(img)
 def q(x,z):i,j=pix(x,z+Z,k);return j,i
 for x,z,r,y0,y1 in g('cc').reshape(-1,5):
  j,i=q(x,z);rad=(r+.27)/S;D.ellipse((j-rad,i-rad,j+rad,i+rad),fill=255)
 for x,z,u,v,*_ in g('cs').reshape(-1,7):D.line([q(x,z),q(u,v)],fill=255,width=3)
 for x,y,z,a,w,h,d in g('cb').reshape(-1,7):
  c,s=math.cos(a),math.sin(a);D.polygon([q(x+u*w/2*c+v*d/2*s,z-u*w/2*s+v*d/2*c) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],fill=255)
 solid=(np.asarray(img)>0)|(surf==7)|rail
 return ndimage.distance_transform_edt(~solid)*S
def shade_existing(g,j,k):
 ids=g('id').reshape(-1,11);Z=k*2*E
 p=[]
 for m in j['models']:
  if not (m.get('tree') or m['name'].startswith(('shrub','hedge','lamp'))):continue
  rows=ids[m['o']:m['o']+m['n']]
  if len(rows):p.extend((float(x),float(z+Z)) for x,_,z,*_ in rows)
 return cKDTree(np.asarray(p)) if p else None
def zone(k):
 j,g=world(k);Z=2*E*k;surf=np.fromfile(ROOT/f'Assets/Data/Zones/0_{k}/surface.bytes','u1').reshape(N,N)&15
 # Include 1.4 provisional path links in protection (all physical surfaces).
 for link in manifest.get('pathLinks',[]):
  im=Image.new('L',(N,N));D=ImageDraw.Draw(im);D.line([(pix(x,z,k)[1],pix(x,z,k)[0]) for x,z in link['points']],fill=255,width=6)
  surf[(np.asarray(im)>0)&~np.isin(surf,[1,2,3,7])]=4
 rail=rail_mask(k);solid=clearance(surf,rail,g,k);transport=np.isin(surf,[1,2,3,4,6])|rail
 way=ndimage.distance_transform_edt(~transport)*S;road=ndimage.distance_transform_edt(surf!=1)*S
 house=ndimage.distance_transform_edt(surf!=7)*S;h=(g('hg').reshape(1025,1025).astype('f')-30000)/1000
 veg=shade_existing(g,j,k);cs=g('cs').reshape(-1,7);hf=g('hf').reshape(1025,1025).astype('f');hk=g('hk').reshape(1025,1025).astype('f')
 def terrain(x,z):
  a=getheight(h,x,z,k);return a-getheight(hk,x,z,k)/1000 if getheight(hf,x,z,k)<0 else a
 used=collections.defaultdict(list)
 native_idx=g('si');native_mat=g('sn').reshape(-1,4)[:,3].astype('u1')
 def reserved(x,z,r):
  a,b=math.floor(x/4),math.floor(z/4);n=math.ceil((r+2)/4)+1
  return any(math.hypot(x-u,z-v)<r+t for i in range(a-n,a+n+1) for l in range(b-n,b+n+1) for u,v,t in used[i,l])
 def reserve(x,z,r):used[math.floor(x/4),math.floor(z/4)].append((x,z,r))
 def near(x,z,field):
  i,l=pix(x,z,k);return float(field[i,l]) if 0<=i<N and 0<=l<N else 0
 def safe(x,z,r=1.0,kind=(0,5),vegspace=.55):
  if not valid(x,z,k):return False
  i,l=pix(x,z,k)
  return surf[i,l] in kind and solid[i,l]>=r+.35 and way[i,l]>=r+.75 and (veg is None or veg.query([x,z])[0]>=vegspace+r) and not reserved(x,z,r) and max(abs(terrain(x+dx,z+dz)-terrain(x,z)) for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)))<.24
 def placed(name,x,z,r,yaw=0,sx=1,sy=1,sz=1,collision=None,source=''):
  if emit(name,x,terrain(x,z)+.012,z,yaw,sx,sy,sz,collision=collision,source=source):reserve(x,z,r);return True
 # Architectural eaves from real wall collider endpoints. Old photographed houses stay untouched.
 confirmed={r['объект'] for r in csv.DictReader(open(ROOT/'BUILDING_INVENTORY.csv',encoding='utf-8-sig'),delimiter=';') if r['внешний вид подтверждён снимком']=='да'} if k==0 else set()
 for o in j['objs']:
  if o[1]!='building' or o[4]<0 or o[0] in confirmed:continue
  cx,_,cz=o[6];cz+=Z
  if not valid(cx,cz,k):continue
  wall=cs[o[7]:o[7]+o[8]]
  if len(wall)<3:continue
  # Candidate horizontal eaves at residential scale, outward from footprint.
  eaves=[]
  for x0,z0,x1,z1,y0,ya,yb in wall:
   x0,x1,z0,z1,ya,yb=map(float,(x0,x1,z0+Z,z1+Z,ya,yb));dx=x1-x0;dz=z1-z0;L=math.hypot(dx,dz)
   if not 2.8<L<21 or abs(ya-yb)>.06:continue
   mx,mz=(x0+x1)/2,(z0+z1)/2;gy=terrain(mx,mz)
   if not 2.1<ya-gy<8.2:continue
   nx,nz=-dz/L,dx/L
   if (mx-cx)*nx+(mz-cz)*nz<0:nx,nz=-nx,-nz
   # Only add where the wall borders unbuilt ground; do not hang in another building.
   if near(mx+nx*.8,mz+nz*.8,surf)==7 or near(mx+nx*1.1,mz+nz*1.1,surf)==7:continue
   eaves.append((L,mx,mz,nx,nz,dx/L,dz/L,ya))
  if not eaves:continue
  eaves.sort(reverse=True)
  base=j['cells'][o[4]][0];indices=np.concatenate([native_idx[a:a+b] for a,b in o[5]])+base
  has_metal=bool(np.any(native_mat[indices]==66))
  for L,mx,mz,nx,nz,dx,dz,top in ([] if has_metal else eaves[:2]):
   if emit('env_gutter',mx+nx*.103,top-.045,mz+nz*.103,math.atan2(dx,dz),1,1,L,source=o[0]):
    # Pipe just inside the corner, aligned to wall rather than floating in yard.
    ux=mx+dx*(L/2-.20)+nx*.09;uz=mz+dz*(L/2-.20)+nz*.09;gy=terrain(ux,uz)
    if 2.0<top-gy<8.5:emit('env_downpipe',ux,gy+.06,uz,0,1,top-gy-.12,1,source=o[0])
  # Garden props on the actual grass/paved courtyard fringe, not newly invented houses.
  if rng.random()>.60:continue
  L,mx,mz,nx,nz,dx,dz,top=eaves[0]
  # Mailbox and bin: keep off paved traffic and away from existing obstacles.
  for name,r,rad,hh in [('env_bin',.47,.31,.82),('env_mailbox',.38,.19,1.31)]:
   if rng.random()>(.78 if name=='env_bin' else .58):continue
   for off in (2.1,2.7,3.3,4.0):
    x=mx+nx*off+dx*min(L*.32,2.4);z=mz+nz*off+dz*min(L*.32,2.4)
    if safe(x,z,r,kind=(0,),vegspace=.32) and near(x,z,road)<23:
     placed(name,x,z,r,math.atan2(nx,nz),collision=(rad,hh),source=o[0]);break
  if rng.random()<.30 and 4.8<L<17:
   for off in (3.0,4.0,5.0):
    x=mx+nx*off;z=mz+nz*off
    if safe(x,z,1.65,kind=(0,),vegspace=.5):
     # Keep deck thin and level on a gently sloped yard.
     y=terrain(x,z)
     if max(abs(terrain(x+dx*a+nx*b,z+dz*a+nz*b)-y) for a in (-1.25,1.25) for b in (-1.35,1.35))>.085:continue
     yaw=math.atan2(nx,nz)
     emit('env_deck',x,y+.015,z,yaw,2.6,1,2.8,source=o[0]);emit('env_garden_set',x,y+.09,z,yaw,collision=(1.27,.95),source=o[0]);reserve(x,z,1.7);break
 # Topographically plausible roadside equipment. Raster road fringes, no invented road.
 # Choose verge only when road edge is 1.3–2.5m away and no foot/cycle surface exists.
 edge=(road>=1.2)&(road<=4.2)&np.isin(surf,[0,5])&(solid>.65)&(way>=1.10)
 # Select rural verges (away from buildings); no posts in dense residential pavements.
 edge &= house>12
 # Main road only: northern OSM secondary paths, southern approximate raster of Prenzlauer Strasse.
 if k==1:
  corridor=Image.new('L',(N,N));draw=ImageDraw.Draw(corridor)
  for o in json.loads((ROOT/'Northern/QA/objects.json').read_text()):
   if o.get('kind')=='secondary':draw.line([(pix(x,z,k)[1],pix(x,z,k)[0]) for x,z in o['path']],fill=255,width=26)
  edge &= np.asarray(corridor)>0
 else:edge &= False # no reliable old-side road classification outside the already mapped scenery
 for i in range(10,N-10,2):
  for l in range(10,N-10,2):
   if not edge[i,l]:continue
   x,z=pos(i,l,k)
   if not valid(x,z,k) or reserved(x,z,20) or (veg is not None and veg.query([x,z])[0]<1.4):continue
   if not safe(x,z,.23,kind=(0,5),vegspace=.3):continue
   # Facing direction roughly parallel to the local raster edge.
   dy=road[i+2,l]-road[i-2,l];dx=road[i,l+2]-road[i,l-2];yaw=math.atan2(dy,dx)
   placed('env_reflector',x,z,.5,yaw,collision=(.10,1.02),source='verge raster; estimated')
   reserve(x,z,20)
 # Flush cast cover only on flat mapped asphalt, with no claimed utility location.
 for i in range(12,N-12,31):
  for l in range(12,N-12,31):
   if surf[i,l]!=1 or solid[i,l]<1 or house[i,l]>35 or rng.random()>.65:continue
   x,z=pos(i,l,k)
   if not valid(x,z,k) or reserved(x,z,2) or np.any(surf[i-1:i+2,l-1:l+2]!=1):continue
   if max(abs(terrain(x+dx,z+dz)-terrain(x,z)) for dx,dz in ((.35,0),(-.35,0),(0,.35),(0,-.35)))>.035:continue
   placed('env_manhole',x,z,.4,rng.random()*math.tau,source='decorative; utility not surveyed')
 # Existing north bus stop pole, not a second pole: add H and timetable to original sign.
 if k==1:
  x,z=151.1511,1498.2418
  emit('env_busstop',x,terrain(x,z),z,source='OSM node 3509649764; overlay to existing sign, style estimated')
 # Existing forest/open ground, distributed by local ecological mask and measured obstacles.
 forest=(surf==5);forestD=ndimage.distance_transform_edt(~forest)*S
 for i in range(5,N-5,10):
  for l in range(5,N-5,10):
   if surf[i,l] not in (0,5) or rng.random()>.49:continue
   x,z=pos(i,l,k);x+=rng.uniform(-1.3,1.3);z+=rng.uniform(-1.3,1.3)
   if not valid(x,z,k):continue
   a,b=pix(x,z,k)
   if surf[a,b]==5 or (forestD[a,b]<5 and house[a,b]>7):
    n=rng.choices(['env_fern','env_moss','env_branch','env_tussock'],[.47,.20,.10,.23])[0]
   elif house[a,b]>12 and (way[a,b]<8 or rng.random()<.07):n='env_tussock'
   else:continue
   r=.30 if n!='env_branch' else .62;sc=rng.uniform(.65,1.22)
   if safe(x,z,r,vegspace=.10):
    placed(n,x,z,r,rng.random()*math.tau,sc,sc,sc,source='classified land cover; decorative')
 # Caps on the endpoints of actual northern mapped fence spans, no new boundary.
 if k==1:
  seen=set()
  for o in j['objs']:
   if o[1]!='fence':continue
   for x,z,u,v,y0,a,b in cs[o[7]:o[7]+o[8]]:
    for X,Z0,Y in ((x,z,a),(u,v,b)):
     Z0+=Z;token=(round(float(X),1),round(float(Z0),1))
     if token in seen or not valid(X,Z0,k) or not .65<Y-terrain(X,Z0)<1.6:continue
     seen.add(token);emit('env_fencecap',X,Y-.02,Z0,source=o[0])
 print('zone',k,'counts',dict(counts),flush=True)

p,s,i,n,manifest=chunk_manifest()
for k in (0,1):zone(k)
# Coordinates remain in same 128 source parts. All geometry is one reusable model set.
assert all(k in manifest['chunks'] for k in chunks)
manifest['core']=core;manifest['environment']={k:v for k,v in sorted(chunks.items())};manifest['environmentCollision']={k:v for k,v in sorted(coll.items())};manifest['build']='BASDORF 1.5 Environment'
p.write_text(s[:i]+json.dumps(manifest,ensure_ascii=False,separators=(',',':'))+s[i+n:])
report={'counts':dict(counts),'total':sum(counts.values()),'colliders':sum(map(len,coll.values())),'parts':len(chunks),'source':'Existing LGB/OSM masks and colliders; new appearance grade C except existing geometry retained','samples':samples}
(ROOT/'Northern/QA/environment_1_5.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print({k:v for k,v in report.items() if k!='samples'})
