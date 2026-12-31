"""Estimate front garden boundaries from building footprints and road distances.
No parcel boundary is claimed as a surveyed cadastral line. Coordinates in metres.
"""
from scenery_grid import *
from wallscan import audit
from scipy.spatial import cKDTree
from collections import defaultdict
import math
def ground(p):
 x,z=p
 return terrain(x,z,H)-(terrain(x,z,HK)/1000 if terrain(x,z,HF)<0 else 0)
def points(mask):
 i,j=np.where(mask)
 return np.column_stack(((j+.5)*.6-614.4,1843.2-(i+.5)*.6))
def inside(P):
 return (np.max(P,axis=1)>500.7)&(np.min(P,axis=1)>-499)&(np.max(P,axis=1)<1499)
def line(a,b,step=.30):
 return np.linspace(a,b,1+max(1,math.ceil(np.linalg.norm(b-a)/step)))
def key(p):
 return ','.join(str(floor(c/153.6)) for c in p)
def flat(p):
 return [round(float(p[0]),3),round(float(ground(p)),3),round(float(p[1]),3)]
def driveway(out):
 # Rasterise into the engine's signed paving mask so shoulders and grass meet it.
 # No floating quads. Split over tile boundaries before the map streams in.
 delta=np.zeros_like(A[1]);count=0
 margins=[]
 for group in out.values():
  for garden in group:
   for row in garden['rows']:
    edges=np.array(row)[:,[0,2]]
    margins.extend(line(edges[0],edges[-1],.12))
 fences=cKDTree(margins)
 for records in out.values():
  for r in records:
   if 'pad' not in r:continue
   pad=np.array(r.pop('pad'))[:,:,[0,2]]
   a,b=pad[0].mean(0),pad[-1].mean(0)
   v=b-a;L=np.linalg.norm(v);v/=L
   half=np.linalg.norm(pad[0,1]-pad[0,0])/2
   rows,cols=np.mgrid[-40:41,-40:41];rows+=round((1843.2-a[1])/.6);cols+=round((a[0]+614.4)/.6)
   P=np.stack([(cols+.5)*.6-614.4-a[0],1843.2-(rows+.5)*.6-a[1]],2)
   along=P@v;across=P@np.array([-v[1],v[0]])
   sd=np.minimum(half-abs(across),np.minimum(along+.62,L-along))
   allow=(sd>-2.50)&(inside((P+a).reshape(-1,2)).reshape(rows.shape))&(A[2,rows,cols]<108)
   rr,cc=rows[allow],cols[allow]
   clearance=fences.query(P[allow]+a)[0]-.51
   value=np.clip(np.round(np.minimum(sd[allow],clearance)*51+127.5),0,255).astype('u1')
   if (value>128).sum()<9:continue
   delta[rr,cc]=np.maximum(delta[rr,cc],value);count+=1
 changed={}
 for k in J['chunks']:
  x,z=map(int,k.split(','));u,v=(x+4)*256,(11-z)*256
  mask=delta[v:v+256,u:u+256].flatten()
  ix=np.flatnonzero(mask>A[1,v:v+256,u:u+256].flatten())
  if not len(ix):continue
  changed[k]=[[int(v[0]),mask[v].tolist()] for v in np.split(ix,np.flatnonzero(np.diff(ix)>1)+1)]
 print('driveways',count,'tiles',len(changed))
 return changed
def lamps(occupied):
 # Waldheimstrasse: follow the southern, sidewalk side of the surveyed road.
 # Keep junctions, footpaths and forest entrances open. Use the blue disc-light mesh.
 groups=defaultdict(list)
 obstacles=cKDTree(trees+parked+fixtures+rails)
 for x0 in np.arange(552,1487,34):
  placed=False
  for dx in [0,-2,2,-5,5,-8,8]:
   x=x0+dx;z=562+.315*(x-979)
   offs=np.arange(-21,22,.15);jj=np.floor((1843.2-z-offs)/.6).astype(int);ii=int((x+614.4)/.6)
   mask=A[:,jj,ii];street=offs[mask[0]>128]
   if len(street)<28 or street[-1]-street[0]>8.7:continue
   walk=offs[(mask[1]>114)&(offs<street[0])&(offs>street[0]-3.4)]
   if len(walk)<4:continue
   for extra in [.58,.91,1.21]:
    P=np.array([x,z+walk[0]-extra])
    if tuple(np.round(P*1.25).astype(int)) in occupied or obstacles.query(P)[0]<1.4:continue
    a,b=int((1843.2-P[1])/.6),int((P[0]+614.4)/.6)
    if np.max(A[:,a,b])>110 or np.max(A[2,a-2:a+3,b-2:b+3])>125:continue
    groups[key(P)].append([26,*flat(P),0,1,1,1]);placed=True;break
   if placed:break
 print('blue lamps',sum(map(len,groups.values())))
 return groups
