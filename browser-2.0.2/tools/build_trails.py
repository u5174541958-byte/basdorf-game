"""Reconstruct the physical trail mask from all streamed chunks in shared world space.
Run python -B tools/build_trails.py with NumPy, SciPy and @napi-rs/canvas available.
"""
from wallscan import D,J,gzip,json,struct,np,Counter
from scipy import ndimage as nd
import subprocess
from pathlib import Path
from math import floor
from scenery_grid import A,H,HK,HF,terrain,trees,rails,parked
def density(q):
 x,z=np.array(q).T
 return np.histogram2d(1843.2-z,x+614.4,bins=1024,range=[[0,2457.6]]*2)[0].astype('f4')
def ramp(a,l,h):
 t=np.clip((a-l)/(h-l),0,1)
 return t*t*(3-2*t)
def reduce(a,method='max'):
 return getattr(a.reshape(1024,4,1024,4),method)(axis=(1,3)).astype('f4')
raw=subprocess.check_output(['node','-e',"""const {loadImage,createCanvas}=require('@napi-rs/canvas');
loadImage(process.argv[1]).then(im=>{const c=createCanvas(1024,1024).getContext('2d');c.drawImage(im,0,-1024);process.stdout.write(Buffer.from(c.getImageData(0,0,1024,1024).data))})""",str(D/J['detailAtlas'])])
eco=np.frombuffer(raw,'u1').reshape(1024,1024,4)[:,:,1].astype('f4')
wood=nd.gaussian_filter(density(trees),4.5)*100
rail=nd.distance_transform_edt(density(rails)==0)*2.4
car=nd.distance_transform_edt(density(parked)==0)*2.4
dirt=A[2];hard=np.maximum.reduce([A[0],A[1],A[3]])
peak=reduce(dirt);allowed=(dirt>128)&(hard<128)
canopy=nd.gaussian_filter(nd.maximum_filter(eco,7),2)
forest=np.maximum(ramp(canopy,50,157),ramp(wood,2.1,5.1))
width=nd.maximum_filter(peak,3)
large=nd.distance_transform_edt(peak<240)*2.4
# suppress plazas and railway approaches even when they lie under a canopy
gate=nd.gaussian_filter(forest,1.3)*ramp(rail,4,8)*ramp(car,3,7)*ramp(large,2.4,6)
gate*=ramp(nd.maximum_filter(peak,5),95,130)
row,col=np.indices(peak.shape)
X=(col+.5)*2.4-614.4; Z=1843.2-(row+.5)*2.4
gate[(X< -102)&(X> -209)&(Z>575)&(Z<785)]=0
gate[(X< -505)|(X>1505)|(Z< -505)|(Z>1505)]=0
gate[gate<.055]=0
half=np.clip((nd.gaussian_filter(width,1)-127.5)/51+.13,.34,2.5)
coverage=reduce(allowed,'mean')
shade=np.maximum(ramp(canopy,30,225),ramp(wood,3,12))
data=np.stack([gate,half/2.5,coverage,shade],2)
data[nd.maximum_filter(gate,3)==0]=0
(D/'trails.bin').write_bytes(gzip.compress(np.round(data*255).astype('u1').tobytes(),mtime=0))
for i in range(4):
 mask=(X>=-500)&(X<1500)&(Z>=-500)&(Z<1500)&(((X>=500)*2+(Z>=500))==i)&(gate>.45)&(coverage>0)
 print('zone',i,'area m²',round(coverage[mask].sum()*5.76),'mid widths',np.percentile(half[mask],[15,50,85]))
 assert mask.any() and not np.any(mask&(rail<4))

# Place instanced debris on the same triangles as Parts.ground, with a fixed seed.
rng=np.random.default_rng(196)
ii,jj=np.where((dirt>=67)&(dirt<=129)&(hard<89))
rr,cc=ii//4,jj//4
keep=(gate[rr,cc]>.65)&(rail[rr,cc]>7)&(rng.random(len(ii))<.060)
records=bytearray();count=Counter()
for i,j in zip(ii[keep],jj[keep]):
 x=(j+.5)*.6-614.4+rng.uniform(-.135,.135)
 z=1843.2-(i+.5)*.6+rng.uniform(-.135,.135)
 if not (-499<x<1499 and -499<z<1499):continue
 # Small broken branches may sit on the very edge. Ferns sit farther back.
 gap=(127.5-float(dirt[i,j]))/51
 r0=rng.random()
 mi=54 if gap<.19 or r0<.25 else 55 if gap>.61 and r0<.41 else 56 if r0<.60 else 57
 s=rng.uniform(.31,.82) if mi==54 else rng.uniform(.47,1.08)
 if mi==54 and gap<.19:s*=.6
 y=terrain(x,z,H)-(terrain(x,z,HK)/1000 if terrain(x,z,HF)<0 else 0)-(.008 if mi in (54,56) else .022)
 records.extend(struct.pack('<HHhBBB',round((x+500)*25),round((z+500)*25),round(y*200),mi,round(s*160),rng.integers(256)))
 count[mi]+=1
print('edge models:',count)
(D/'trail-edge.bin').write_bytes(gzip.compress(records,mtime=0))
