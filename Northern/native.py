"""Adapter for the project's unmodified BDW1 and BDC2 writers. No Claude workstation paths."""
from prepare import *
import types,sys,math,random,copy,struct,gzip
from PIL import Image
from shapely import get_parts
from shapely.ops import unary_union
sys.path.insert(0,str(root/'docs/generator'))
base=types.ModuleType('base')
base.__dict__.update(dict(math=math,random=random,os=os,json=json,sys=sys,collections=collections,np=np,cv2=cv2,DATA=str(data)+'/',WEB=str(data)+'/'))
sys.modules['base']=base
from pack import *
import export,chunks
old=root/'Assets/Data/Zones/0_0';new=root/'Assets/Data/Zones/0_1'
J,A=chunks.read(old/'world.bytes')
Z=1228.8;E=614.4
assert (x0,z0)==(0,1000), 'Use a separate native adapter for a different parent seam'
def prev(o):
 v,x,z=J['cells'][o[4]][:3]
 idx=np.concatenate([A['si'][s:s+n] for s,n in o[5]])+v
 return A['sp'].reshape(-1,3)[idx]/200+[x,0,z]
def oldrail():
 r={}
 for o in J['objs']:
  if o[1]=='rail' and o[6][2]>570 and o[4]>=0:
   p=prev(o);v=np.unique(p[p[:,2]>614.0],axis=0)
   if len(v)==8:r[o[0].split()[1].split('x')[0]]=v[v[:,1]==v[:,1].max()]
 return r
ways,nodes=load('osm.json');city=load('city.json')
def polygon(b):
 return unary_union([Polygon(np.array(q[0])[:,[0,2]],[np.array(v)[:,[0,2]] for v in q[1:]]).buffer(0) for k,q in b['faces'] if k=='GroundSurface'])
bounds=box(-500,500,500,1500);live=box(-500,E,500,1500)
widths=dict(rail=3.4,secondary=7.6,residential=5.4,service=3.2,track=3,footway=1.8,path=1.55,cycleway=2)
def roads():
 for wid,p,t in ways:
  k=t.get('highway',t.get('railway'))
  if k not in widths or t.get('area')=='yes':continue
  try:w=float(t['width'].replace(' m',''))
  except (KeyError,ValueError):w=widths[k]
  l=LineString(p)
  for part in get_parts(bounds.intersection(l)):
   if part.length>.05:yield wid,k,t,w,part
def rr(p):return np.rint((np.asarray(p)*[1,-1]+[E,Z+E])/.6-.5).astype('i')
def xy(x,z):return min(2047,max(0,int((Z+E-z)/.6))),min(2047,max(0,int((x+E)/.6)))
def sdf(mask):
 m=mask.astype('uint8')
 return cv2.distanceTransform(m,2,5)-cv2.distanceTransform(1-m,2,5)
def image(src,n):
 u=((np.arange(n)+.5)*2*E/n-E)
 x=((u+500)*len(src)/1000-.5).astype('f')
 y=((u+1500-Z)*len(src)/1000-.5).astype('f')
 return cv2.remap(src,*np.meshgrid(x,y),1,borderMode=cv2.BORDER_REPLICATE)
def raster(name):return np.load(data/(name+'.npy'),mmap_mode='r')
def groundY(x,z):
 global yy
 if yy is None:yy=raster('Y')
 a=max(0,min(1023.999,(x+E)/1.2));b=max(0,min(1023.999,(Z+E-z)/1.2));i,j=int(a),int(b);u=a-i;v=b-j
 h=yy[j:j+2,i:i+2]
 return float((h[0,0]*(1-u)+h[0,1]*u)*(1-v)+(h[1,0]*(1-u)+h[1,1]*u)*v)
yy=None