def run():
 blocks=audit()
 walls=[];out=defaultdict(list);counts=Counter()
 for h in blocks:
  for w in h['R']:walls.extend(line(np.array(w[:2]),np.array(w[2:4])))
 # Exclude every mapped hard surface, entrances, railway, junctions and garden objects.
 wall=cKDTree(walls);objects=cKDTree(trees+parked+fixtures+rails)
 asphalt=points(A[0]>156);road=cKDTree(asphalt)
 paving=cKDTree(points(A.max(0)>116))
 busy=set()
 def cells(p):return {tuple(t) for t in np.round(p*1.25).astype(int)}
 def reserve(p):
  for i,j in cells(p):
   busy.update((i+a,j+b) for a in range(-1,2) for b in range(-1,2))
 for k,env in J['environmentCollision'].items():
  for x,z,*_ in env:reserve(np.array([[x,z]]))
 for h in sorted(blocks,key=lambda t:-t['area']):
  if h['protect'] or not 52<h['area']<490:continue
  C=np.array([h['x'],h['z']])
  if -211<C[0]<-90 and 540<C[1]<790:continue
  d,ix=road.query(C)
  if not 6<d<31:continue
  foot=asphalt[ix]
  cloud=asphalt[road.query_ball_point(foot,9)]
  vals,B=np.linalg.eigh(np.cov(cloud.T))
  if vals[1]<vals[0]*2.7:continue
  u=B[:,1];n=B[:,0]*np.sign((C-foot)@B[:,0])
  if (C-foot)@n<d*.92:continue
  foot=foot+u*((C-foot)@u)
  gaps=line(foot,C)
  clear=wall.query(gaps)[0]
  front=np.argmax(clear<.88)
  if front<10:continue
  at=gaps[front]
  if np.linalg.norm(at-C)>np.sqrt(h['area'])*.87:continue
  seed=int(abs(71*C[0]+83*C[1]));style=seed%5
  half=1.6+.1*(seed%4);height=[1.31,1.04,1.17,1.03,1.22][style]
  best=None
  for delta in np.arange(2.4,6.51,.45):
   O=foot+delta*n
   if (at-O)@n<1.38:break
   # Two independent wings leave a driveway clear even where the private path is not mapped.
   wings=[]
   for sign in [-1,1]:
    V=O+u*sign*half
    W=O+u*sign*min(8.7,math.sqrt(h['area'])*.68)
    ps=line(V,W)
    valid=inside(ps)&(paving.query(ps)[0]>.94)&(objects.query(ps)[0]>1.05)&(wall.query(ps)[0]>1.12)
    limit=0
    for j in range(len(ps)):
     if not valid[j] or cells(ps[j:j+1])&busy:break
     limit=j
    if limit<7:continue
    V,W=ps[0],ps[limit]
    samples=line(V,W,1.75);levels=[ground(p) for p in samples]
    if np.max(np.abs(np.diff(levels)))>.29:continue
    wings.append(samples)
   value=sum(np.linalg.norm(w[0]-w[-1]) for w in wings)-.23*delta
   if wings and (not best or value>best[0]):best=(value,wings,O)
  if not best:continue
  _,wings,O=best
  record={'type':style,'h':height,'rows':[[flat(p) for p in v] for v in wings]}

  counts['gardens'+str(h['zone'])]+=1
  # Quadrilateral driveways follow terrain stations. Stop just at the road margin.
  path=line(foot+.55*n,at-.40*n,.56);ww=half-.22
  strip=np.stack([path-ww*u,path+ww*u],1)
  test=np.vstack([line(l,r,.38) for l,r in strip])
  if (len(path)>4 and inside(test).all() and wall.query(test)[0].min()>.76 and
      objects.query(test)[0].min()>.75 and not cells(test)&busy):
   record['pad']=[[flat(a),flat(b)] for a,b in strip];reserve(test);counts['pads']+=1
  for v in wings:reserve(line(v[0],v[-1]))
  out[key(O)].append(record);counts['runs']+=len(wings)
 print(counts)
 (D/'streets.json').write_text(json.dumps(dict(yards=out,drives=driveway(out),lamps=lamps(busy)),separators=(',',':')))
if __name__=='__main__':run()
