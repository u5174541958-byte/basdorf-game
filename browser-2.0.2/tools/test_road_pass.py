"""Checks patch execution against base raster and every protected cell."""
from scenery_grid import *
from scipy.spatial import cKDTree
from pathlib import Path
R=json.load(open(Path(__file__).parent/'road-inputs/east-routes.json'))
before=A.copy()
runs=J['roadPass']
assert runs==json.load(open(D/'roads-198.json'))
pcount=0
for k,m in runs.items():
 x,z=map(int,k.split(','));u,v=(x+4)*256,(11-z)*256
 for ch,i,values in m:
  assert 0<=ch<4 and 0<=i<65536 and i+len(values)<=65536
  for j,val in enumerate(values,i):
   X=x*153.6+(j%256+.5)*.6;Z=(z+1)*153.6-(j//256+.5)*.6
   assert max(X,Z)>502 and max(X,Z)<1497 and min(X,Z)>-497
   assert 0<=val<=255
   A[ch,v+j//256,u+j%256]=val
   pcount+=1
assert pcount==np.count_nonzero(A!=before)
print('Patch applied exactly:',pcount,'texels in',len(runs),'chunks; none within old zone or seam margin.')
def classify(P,D):
 i=((1843.2-P[:,1])/.6).astype(int);j=((P[:,0]+614.4)/.6).astype(int)
 return D[0,i,j]>128
for w in R:
 if w['id'] not in ['23304896','36130753','23304924']:continue
 points=np.array(w['paths'][0])
 count=0;oldwidth=[];newwidth=[];centres=0
 for a,b in zip(points,points[1:]):
  d=b-a;L=np.linalg.norm(d)
  if L<25:continue
  t=d/L;n=np.array([t[1],-t[0]])
  for along in np.arange(12,L-12,3):
   p=a+t*along
   if max(p)>1490 or min(p)<-490:continue
   q=p+np.arange(-6,6.01,.15)[:,None]*n
   old=classify(q,before);new=classify(q,A)
   if old[len(old)//2]:assert new[len(new)//2],('centreline blocked',w['id'],p)
   oldwidth.append(old.sum()*.15);newwidth.append(new.sum()*.15)
   centres+=1
 print(w['name'],w['id'],'centres',centres,'median asphalt widths',round(float(np.median(oldwidth)),2),round(float(np.median(newwidth)),2))
print('PASS')
