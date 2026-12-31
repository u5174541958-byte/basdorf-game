import gzip,struct,numpy as np,json
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parents[1]/'dist'
J=json.loads((D/'index.html').read_text().split('if(!window.__noboot)start(')[1].split('})')[0]+'}')
def decode(k,far=False):
 file=J['chunks'][k][3 if far else 0];r=gzip.decompress((D/file).read_bytes());l=struct.unpack_from('<I',r,4)[0];m=json.loads(r[8:8+l]);b=(8+l+3)&~3
 def arr(key):
  o,c,t,*a=m['a'][key]
  if not c:return np.empty((0,a[1]),int) if len(a)>1 else np.array([],dtype=int)
  if not a:return np.frombuffer(r,t,count=c,offset=b+o)
  v=np.frombuffer(r,'u1',count=c*np.dtype(t).itemsize,offset=b+o).reshape(-1,c).T.copy()
  if a[0]=='d':
   z=v.view('u2').reshape(a[1],-1).T.astype(int);return np.cumsum((z>>1)^-(z&1),axis=0).astype('i2')
  if a[0]=='p':return v.reshape(a[1],-1).T.copy()
  d=v.view(t).reshape(-1).astype(int);return np.cumsum(d==0)-(d==0)-d
 x,z=(np.array(m['c'])+.5)*153.6;y=m['y'];p=arr('sp')/200+[x,y,z];N=arr('sn');C=arr('sc');U=arr('su');I=arr('si').reshape(-1,3)
 for i,t,*co in J['roof01'].get(file,[]):N[i,3]=t;C[i,:3]=co
 W=np.zeros((0,7)) if far else arr('cs').reshape(-1,7)+[x,z,x,z,y,y,y]
 return p,N,C,U,I,W
def rings(W):
 R=[]
 for w in W:
  if len(R) and np.linalg.norm(w[:2]-R[-1][2:4])>.04:R=[]
  R.append(w)
  if np.linalg.norm(w[2:4]-R[0][:2])<.04:
   if len(R)>2:yield np.array(R)
   R=[]
def audit():
 out=[]
 for k in J['chunks']:
  p,n,c,u,i,w=decode(k)
  if not len(w):continue
  C=p[i].mean(1);m=n[i[:,0],3];vt=(abs(n[i[:,0],1].astype(int))<22)
  for R in rings(w):
   A=R[:,:2];lo=A.min(0);hi=A.max(0);center=(lo+hi)/2
   x,z=center
   if x< -500 or x>1500 or z< -500 or z>1500:continue
   area=.5*abs(np.dot(A[:,0],np.roll(A[:,1],1))-np.dot(A[:,1],np.roll(A[:,0],1)))
   if area<3 or np.max(R[:,5:])-R[:,4].min()<1.7:continue
   zone=2*int(x>=500)+int(z>=500)
   mask=vt&np.all((C[:,[0,2]]>lo-.3)&(C[:,[0,2]]<hi+.3),axis=1)
   ids=np.flatnonzero(mask);V=C[ids][:,[0,2]]
   d=R[:,2:4]-A;dif=V[:,None]-A;dist=np.linalg.norm(dif-np.clip((dif*d).sum(-1)/((d*d).sum(-1)+1e-10),0,1)[:,:,None]*d,axis=2).min(1)
   ids=ids[dist<.17];M=m[ids];wall=ids[(M<3)|(M==7)|(M==8)|(M==9)]
   if len(wall)==0:continue
   out.append(dict(zone=zone,k=k,x=round(x,2),z=round(z,2),area=round(area,1),main=int(Counter(m[wall]).most_common(1)[0][0]),windows=int((M==32).sum()//2),badUV=int((np.ptp(u[i[wall]],axis=1)==0).all(axis=1).sum()),count=len(wall),protect=bool(lo[0]<500 and lo[1]<500),R=R.round(4).tolist()))
 return out
if __name__=='__main__':
 out=audit();json.dump(out,open('/tmp/buildings.json','w'))
 for zone in range(4):
  s=[o for o in out if o['zone']==zone]
  print(zone,len(s),'blank',sum(o['windows']==0 for o in s),'uv',sum(o['badUV']>0 for o in s),'protected',sum(o['protect'] for o in s),Counter(o['main'] for o in s))
