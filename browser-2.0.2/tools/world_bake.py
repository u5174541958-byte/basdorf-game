"""Run after world_check.cjs. Analyse the unwrapped 2 km world, including the streaming border.
Dependencies: Python 3, numpy, scipy, Pillow. No network. All binaries are regenerated from the same source."""
from wallscan import D,J,struct,Path,gzip,json,np,rings,Counter
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from io import BytesIO
from PIL import Image
import sys,csv,math
root=Path(sys.argv[1])
def load(key):return json.loads((root/(key+'.json')).read_text())
def save(key,item):(root/(key+'.json')).write_text(json.dumps(item,separators=(',',':')))
def verify(b):
 with Image.open(BytesIO(b)) as img:
  img.load()
  assert min(img.size)>0
  return img.size
def section(b):
 n=struct.unpack_from('<I',b,4)[0];m=json.loads(b[8:8+n]);ptr=(8+n+3)&~3
 def get(k):
  off,n,t,*rest=m['a'][k]
  return np.frombuffer(b,t,count=n,offset=ptr+off)
 return m,get
def points(x,z,s=1.2):
 return ((1843.2-z)/s-.5,(x+614.4)/s-.5)
def sample(a,x,z,s=1.2):
 return nd.map_coordinates(a.astype('f4',copy=False),points(x,z,s),order=1,mode='nearest')
def draw(poly,a,value):
 # Centre sample each scanline, fill pairs using even/odd winding.
 r,c=points(poly[:,0],poly[:,1])
 r1,c1=np.roll(r,1),np.roll(c,1)
 for j in range(max(0,math.ceil(r.min())),min(len(a),math.ceil(r.max()))):
  at=(r<=j)^(r1<=j)
  y=np.sort(np.ceil(c[at]+(c1[at]-c[at])*(j-r[at])/(r1[at]-r[at])).astype(int))
  for u,v in zip(y[::2],y[1::2]):
   if v>0 and u<len(a):
    row=a[j,max(u,0):v];np.maximum(row,value,out=row)
