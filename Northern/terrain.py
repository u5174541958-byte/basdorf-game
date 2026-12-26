from native import *
def terrain():
 new.mkdir(exist_ok=True)
 s=(2048,2048);K=np.zeros(s,'u1');roads0=K.copy();rail=K.copy();home=K.copy();forest=K.copy()
 for b in city:
  for f in get_parts(polygon(b)):
   if f.area>0:cv2.fillPoly(home,[rr(f.exterior.coords)],1)
 for wid,p,t in ways:
  if len(p)<4:continue
  if t.get('amenity')=='parking':cv2.fillPoly(K,[rr(p)],3)
  if t.get('landuse')=='forest' or t.get('natural')=='wood':cv2.fillPoly(forest,[rr(p)],1)
 def paint(a,l,w,v):
  for g in get_parts(l.buffer(w/2,quad_segs=5)):
   if g.area:
    coords=lambda p:np.rint(((np.asarray(p)*[1,-1]+[E,Z+E])/.6-.5)*16).astype('i')
    cv2.fillPoly(a,[coords(r.coords) for r in [g.exterior,*g.interiors]],v,shift=4)
 routes=list(roads())
 for wid,k,t,w,l in routes:
  if k=='secondary' and t.get('sidewalk')=='both':paint(K,l,w+4.4,3)
  if k=='rail':paint(rail,l,w,1)
  elif k in ('path','track','footway','cycleway','service'):
   paint(K,l,w,1 if t.get('surface')=='asphalt' else 3 if k in ('service','footway') or t.get('surface')=='paving_stones' else 4)
  else:paint(roads0,l,w,1)
 # Keep estimated transport widths outside LoD2 footprints, with margin for bilinear sampling.
 no_entry=cv2.dilate(home,np.ones((3,3),'u1'))>0
 roads0[no_entry]=0;K[no_entry]=0
 K[rail>0]=4;K[roads0>0]=1
 d=image(raster('dop'),2048);hi=image(raster('bdom'),2048)-image(raster('dgm'),2048)
 red=d[:,:,2].astype('f');ir=d[:,:,3].astype('f');ndvi=(ir-red)/(ir+red+1)
 can=(hi>2.3)&(ndvi>.16)&(home==0)
 density=cv2.GaussianBlur(can.astype('f'),(0,0),8)
 forest[density>.47]=1;forest[K!=0]=0
 g=np.arange(1025)*1.2-E
 X,Y=np.meshgrid((g+499.5).astype('f'),(g+1499.5-Z).astype('f'))
 H=cv2.remap(raster('dgm'),X,Y,1,borderMode=cv2.BORDER_REPLICATE)-62
 def grid(k):return cv2.resize(k,(1025,1025),interpolation=cv2.INTER_LINEAR)
 F=grid(-sdf(roads0)*.6);R=grid(-sdf(rail)*.6)
 mix=np.clip(1-np.minimum(R,F)/1.8,0,1)
 H+=mix*(cv2.GaussianBlur(H,(0,0),1.25)-H)
 kerb=np.clip((1-F)*.65,0,1)*.075
 for key,q,scale,offset in [('hg',H,.001,-30),('hf',F,.025,0),('hk',kerb,.001,0)]:
  v=A[key][:1025]*scale+offset
  correction=v-q[-1]
  for i in range(13):q[-i-1]+=correction*(1-i/13)**2
  q[-1]=v
 # Smooth the new side of the junctions; retain the old border in the native 1.2 m grid.
 H=np.round(H,3);kerb=np.round(np.clip(kerb,0,.24),3);F=np.round(np.clip(F,-3,3)*40)/40
 Y=H-np.where(F<0,kerb,0)
 np.save(data/'Y.npy',Y);np.savez(data/'gmesh.npz',GP=H,K=kerb,F=F)
 # Biased signed distance fields. The original ground shader blends four textures.
 def channel(k):return np.uint8(np.clip(128+np.clip(sdf(K==k),-12,12)*12,0,255))
 T1=np.stack([channel(k) for k in (1,3,4)],2)
 ao=np.clip(251-45*cv2.GaussianBlur(home.astype('f'),(0,0),2)-19*density,155,255)
 T2=np.uint8(np.stack([channel(2),cv2.GaussianBlur(forest*230,(0,0),3),ao],2))
 # Suppress roofs, cars and burnt-in canopy shadows on the ground, retaining measured colour variation.
 green=np.array([131,157,94]);v=(red+ir)*.5
 base=np.clip((v-137)*.28,-23,18)[:,:,None]+green
 base=base*.75+d[:,:,:3][:,:,::-1]*.25
 for k,col in enumerate([(0,0,0),(154,152,149),(175,174,166),(185,180,167),(169,149,119)]):
  if k:base[K==k]=np.array(col)+np.clip((red[K==k]-105)*.22,-14,19)[:,None]
 base=np.uint8(base)
 roof=np.uint8(np.clip(cv2.medianBlur(d[:,:,:3],5)[:,:,::-1]*1.17+12,49,224))
 for name,obj in [('classes_1.png',T1),('classes_2.png',T2),('ground_colour.jpg',base),('roof_colour.jpg',roof)]:
  p=np.array(Image.open(old/name).resize((2048,2048)))[:1,:,:3]
  for h in range(12):obj[-1-h]=np.round((1-h/12)*p[0]+h/12*obj[-1-h])
  if name.startswith('ground'):obj=cv2.resize(obj,(4096,4096),interpolation=2)
  Image.fromarray(obj).save(new/name,quality=91,subsampling=0)
  if name.endswith('.jpg'):Image.fromarray(obj).save(data/('base.png' if name.startswith('ground') else 'roof.png'))
 for name,a in [('T1',T1),('T2',T2),('buildings',home),('road',roads0),('rail',rail),('kind',K)]:np.save(data/(name+'.npy'),a)
 surf=np.where(home,7,np.where(forest>0,5,K));surf=np.uint8(surf+np.clip(np.round(sdf(K==0)*6),0,15)*16)
 surf[-1]=np.fromfile(old/'surface.bytes','u1')[:2048];surf.tofile(new/'surface.bytes')
 ma=cv2.GaussianBlur(base,(5,5),0);ma[forest>0]=[89,123,78];ma[K>0]=[212,209,196];ma[roads0>0]=[247,244,226];ma[rail>0]=[78,73,71];ma[home>0]=[154,115,98]
 Image.fromarray(ma).save(new/'map.jpg',quality=90);Image.fromarray(ma).save(data/'map.png')
 # Peaks of the measured canopy, variable spacing by estimated crown width.
 sm=cv2.GaussianBlur(np.clip(hi,0,39),(0,0),1.35);peaks=can&(sm>3.1)
 peaks&=np.where(sm>10,sm==cv2.dilate(sm,np.ones((9,9),'u1')),sm==cv2.dilate(sm,np.ones((5,5),'u1')))
 danger=cv2.distanceTransform(np.uint8((home+rail+roads0+K)==0),2,5)*.6
 trees=[];r=np.random.default_rng(998)
 for i,j in zip(*np.where(peaks)):
  x=(j+.5)*.6-E;z=Z+E-(i+.5)*.6
  if not (-499<x<499 and E+1<z<1499 and danger[i,j]>1.35):continue
  h=float(min(hi[i,j],sm[i,j]*1.18,36));rad=min(float(danger[i,j])-.48,.16*h+1.1)
  if h<3.1 or rad<1 or rad/h<.095:continue
  trees.append([round(x,2),round(z,2),round(h,2),round(rad,2)])
 write('trees.json',trees);print('canopy peaks',len(trees),'elev',Y.min(),Y.max())
if __name__=='__main__':terrain()
