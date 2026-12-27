"""Adapter for the original BDW1 writer and the northern architectural components."""
from source import *
import types,random,copy,struct,gzip
from shapely import get_parts
from shapely.geometry import LineString,Polygon,box,Point
from shapely.ops import unary_union
from navigation import PALETTE
from scipy.ndimage import map_coordinates
zone=int(os.environ['EAST_TILE']);Z=D*int(zone>0);X=D if zone!=2 else 0
data=suffix(zone);new=zones/('0_1' if zone==2 else f'1_{zone}');new.mkdir(exist_ok=True)
sys.path.insert(2,str(root/'docs/generator'))
base=types.ModuleType('base')
base.__dict__.update(dict(math=math,random=random,os=os,json=json,sys=sys,collections=collections,np=np,cv2=cv2,DATA=str(data)+'/',WEB=str(data)+'/'))
sys.modules['base']=base
from pack import *
import export,chunks
J,A=chunks.read(zones/'0_0/world.bytes')
def raster(k):return np.load(data/(k+'.npy'))
def load(k):return read(data/k)
def write(k,v):dump(data/k,v)
def polygon(b):return foot(b)
city=load('city.json') if zone!=2 else []
live=box(-E,max(Z-E,-500),1500-X,min(Z+E,1500))
ways=[(i,[[x-X,z] for x,z in p],t) for i,(p,t) in ws.items()]
nodes=[(i,[x-X,z],t) for i,((x,z),t) in ns.items()]
def roads():
 for i,k,t,w,l in __import__('source').roads():
  for q in get_parts(LineString(np.array(l.coords)-[X,0]).intersection(live)):
   if q.length>.05:yield i,k,t,w,q
def oldrail():return {}
yy=raster('Y')
def groundY(x,z):
 a=np.clip((x+E)/1.2-(896 if zone==2 else 0),0,yy.shape[1]-1.0001);b=np.clip((Z+E-z)/1.2,0,1023.9999)
 i,j=int(a),int(b);u=a-i;v=b-j
 h=yy[j:j+2,i:i+2]
 return float(h[0,0]*(1-u)*(1-v)+h[0,1]*u*(1-v)+h[1,0]*(1-u)*v+h[1,1]*u*v)
def textures():
 for key,name in [('T1','classes_1.png'),('T2','classes_2.png'),('base','ground_colour.jpg'),('roof','roof_colour.jpg'),('surface','surface.bytes')]:
  a=raster(key)
  if zone==2:
   original=data/('orig_'+name)
   if not original.exists():original.write_bytes((new/name).read_bytes())
   old=np.fromfile(original,'u1').reshape(2048,2048) if key=='surface' else np.array(Image.open(original).resize((2048,2048)))
   old[:,-191:]=a[:,-191:];a=old
  if key=='surface':
   a.tofile(new/name);m=PALETTE[a&15]
   if zone==2:
    im=np.asarray(Image.open(root/'browser/nav-1.webp').convert('RGB')).copy();im[:,-191:]=m[:,-191:];m=im
   Image.fromarray(m).save(data/'map.png');Image.fromarray(m).resize((1024,1024)).save(new/'map.jpg',quality=90)
  else:
   if key=='base':a=cv2.resize(a,(4096,4096),interpolation=cv2.INTER_CUBIC)
   if key in ['T1','T2']:np.save(data/(key+'full.npy'),a)
   else:Image.fromarray(a).save(data/(key+'.png'))
   Image.fromarray(a).save(new/name,quality=91,subsampling=0)
def packparts():
 if zone==2:
  for key in ['T1','T2']:
   np.save(data/(key+'band.npy'),raster(key));np.save(data/(key+'.npy'),raster(key+'full'))
 try:chunks.run(int(zone!=2),int(zone>0),str(data/'map')+'/',str(new/'world.bytes'))
 finally:
  if zone==2:
   for key in ['T1','T2']:np.save(data/(key+'.npy'),raster(key+'band'))