A=np.zeros((4096,4096,4),'u1');H=np.full((2049,2049),np.nan,'f4');roof=np.zeros((2048,2048),'f4')
images=0;buildings=[]
for k,files in J['chunks'].items():
 m,get=section(gzip.decompress((D/files[0]).read_bytes()))
 x,z=m['c'];u=(4+x)*256;v=(11-z)*256
 A[v:v+256,u:u+256]=np.fromfile(root/(k+'.mask'),'u1').reshape(256,256,4)
 elev=get('hg').view('u1').reshape(2,-1).T.copy().view('u2').reshape(129,129).cumsum(0).cumsum(1).astype('u2')
 H[v//2:v//2+129,u//2:u//2+129]=m['y']+(elev.astype(float)+m['h'])/1000
 W=get('cs').reshape(-1,7)+([(x+.5)*153.6,(z+.5)*153.6]*2+[m['y']]*3)
 for R in rings(W):
  p=R[:,:2];a,b=(p.min(0)+p.max(0))*.5;high=R[:,5:].max();height=high-R[:,4].min()
  area=.5*abs(np.sum(p[:,0]*np.roll(p[:,1],1)-p[:,1]*np.roll(p[:,0],1)))
  if height>=2.05 and area>8 and min(np.ptp(p,axis=0))>1.7:
   draw(p,roof,high+15);buildings.append((a,b,area,height,p))
 for key,size in [('wb',512),('wr',256)]:
  assert verify(get(key).tobytes())==(size,size);images+=1
assert np.isfinite(H).all()
tex=(D/J['tex'][0]).read_bytes();n=struct.unpack_from('<I',tex)[0];ti=json.loads(tex[4:n+4])
for name,val in ti.items():
 if isinstance(val,list):
  at,s,t=val;verify(tex[4+n+at:4+n+at+s]);images+=1
for fn in D.rglob('*'):
 if fn.suffix in ('.png','.webp','.jpg'):verify(fn.read_bytes());images+=1
print('Image decodes',images,'structures',len(buildings),'terrain range',H.min(),H.max())
L=load('data');C=load('collision')
X=np.array([l[2:] for l in L if l[1]]);m,x,y,z,yaw,sx,sy,sz=X.T
R=np.array([i[1:] for i in C]);tr=cKDTree(R[:,:2]);dist,ind=tr.query(X[:,[1,3]])
play=(x>=-500)&(x<1500)&(z>=-500)&(z<1500);zone=2*(x>=500)+(z>=500)
a=np.array([sample(A[:,:,n],x,z,.6) for n in range(4)]).T
over=y-nd.map_coordinates(H,[(1843.2-z)/1.2,(x+614.4)/1.2],order=1,mode='nearest')
# Require centre to be on the paved surface by a substantial margin, not just touching its edge.
hard=(a[:,0]>135)|(a[:,1]>138)|(a[:,2]>138)|(a[:,3]>143)
onRoof=sample(roof,x,z)>0
inside=np.zeros(len(x),bool)
loc=cKDTree(X[:,[1,3]])
for X0,Z0,area,hh,p in buildings:
 ids=np.array(loc.query_ball_point([X0,Z0],np.max(np.hypot(p[:,0]-X0,p[:,1]-Z0))))
 if not len(ids):continue
 u=x[ids,None];v=z[ids,None]
 a0,b0=p.T;a1,b1=np.roll(p,1,axis=0).T
 q=np.logical_xor.reduce(((b0>v)!=(b1>v))&(u<(a1-a0)*(v-b0)/(b1-b0+1e-14)+a0),axis=1)
 t=np.clip(((u-a0)*(a1-a0)+(v-b0)*(b1-b0))/((a1-a0)**2+(b1-b0)**2+1e-14),0,1)
 depth=np.hypot(u-a0-t*(a1-a0),v-b0-t*(b1-b0)).min(1)
 inside[ids[q&(depth>.16)]]=True
tree=m<14;bush=(m>=14)&(m<18);hedge=(m==18)|(m==19);brush=(m>=54)&(m<=57)
for name,typ in [('tree',tree),('shrub',bush),('hedge',hedge),('brush',brush),('lamps',(m>=23)&(m<=29)),('cars',(m>=30)&(m<36))]:
 use=typ&play
 print(name,'count',use.sum(),'inside',sum(use&inside),'on pavement',sum(use&hard),'floating',sum(use&(over>.17)),'levels',np.round(np.percentile(over[use],[0,10,50,90,100]),3),'large',sum(use&(np.maximum(sx,sz)>2.0)))
# Restrict corrections to ordinary in-ground vegetation, leaving tub plants, poles, lighting
# and ornamental hedge walls with their own segment colliders alone.
road=(a[:,0]>134)|(a[:,2]>134)|(a[:,3]>139)
paved=a[:,1]>=138
bad=play&(over<=.13)&(over>=-.25)&(((tree|bush|brush)&(inside|road|paved))|(hedge&road))&~(tree&(sy<.25)&~road)
# Tiny individual pieces of landscaping on a paved square are not through-traffic hazards.
bad&=~(bush&(np.maximum(sx,sz)<.45)&~road&~inside)
# Hand-built beds fronting the two northern yards. Only in-ground shrubs have
# fixed offsets here. The three trees in raised boxes keep their designed height.
grade=play&bush&(x>=-156.3)&(x<=-143.3)&(z>=1272.9)&(z<1313)&~hard&~inside&((over>.17)|(over<-.30))&~bad
# Classify ambiguous results for field review without resizing ornamental hedges
# or deleting the shrubs on shelves, masonry or raised planters.
review=[]
for i in np.flatnonzero(play&(tree|bush|hedge|brush)&~bad&~grade&(inside|hard|(over>.17)|(over<-.3))):
 flags=[]
 if inside[i]:flags.append('footprint')
 if hard[i]:flags.append('paving')
 if over[i]>.17:flags.append('above')
 if over[i]<-.3:flags.append('below')
 review.append([int(zone[i]),int(m[i]),round(float(x[i]),3),round(float(z[i]),3),round(float(over[i]),3),'+'.join(flags)])
with open(root/'review.csv','w') as file:
 w=csv.writer(file);w.writerow(['zone','model','x','z','base_minus_ground_m','reason']);w.writerows(review)
print('Review',len(review),Counter(i[-1] for i in review))
# One tree can have a physics proxy. Only move exact correspondences in the same sector.
chunks=[r[0] for r in L if r[1]]
safe=nd.maximum_filter(A.max(axis=2),size=3)<126
built=nd.maximum_filter(roof,5)>0
blocked=nd.maximum_filter(roof,3)>0
taken=cKDTree(X[(tree|((m>=23)&(m<=35))|(m==43))&~bad][:,[1,3]])
fixes={}; changes=[]; moved=[]
def key(a,b):return [int(np.floor(a*100+.5)),int(np.floor(b*100+.5))]
def apply(i,act,offset):
 k=chunks[i];xx,zz=key(x[i],z[i]);r=fixes.setdefault(k,{'v':[],'c':[]})
 r['v'].append([int(m[i]),xx,zz,*offset])
 if tree[i] and dist[i]<.012:
  j=ind[i];a,b=key(*R[j,:2]);rc=fixes.setdefault(C[j][0],{'v':[],'c':[]})
  rc['c'].append([a,b,*offset])
 changes.append([int(zone[i]),k,int(m[i]),xx/100,zz/100,act,'grade' if act=='grade' else 'structure' if inside[i] else 'road/trail' if road[i] else 'paving',*offset])
for i in np.flatnonzero(grade):
 delta=round(float(-over[i]-.043),4)
 apply(i,'grade',[0,delta,0])
 y[i]+=delta
for i in np.flatnonzero(bad):
 if not tree[i]:
  apply(i,'omit',[]);continue
 # Grounded trunks only. Avoid moving one into an adjacent lot or across a tile edge.
 if dist[i]<.35 and dist[i]>=.012:continue
 c,r=math.floor((x[i]+614.4)/.6),math.floor((1843.2-z[i])/.6)
 opts=[]
 for j in range(r-5,r+6):
  for k in range(c-5,c+6):
   u=(k+.5)*.6-614.4;v=1843.2-(j+.5)*.6
   d=math.hypot(x[i]-u,z[i]-v)
   if not .36<d<3.2 or not safe[j,k] or blocked[j//2,k//2] or not (-499<u<1499 and -499<v<1499):continue
   if math.floor(u/153.6)!=math.floor(x[i]/153.6) or math.floor(v/153.6)!=math.floor(z[i]/153.6):continue
   if taken.query([u,v])[0]<1.27 or tr.query([u,v])[0]<.68:continue
   if any(math.hypot(u-p,v-q)<1.47 for p,q in moved):continue
   e=float(nd.map_coordinates(H,[[(1843.2-v)/1.2],[(u+614.4)/1.2]],order=1)[0])-.063
   if abs(e-y[i])>.44:continue
   opts.append((d+abs(e-y[i])*2.5+int(built[j//2,k//2]),u,v,e))
 if not opts:apply(i,'omit',[]);continue
 _,u,v,e=min(opts);moved.append((u,v))
 shift=[round(float(f),4) for f in [u-x[i],e-y[i],v-z[i]]]
 apply(i,'move',shift)
 x[i]=u;z[i]=v;y[i]=e
print('Clearance',Counter((r[0],r[5],r[6]) for r in changes),'proxies',sum(len(p['c']) for p in fixes.values()))
grid=load('grid')
for g in grid:
 u,v=g['x'],g['z'];g.update(zone=int(2*(u>=500)+(v>=500)),fixes=0)
 r,c=points(u,v,.6);g['paved_pixels']=int(np.sum(A[round(r)-20:round(r)+21,round(c)-20:round(c)+21,:].max(axis=2)>128))
 h=sample(H,u+np.linspace(-12.5,12.5,11)[None,:]+np.zeros((11,1))-.6,v+np.linspace(-12.5,12.5,11)[:,None]+np.zeros((1,11))+.6)
 assert np.all(np.isfinite(h));g.update(y_min=round(float(h.min()),3),y_max=round(float(h.max()),3))
for r in changes:
 u,v=r[3:5];idx=int((u+500)//25)+80*int((v+500)//25);grid[idx]['fixes']+=1
for name,head,rows in [('grid',list(grid[0]),[list(g.values()) for g in grid]),('placements',['zone','chunk','model','x','z','action','reason','dx','dy','dz'],[q+['']*(10-len(q)) for q in changes])]:
 with open(root/(name+'.csv'),'w') as f:w=csv.writer(f);w.writerow(head);w.writerows(rows)
summary=dict(load('report'),images=images,footprints=len(buildings),cells=len(grid),heights=121*len(grid),manual=len(review),changes=len(changes),treesMoved=len(moved),graded=int(grade.sum()),removed=int(len(changes)-len(moved)-grade.sum()),proxies=sum(len(p['c']) for p in fixes.values()),zones=[sum(c[0]==i for c in changes) for i in range(4)])
save('summary',summary)
if '--bake' not in sys.argv:sys.exit()
(D/'clearance-1928.json').write_text(json.dumps(fixes,separators=(',',':')))
# Raster of local horizons, ground contact, canopy and occupancy. +Z is north.
# This is sampled by the terrain and reflective materials without a screen-sized FBO.
core,_=section(gzip.decompress((D/J['core'][0]).read_bytes()))
crowns=np.zeros_like(roof);bases=np.zeros_like(roof)
valid=~bad.copy()
for i in np.where(tree&bad)[0]:
 valid[i]=any(abs(x[i]-u)<.001 and abs(z[i]-v)<.001 for u,v in moved)
for i in np.flatnonzero((tree|bush|hedge)&valid):
 j,k=points(x[i],z[i]);j,k=round(j),round(k)
 if not (0<=j<2048 and 0<=k<2048):continue
 height=core['models'][int(m[i])]['h']*sy[i]
 if tree[i]:crowns[j,k]=max(crowns[j,k],min(59,y[i]+height+15))
 bases[j,k]=max(bases[j,k],.88 if tree[i] else .61)
tops=nd.maximum_filter(crowns,3)
tops=np.maximum(tops,nd.maximum_filter(crowns,5)*.79)
terrain=(H[:-1,:-1]+H[1:,1:])*.5+15
block=roof>0;leaf=tops>np.maximum(roof,terrain)
around=nd.gaussian_filter(block.astype('f4'),1.65)*.92+nd.gaussian_filter(leaf.astype('f4'),3.35)*.79
ao=np.clip(around*.69+nd.gaussian_filter(bases,.66)*1.45,0,1)
surface=np.maximum.reduce([roof,tops,terrain])
bake=np.zeros((2048,2048,4),'u1')
bake[:,:,0]=np.rint(np.clip(surface*4.,0,255))
bake[:,:,1]=np.rint(ao*127)*2
bake[:,:,2]=np.where(leaf,255,np.where(block,132,0))
bake[:,:,3]=np.rint(np.clip(terrain*4.,0,255))
(D/'horizon-1928.bin').write_bytes(gzip.compress(bake.tobytes(),compresslevel=5,mtime=0))
print(summary['changes'],summary['zones'],summary['treesMoved'])
