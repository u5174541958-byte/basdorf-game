"""Generate bounded facade patches against unmodified world chunks. Run with python -B."""
from wallscan import *
from collections import defaultdict
from functools import lru_cache
import math
@lru_cache(None)
def terrain(k):
 r=gzip.decompress((D/J['chunks'][k][0]).read_bytes());l=struct.unpack_from('<I',r,4)[0];m=json.loads(r[8:8+l]);b=(8+l+3)&~3
 o,c,t,e,w=m['a']['hg'];B=np.frombuffer(r,'u1',count=c*2,offset=b+o).reshape(2,c).T.copy()
 a=B.view('u2').reshape(w,w).cumsum(axis=0).cumsum(axis=1).astype('u2')
 return m['y']+(a.astype(float)+m['h'])/1000
def ground(x,z):
 a,b=math.floor(x/153.6),math.floor(z/153.6);t=terrain(f'{a},{b}')
 u=x/1.2-a*128;v=128*(1+b)-z/1.2;i=int(u);j=int(v);f=u-i;g=v-j
 A,B,C,D=t[j:j+2,i:i+2].flatten()
 return (A+(B-A)*f+(D-B)*g if f>g else A+(D-C)*f+(C-A)*g) if not ((i+j)%2) else (A+(B-A)*f+(C-A)*g if f+g<1 else D+(C-D)*(1-f)+(B-D)*(1-g))
roads=np.unpackbits(np.fromfile(D/'nav-roads.bin','u1'),bitorder='little').reshape(1024,1024)
rz,rx=np.where(roads);road=np.stack([(rx+.5)*2.4-614.4,1843.2-(rz+.5)*2.4],1)
def ranges(ids):
 a=np.unique(ids);return [[int(t[0]),len(t)] for t in np.split(a,np.flatnonzero(np.diff(a)!=1)+1) if len(t)]
def outside(p):
 return (p[...,0].min(axis=-1)>500.2)|(p[...,2].min(axis=-1)>500.2)
out={};stats=Counter();buildings=audit()
for k in J['chunks']:
 rows=[h for h in buildings if h['k']==k and not h['protect']]
 if not rows:continue
 dest=out[k]={'doors':[]}
 for far in [False,True]:
  p,n,c,u,i,w=decode(k,far);M=n[i[:,0],3];C=p[i].mean(1);trim=outside(p[i])
  assert np.all(i>=0)
  V=C[:,[0,2]]
  patch=dest['far' if far else 'near']={}
  flag=np.zeros(len(p),int)
  for h in rows:
   A=np.array(h['R'])[:,:2];lo=A.min(0);hi=A.max(0)
   ids=np.flatnonzero(trim&(abs(n[i[:,0],1].astype(int).astype('i1').astype(int))<24)&np.isin(M,[0,1,2,7,8,9])&np.all((V>=lo-.2)&(V<=hi+.2),1))
   d=np.roll(A,-1,axis=0)-A;dif=V[ids,None]-A;dist=np.linalg.norm(dif-np.clip((dif*d).sum(-1)/((d*d).sum(-1)+1e-10),0,1)[:,:,None]*d,axis=2).min(1)
   ids=ids[dist<.17];net=abs(h['x']+160.63)<.15 and abs(h['z']-633.7)<.3
   if not len(ids):continue
   at=108 if h['main']==2 else 110 if h['main']==7 else 109
   flag[i[ids]]=at
   if net:
    Q=C-[-153.26,0,655.605];X=Q[:,0]*.947-Q[:,2]*.32;Z=Q[:,0]*.32+Q[:,2]*.947
    mask=(abs(X)<11.1)&(Z> -46.6)&(Z<.5)&trim
    patch['hide']=ranges(np.flatnonzero(mask&np.isin(M,[32,64])))
    flag[i[mask&(M==3)]]=118
    flag[i[mask&(M==2)&(Z>-.1)]]=109
    flag[i[mask&(M==2)&(C[:,1]>3.6)]]=111
    if not far:stats['netto']=len(ids)
   if far:continue
   stats['walls'+str(h['zone'])]+=1
   if h['windows'] or net:continue
   # Face the nearest drivable strip. Pick a full-height rectangular side with enough space.
   center=(hi+lo)/2;near=road[np.argmin(np.sum((road-center)**2,axis=1))]
   best=-99;pick=None
   for idx in ids:
    pts=p[i[idx]];q=pts[:,[0,2]];N=n[i[idx,0],:3].view('i1').astype(float)[[0,2]];N/=max(.01,np.linalg.norm(N))
    a,b=np.unravel_index(np.argmax(np.linalg.norm(q[:,None]-q,axis=2)),(3,3))
    L=np.linalg.norm(q[a]-q[b]);mid=(q[a]+q[b])/2
    if L<1.32 or max(pts[:,1])-min(pts[:,1])<1.6:continue
    grade=ground(*mid);top=max(pts[:,1])
    if top-grade<1.78:continue
    look=near-mid;score=N@look/max(1,np.linalg.norm(look))+.08*min(L,4)-.025*abs(L-4)
    if score>best:best=score;pick=[*mid,*N,L,grade,top-grade]
   if pick:
    seed=int(abs(h['x']*173+h['z']*31));row=[*np.round(pick,4),int(h['area']),at,seed%997]
    dest['doors'].append(row);stats['entries'+str(h['zone'])]+=1
  # Only assign a material to a complete connected patch of wall triangles.
  for attempt in range(500):
   mixed=i[np.ptp(flag[i],axis=1)>0]
   if not len(mixed):break
   flag[mixed]=flag[mixed].min(axis=1)[:,None]
  for mat in np.unique(flag):
   if mat:patch[int(mat)]=ranges(np.flatnonzero(flag==mat))
  # no vertex of the protected quadrant, including shared buffers, may be changed
  assert not np.any((flag!=0)&(p[:,0]<=500)&(p[:,2]<=500))
  assert not np.any(np.ptp(flag[i],axis=1))
for k,hs in J['surveyBuildings'].items():
 for h in hs:
  if not h['id'].isdigit():continue
  t=max(h['walls'],key=lambda t:math.hypot(t[2]-t[0],t[3]-t[1]));a,z,b,v,g,Y,H=t;mid=[(a+b)/2,(z+v)/2]
  N=np.array([v-z,a-b]);L=np.linalg.norm(N);N/=L
  if N@(mid-np.array(h['walls'])[:,:2].mean(0))<0:N=-N
  y=ground(*mid);out.setdefault(k,{'doors':[]})['doors'].append([*mid,*N,L,y,min(Y,H)-y,16,110,15]);stats['survey']+=1
print(stats)
(D/'fronts.json').write_text(json.dumps(out,separators=(',',':')))
