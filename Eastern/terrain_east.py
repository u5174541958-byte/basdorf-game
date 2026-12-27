"""One continuous height and surface field for the east, including the unsurveyed 1.7 buffer."""
from source import *
cv2.setNumThreads(3)
X0=460.8;Z0=1843.2
def sample(name,step=.6,vertices=False):
 x=X0+(np.arange(round((1843.2-X0)/step)+int(vertices))+(0 if vertices else .5))*step
 z=Z0-(np.arange(round(2457.6/step)+int(vertices))+(0 if vertices else .5))*step
 out=[]
 for k in (1,0):
  a=np.load(inputs[k]/(name+'.npy'),mmap_mode='r')
  u,v=np.meshgrid(((x-500)*len(a)/1000-.5).astype('f'),((500+1000*k-z[(z>=500)==k])*len(a)/1000-.5).astype('f'))
  out.append(cv2.remap(a,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
 return np.concatenate(out)
def paint(mask,shape,val):
 for p in sh.get_parts(shape):
  if p.geom_type!='Polygon' or not p.area:continue
  rings=[np.rint(((np.array(r.coords)*[1,-1]+[-X0,Z0])/.6-.5)*16).astype('i') for r in (p.exterior,*p.interiors)]
  cv2.fillPoly(mask,rings,val,shift=4)
def sdf(x):
 m=x.astype('u1');return cv2.distanceTransform(m,2,5)-cv2.distanceTransform(1-m,2,5)
def ch(x):return np.clip(128+sdf(x)*12,0,255).astype('u1')
def im(p):return np.asarray(Image.open(p).convert('RGB').resize((2048,2048))).copy()
def lerp(a,b,t):return a+(b.astype('f')-a)*t
def make():
 K=np.zeros((4096,2304),'u1');home=K.copy();forest=K.copy();main=K.copy()
 for b in bs.values():paint(home,foot(b),1)
 for p,t in ws.values():
  if len(p)<4 or p[0]!=p[-1]:continue
  if t.get('amenity')=='parking':paint(K,sh.Polygon(p),3)
  if t.get('landuse')=='forest' or t.get('natural')=='wood':paint(forest,sh.Polygon(p),1)
 log=[]
 for wid,k,t,w,l in roads():
  surface=t.get('surface','')
  cls=4 if surface in ('dirt','earth','ground','unpaved','gravel','sand','fine_gravel','grass','compacted') else 2 if surface in ('cobblestone','sett') else 3 if surface in ('paving_stones','concrete:plates') else 1 if surface in ('asphalt','concrete','paved') or k in ('residential','living_street','unclassified','tertiary') else 3 if k in ('service','footway') else 4
  a=l.intersection(sh.box(500,-500,1500,1500))
  log.append(dict(id=wid,kind=k,name=t.get('name'),surface=surface,width=w,widthGrade='B' if 'width' in t else 'C',length=round(a.length,2),paths=[list(q.coords) for q in sh.get_parts(a) if q.length]))
  for side in ['left','right']:
   if t.get('sidewalk') in (side,'both'):paint(K,l.offset_curve((w/2+.92)*(1 if side=='left' else -1)).buffer(1.02),3)
  paint(main if cls==1 else K,l.buffer(w/2),cls)
 dump(qa/'routes.json',log)
 K[main>0]=1;K[cv2.dilate(home,np.ones((3,3),'u1'))>0]=0
 # Legacy southern sector already extends 114.4 m beyond the playable square.
 west=[];edges=[]
 for k in [1,0]:
  j,g=world(k)
  edges.append([g(v).reshape(1025,1025)[:,-1].astype('f') for v in ['hg','hf','hk']])
  if k:
   north=[g(v).reshape(1025,1025)[:,-129:].astype('f') for v in ['hg','hf','hk']]
  old=zones/f'0_{k}'
  s=np.fromfile(old/'surface.bytes','u1').reshape(2048,2048)[:,-256:]&15
  west.append(s)
  del j,g
 K[2048:,:256]=np.where(west[1]<5,west[1],0)
 K[:2048,:65]=np.where(west[0][:,:65]<5,west[0][:,:65],0)
 H=sample('dgm',1.2,True)-62
 F=np.zeros_like(H);F[:-1,:-1]=-sdf(K==1)[::2,::2]*.6;F[-1]=F[-2];F[:,-1]=F[:,-2]
 H+=np.clip(1-F/1.8,0,1)*(cv2.GaussianBlur(H,(0,0),1.25)-H)
 kerb=np.clip((1-F)*.65,0,1)*.075
 for c,(q,scale,bias) in enumerate([(H,.001,-30),(F,.025,0),(kerb,.001,0)]):
  a=north[c]*scale+bias
  for i in range(48):
   q[:1025,i]=lerp(a[:,i],q[:1025,i],np.clip((i-32)/16,0,1))
  for i in range(13):
   q[1024-i,:129]=lerp(q[1024-i,:129],a[-1],(1-i/13)**2)
  v=edges[1][c]*scale+bias
  for i in range(14):q[1024:,128+i]=lerp(q[1024:,128+i],v,(1-i/14)**2)
  q[1024,128]=v[0]
 H=H.round(3);kerb=np.clip(kerb,0,.24).round(3);F=np.round(np.clip(F,-3,3)*40)/40
 Y=H-np.where(F<0,kerb,0)
 print('survey',len(log),'height range',H.min(),H.max(),flush=True)
 d=sample('dop');hi=sample('bdom')-sample('dgm')
 red=d[:,:,2].astype('f');ir=d[:,:,3].astype('f');ndvi=(ir-red)/(ir+red+1)
 can=(hi>2.3)&(ndvi>.16)&(home==0)
 density=cv2.GaussianBlur(can.astype('f'),(0,0),8)
 forest[density>.47]=1;forest[K!=0]=0
 ao=np.clip(251-45*cv2.GaussianBlur(home.astype('f'),(0,0),2)-19*density,155,255)
 T1=np.stack([ch(K==v) for v in [1,3,4]],2)
 T2=np.uint8(np.stack([ch(K==2),cv2.GaussianBlur(forest*230,(0,0),3),ao],2))
 base=np.uint8(np.clip((np.clip(((red+ir)*.5-137)*.28,-23,18)[:,:,None]+np.array([131,157,94],'f'))*.75+d[:,:,:3][:,:,::-1]*.25,0,255))
 for v,col in enumerate([(0,0,0),(154,152,149),(175,174,166),(185,180,167),(169,149,119)]):
  if v:base[K==v]=np.array(col)+np.clip((red[K==v]-105)*.22,-14,19)[:,None]
 roof=np.uint8(np.clip(cv2.medianBlur(d[:,:,:3],5)[:,:,::-1].astype('f')*1.17+12,49,224))
 for name,obj in [('classes_1.png',T1),('classes_2.png',T2),('ground_colour.jpg',base),('roof_colour.jpg',roof)]:
  a=im(zones/'0_1'/name)[:,-256:];b=im(zones/'0_0'/name)[:,-256:]
  for u in range(80):obj[:2048,u]=lerp(a[:,u],obj[:2048,u],np.clip((u-65)/15,0,1))
  for u in range(12):
   obj[2047-u,:256]=lerp(b[0],obj[2047-u,:256],u/12)
   obj[2048:,256+u]=lerp(b[:,-1],obj[2048:,256+u],u/12)
 # Peak selection in metric space, same height reference used by the legacy game.
 smooth=cv2.GaussianBlur(np.clip(hi,0,39),(0,0),1.35)
 peaks=can&(smooth>3.1)&(smooth==cv2.dilate(smooth,np.ones((9,9),'u1')))
 danger=cv2.distanceTransform(np.uint8((home+K)==0),2,5)*.6
 trees=[[],[],[]];shrubs=[[],[],[]]
 for isTree,mask in [(True,peaks),(False,(ndvi>.23)&(hi>.65)&(hi<2.8)&(danger>1.3)&(np.arange(4096)[:,None]%5==2)&(np.arange(2304)[None,:]%5==2))]:
  for i,j in zip(*np.where(mask)):
   x=round(X0+(j+.5)*.6,2);z=round(Z0-(i+.5)*.6,2)
   if not (500<x<1500 and -500<z<1500 and (x>E or z>E) and danger[i,j]>1.35):continue
   k=2 if x<E else int(z>E)
   if isTree:
    h=min(float(hi[i,j]),float(smooth[i,j])*1.18,36);r=min(float(danger[i,j])-.48,.16*h+1.1)
    if h>3.1 and r>1 and r/h>.095:trees[k].append([x,z,round(h,2),round(r,2)])
   else:shrubs[k].append([x,z,round(float(hi[i,j]),2)])
 surf=np.uint8(np.where(home,7,np.where(forest>0,5,K))+np.clip(np.round(sdf(K==0)*6),0,15)*16)
 for k in [0,1,2]:
  f=suffix(k);f.mkdir(exist_ok=True);i=0 if k else 2048;j=0 if k==2 else 256
  gs=np.s_[i//2:i//2+1025,j//2:j//2+(129 if k==2 else 1025)]
  ps=np.s_[i:i+2048,j:j+(256 if k==2 else 2048)]
  np.savez(f/'gmesh.npz',GP=H[gs],K=kerb[gs],F=F[gs])
  for name,o in [('Y',Y[gs]),('T1',T1[ps]),('T2',T2[ps]),('base',base[ps]),('roof',roof[ps]),('surface',surf[ps])]:np.save(f/(name+'.npy'),o)
  dump(f/'trees.json',trees[k]);dump(f/'shrubs.json',shrubs[k])
  print(k,len(trees[k]),len(shrubs[k]))
if __name__=='__main__':make()
