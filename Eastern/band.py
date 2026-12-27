"""Only the previously empty east apron of 0_1 needs real terrain and objects."""
from native import *
assert zone==2
textures()
meta,get=world(1)
arrays={k:get(k).copy() for k in meta['a']}
m=np.load(data/'gmesh.npz')
for key,v in [('hg',(m['GP']+30)*1000),('hf',m['F']*40),('hk',m['K']*1000)]:
 arrays[key].reshape(1025,1025)[:,-97:]=np.rint(v[:,-97:])
p=arrays['gp'].reshape(-1,3);n=arrays['gn'].reshape(-1,4)
idx=np.where((p[:,0]>=25020)&(p[:,2]>-30720))[0]
i=np.rint((30720-p[idx,2].astype(float))/60).astype(int);j=np.rint((p[idx,0].astype(float)-23040)/60).astype(int)
p[idx,1]=np.rint(yy[i,j]*500)
b,a=np.gradient(yy,1.2);nn=np.stack([-a,np.ones_like(a),b],2);nn/=np.linalg.norm(nn,axis=2)[:,:,None]
n[idx,:3]=np.rint(nn[i,j]*120);n[idx,3]=(m['F'][i,j]<0)
for c in meta['cells']:
 if c[1]>450:
  lo,count=c[5];v=p[arrays['gi'][lo:lo+count],1]/500
  c[3][1]=min(c[3][1],float(v.min())-.5);c[3][4]=max(c[3][4],float(v.max())+.5)
models=meta['models'];rng=random.Random(826);extra=collections.defaultdict(list);cc=collections.defaultdict(list);items=[]
for kind in ['trees','shrubs']:
 for ix,row in enumerate(load(kind+'.json')):
  x,z,h=row[:3];r=row[3] if len(row)>3 else min(.94,h*.65)
  model=rng.choice((models[9:14] if h>17 else models[5:9] if h<7 else models[:11]) if kind=='trees' else models[14:18])
  y=groundY(x,z)
  extra[model['name']].append([x,y-.06,z-Z,rng.random()*math.tau,r/model['w'],h/model['h'],r/model['w'],.89,.94,.87,0])
  if kind=='trees':cc[int(z//153.6)].append([x,z-Z,min(.28,h*.011),y-.2,y+h*.63])
  items.append(dict(id='band:'+kind+str(ix),kind=kind[:-1],x=x,z=z,h=h,model=model['name'],grade='C'))
dump(data/'objects.json',items)
rows=[];offset=0
for model in models:
 a=arrays['id'].reshape(-1,11)[model['o']:model['o']+model['n']]
 v=np.concatenate([a,np.array(extra[model['name']]).reshape(-1,11)])
 v=v[np.argsort(np.clip(((v[:,0]+E)/51.2).astype(int),0,23)*24+np.clip(((v[:,2]+E)/51.2).astype(int),0,23),kind='stable')]
 model.update(o=offset,n=len(v));offset+=len(v);rows.append(v)
arrays['id']=np.concatenate(rows).astype('f')
for ix,group in cc.items():
 start=len(arrays['cc'])//5
 arrays['cc']=np.r_[arrays['cc'],np.asarray(group,'f').ravel()]
 meta['objs'].append(['E-band-'+str(ix),'trees','DOP20/bDOM',0,-1,[],[0,0,0],0,0,start,len(group),0,0,9999,60,0,0])
out=Out()
for k,v in arrays.items():out.add(k,v,meta['a'][k][2])
meta['a']=out.a
j=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode();raw=b'BDW1'+struct.pack('<I',len(j))+j
raw+=b'\0'*(-len(raw)%4)+b''.join(out.b)
(new/'world.bytes').write_bytes(gzip.compress(raw,5,mtime=0))
print(len(items),'apron vegetation',flush=True)
packparts()
