"""Worldspace survey data shared by trails and roadside placements."""
from wallscan import D,J,gzip,json,struct,np,Counter
from math import floor
A=np.empty((4,4096,4096),'u1')
H=np.empty((2049,2049),'f4')
HF=np.empty_like(H);HK=np.empty_like(H)
trees=[];rails=[];parked=[];fixtures=[]
for k,chunk in J['chunks'].items():
 r=gzip.decompress((D/chunk[0]).read_bytes());l=struct.unpack_from('<I',r,4)[0]
 m=json.loads(r[8:8+l]);b=(8+l+3)&~3
 def grid(t):
  o,c,d,_,w=m['a'][t]
  return np.frombuffer(r,'u1',count=c*np.dtype(d).itemsize,offset=b+o).reshape(-1,c).T.copy().view(d).reshape(-1,w).cumsum(0).cumsum(1).astype(d)
 x,z=m['c'];u=(x+4)*256;v=(11-z)*256
 a=grid('mk').reshape(4,-1)
 for ch,at,vals in J['eastFixes'].get(k,[])+J['detailFixes'].get(k,[])+[[2,*item] for item in J['surfaceFixes'].get(k,[])]:
  view=a[ch,at:at+len(vals)];view[:]=np.maximum(view,vals)
 A[:,v:v+256,u:u+256]=a.reshape(4,256,256)
 H[v//2:v//2+129,u//2:u//2+129]=m['y']+(grid('hg').astype(float)+m['h'])/1000
 for tag,target in [('hf',HF),('hk',HK)]:
  o,c,t=m['a'][tag]
  target[v//2:v//2+129,u//2:u//2+129]=np.frombuffer(r,t,count=c,offset=b+o).reshape(129,129)
 o,c,t=m['a']['id'];P=np.frombuffer(r,t,count=c,offset=b+o).reshape(-1,11)
 for mi,s,n in m['inst']:
  q=P[s:s+n][:,[0,2]]+[(x+.5)*153.6,(z+.5)*153.6]
  if 14<=mi<=29:fixtures.extend(q)
  if mi<14:trees.extend(q)
  if mi==43:rails.extend(q)
  if 30<=mi<=35:parked.extend(q)
print('Trees, sleepers, parked cars:',len(trees),len(rails),len(parked))
def terrain(x,z,H):
 u=(x+614.4)/1.2;v=(1843.2-z)/1.2;i=floor(u);j=floor(v);f=u-i;g=v-j
 a,b,c,d=H[j:j+2,i:i+2].flatten().astype(float)
 if (i+j)%2==0:
  return a+(b-a)*f+(d-b)*g if f>g else a+(d-c)*f+(c-a)*g
 return a+(b-a)*f+(c-a)*g if f+g<1 else d+(c-d)*(1-f)+(b-d)*(1-g)
