"""Install new physical parts in the SAME world. Keep the 1.7 zoom, POIs and roof overrides."""
from source import *
from navigation import PALETTE
from refine_world import chunk_manifest
import shutil
web=root/'browser';p,s,i,n,m=chunk_manifest()
m['zone']=[[0,0],[0,1],[1,0],[1,1]];m['limits']=[[-500,-500,1500,1500]]
m['build']='BASDORF 1.8 East RC';m['mapAtlas']=[-E,-E,D+E,D+E]
nav=Image.new('RGB',(4096,4096),(26,36,35));nav.paste(Image.open(web/'basdorf-map.webp'),(0,0))
detail=Image.new('RGB',(1024,3072));detail.paste(Image.open(web/'basdorf-detail.webp'),(0,0))
for k in [0,1,2]:
 f=suffix(k);mapdir=f/'map';q=read(mapdir/'map.json');a,b=q['zone'][0]
 for key,v in q['chunks'].items():
  if k==2 and not key.startswith('3,'):continue
  for file in [v[0],v[3]]:shutil.copyfile(mapdir/file,web/file)
  m['chunks'][key]=v
 for row in q['streets']:
  if row not in m['streets']:m['streets'].append(row)
 y=(1-b)*2048
 if k==2:
  west=np.asarray(Image.open(f/'map.png'));nav.paste(Image.fromarray(west[:,-191:]),(1857,0))
 else:nav.paste(Image.open(f/'map.png'),(2048,y))
 t=np.load(f/'surface.npy')&15;H=np.load(f/'gmesh.npz')['GP']
 hard=np.isin(t,[1,2,3,4,7]);wood=(t==5)
 field=cv2.GaussianBlur((cv2.distanceTransform(np.uint8(~(wood|hard)),2,5)>26).astype('f'),(0,0),5)
 base=np.load(f/'base.npy').astype('f');forest=cv2.GaussianBlur(wood.astype('f'),(0,0),4)
 far=base*np.array([.88,.84,.83],'f')
 far=far*(1-forest[:,:,None]) + forest[:,:,None]*[83,84,59]
 for u,c in [(1,[109,110,112]),(2,[121,122,120]),(3,[115,113,109]),(4,[100,91,78])]:far[t==u]=c
 width=t.shape[1]//4
 def small(arr):return cv2.resize(arr,(width,512),interpolation=cv2.INTER_AREA)
 eco=np.stack([small(field)*255,small(forest)*255,(small(H)+10)*255/22],2)
 effect=np.zeros_like(eco);effect[:,:,2]=255
 for band,val in enumerate([small(far),eco,effect]):
  pic=Image.fromarray(np.uint8(np.clip(val,0,255)))
  if k==2:pic=pic.crop((16,0,64,512))
  detail.paste(pic,(464 if k==2 else 512,band*1024+y//4))
# The 1.7 atlas deliberately hid the playable eastern apron. Recover its actual roads and buildings.
sw=np.asarray(nav.crop((0,2048,2048,4096))).copy()
orig=np.fromfile(zones/'0_0/surface.bytes','u1').reshape(2048,2048)&15
sw[:,-191:]=PALETTE[orig[:,-191:]]
nav.paste(Image.fromarray(sw),(0,2048))
Image.fromarray(sw).resize((1024,1024)).save(zones/'0_0/map.jpg',quality=90)
assert len(m['chunks'])==256
m['pics']=[[0,0,'east-map.webp']];m['detailAtlas']='east-detail.webp'
nav.save(web/'east-map.webp',lossless=True,method=4);detail.save(web/'east-detail.webp',lossless=True,method=4)
p.write_text(s[:i]+json.dumps(m,ensure_ascii=False,separators=(',',':'))+s[i+n:])
print('world',len(m['chunks']),'parts')
