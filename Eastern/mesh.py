from native import *
def cell(x,z):return np.clip(((x+E)/CS).astype(int),0,23)*24+np.clip(((z+E)/CS).astype(int),0,23)
def grid(out):
 y=raster('Y');f=np.load(data/'gmesh.npz')['F']
 j,i=np.indices(y.shape,dtype='i')
 p=np.stack([60*i-30720,np.rint(y*500),30720-60*j],2).reshape(-1,3).astype('i2')
 b,a=np.gradient(y,1.2);n=np.stack([-a,np.ones_like(a),b],2)
 n=np.c_[np.rint(n.reshape(-1,3)*(120/np.linalg.norm(n,axis=2).reshape(-1,1))), (f<0).ravel()].astype('i1')
 u=(j[:-1,:-1]*1025+i[:-1,:-1]).ravel()
 g=np.array([u,u+1,u+1026,u,u+1026,u+1025]).T
 odd=(i[:-1,:-1]+j[:-1,:-1]).ravel()%2==1
 g[odd,2]=u[odd]+1025;g[odd,3]=u[odd]+1
 if zone==0:
  # Conform the first column to the original split kerb edge, including height breaks.
  e=A['gp'].reshape(-1,3)[A['gi'].reshape(-1,3)]
  e=e[(e[:,:,0]==30720).sum(1)==2];e=e[e[:,:,0]==30720].reshape(-1,2,3).copy();e[:,:,0]=-30720
  sections=collections.defaultdict(list)
  for q in e:
   l,r=sorted(q.tolist(),key=lambda a:-a[2])
   if l[2]>r[2]:sections[(30720-l[2])//60].append((l,r))
  strip=[];extra=[];norm=[]
  for h in range(1024):
   a=h*1025+1;last=None
   for l,r in sorted(sections[h],key=lambda t:-t[0][2]):
    v=len(p)+len(extra);extra.extend([l,r]);norm.extend([n[a],n[a+1025]])
    strip.append([a,v+1,v])
    if last is not None and l!=last:strip.append([a,v,v-1])
    last=r
   assert last and last[2]==30660-60*h,h
   strip.append([a,a+1025,v+1])
  p=np.concatenate([p,np.array(extra,'i2')]);n=np.concatenate([n,np.array(norm,'i1')])
  g=np.concatenate([g[u%1025!=0].reshape(-1,3),np.array(strip,'i')])
 else:g=g.reshape(-1,3)
 t=p[g].mean(1);c=cell(t[:,0]/50,t[:,2]/50);order=np.argsort(c,kind='stable')
 g=g[order];c=c[order];R={}
 for v in range(576):
  l,h=np.searchsorted(c,[v,v+1]);vtx=p[g[l:h].ravel()]/[50,500,50]
  R[v]=(int(l*3),int((h-l)*3),*vtx.min(0).tolist(),*vtx.max(0).tolist())
 out.add('gp',p,'i2');out.add('gn',n,'i1');out.add('gi',g,'u4')
 return R
def finish(W,labels):
 export.ground_arrays=grid
 export.export(W,str(data/'static.gz'),dict(start=J['start'],car=J['car'],build=J['build'],streets=labels))
 meta,arrays=chunks.read(data/'static.gz');M=copy.deepcopy(J['models']);offset=0;rows=[]
 for m in M:
  v=np.asarray(W.inst[m['name']],np.float32).reshape(-1,10);v=v[np.argsort(cell(v[:,0],v[:,2]),kind='stable')]
  r=np.zeros((len(v),11),np.float32);r[:,:7]=v[:,:7];s=v[:,7:]/255;r[:,7:10]=s*(s*(s*.305+.68)+.0125);rows.append(r)
  m.update(o=offset,n=len(v));offset+=len(v)
 out=Out()
 for k,a in arrays.items():out.add(k,a,meta['a'][k][2])
 for k in ['mp','mn','mu','mc','mi']:out.add(k,A[k],J['a'][k][2])
 out.add('id',np.concatenate(rows),'f4')
 meta.update(models=M,a=out.a)
 j=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode();raw=b'BDW1'+struct.pack('<I',len(j))+j
 raw+=b'\0'*(-len(raw)%4)+b''.join(out.b)
 (new/'world.bytes').write_bytes(gzip.compress(raw,5,mtime=0))
 packparts()
