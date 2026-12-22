"""Alpha 0.7: original geometry/details informed by ten user road references.
OSM/LGB building footprint and existing player/vehicle physics are preserved."""
from ex import *
from aerial import *
from PIL import ImageFont
from collections import defaultdict,Counter
import random
I=lambda n:pack('<I',n)
st=lambda s:I(len(s))+s.encode()
extra=defaultdict(bytearray); surf=defaultdict(lambda:[bytearray(),[]]); stats=Counter()
rng=random.Random(713)
def cube(x,z,y,a,w,h,dep,col,kind=0):
 if min(w,h,dep)<=0:return
 extra[kind,int(x//85),int(z//85)]+=pack('<7fI',x,y,-z,a,w,h,dep,col)
 stats['instances']+=1
def rod(x,z,y,u,v,h,width,col):
 # horizontal beams
 L=math.hypot(u-x,v-z)
 cube((x+u)/2,(z+v)/2,(y+h)/2,math.atan2(v-z,u-x),L,width,width,col)
A=Image.open('Surface2.png').convert('RGB')
pen=ImageDraw.Draw(A)
uv={f'pane{j}':(354+416*j,1698,412,348) for j in range(4)}
def label(key,title,x,w,fg,bg,font='Sans-Bold'):
 y=1152;h=96
 pen.rectangle((x,y,x+w-1,y+h-1),bg)
 for n in range(75,8,-1):
  f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+font+'.ttf',n)
  if pen.textlength(title,font=f)<w*.91:break
 pen.text((x+w/2,y+h*.48),title,font=f,anchor='mm',fill=fg)
 uv[key]=(x+2,y+2,w-4,h-4)
label('rewe','REWE',384,300,'#df182a','#777a77')
label('pickup','Abholservice',684,400,'#b91622','#8e9290')
label('thomas','Thomas Philipps',1084,482,'#d92728','#f5f4ef','Sans-BoldOblique')
label('paper','PAPIERWELT',1566,482,'#f6d637','#484b89')
uv['filipino']=(1538,1474,508,108)
uv['entry']=(514,1586,508,108)
def panel(key,pts,style='Surface2',col=0xffffff):
 v=np.array(pts);norm=np.cross(v[1]-v[0],v[3]-v[0]);mag=np.linalg.norm(norm)
 if mag<1e-6:return
 norm=norm/mag
 dst,ids=surf[style,int(v[0][0]//85),int(v[0][1]//85)];i=len(dst)//36
 a,b,c,e=uv.get(key,(0,0,2048,2048))
 for (x,z,y),(u,h) in zip(pts,[(1,1),(0,1),(0,0),(1,0)]):
  dst.extend(pack('<8fI',x,y,-z,norm[0],norm[2],-norm[1],(a+u*c)/2048,1-(b+h*e)/2048,col))
 ids.extend([i,i+1,i+2,i,i+2,i+3]);stats['panels']+=1
class Wall:
 def __init__(self,p,q):
  self.x,self.z=p;self.L=math.dist(p,q);self.dx=(q[0]-p[0])/self.L;self.dz=(q[1]-p[1])/self.L;self.a=math.atan2(self.dz,self.dx)
 def pt(self,t,a,h=0):return self.x+self.dx*t+self.dz*a,self.z+self.dz*t-self.dx*a,h
 def box(self,t,a,y,w,h,dep,col,kind=0):cube(*self.pt(t,a,y),self.a,w,h,dep,col,kind)
 def decal(self,key,t,a,y,w,h):
  panel(key,[self.pt(t+u*w,a,y+v*h) for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
 def glass(self,t,a,y,w,h,j=0,frame=0xe8e9e4):
  self.box(t,a-.04,y,w+.07,h+.07,.09,0x363d3e)
  self.decal('pane'+str(j),t,a+.025,y,w,h)
  for s in (-1,1):
   self.box(t+s*w/2,a+.06,y,.07,h+.08,.13,frame)
   self.box(t,a+.06,y+s*h/2,w+.11,.07,.13,frame)
  self.box(t,a+.068,y-h/2-.035,w+.17,.06,.20,0xa7abab)
 def balcony(self,t,a,y,w,deep=.95):
  self.box(t,a+deep*.5,y,w+.14,.18,deep+.1,0xaaa8a0)
  for k in range(int(w/.14)+1):
   self.box(t-w/2+k*w/max(1,int(w/.14)),a+deep,y+.58,.035,.94,.045,0x737c7d)
  for h in (.14,1.06):
   self.box(t,a+deep,y+h,w+.08,.057,.065,0x636e72)
   for s in (-1,1):self.box(t+s*w/2,a+deep/2,y+h,.065,.055,deep,0x636e72)
  for s in (-1,1):
   for j in range(5):self.box(t+s*w/2,a+(j+1)*deep/5,y+.55,.04,.93,.04,0x7c8385)
  if w>2:
   self.box(t+w*.22,a+deep-.08,y+.95,.67,.24,.23,0x6d5b48)
   self.box(t+w*.22,a+deep-.08,y+1.12,.65,.26,.26,0x476c3a,2)
  stats['balconies']+=1
def exterior(p,q,poly):
 w=Wall(p,q)
 if poly.buffer(.02).covers(Point(*w.pt(w.L/2,.11)[:2])):w=Wall(q,p)
 return w
# Add road-facing facades on the exact existing outlines.
fronts=[]
def mark(w):
 fronts.append(LineString([w.pt(0,0)[:2],w.pt(w.L,0)[:2]]))
w=Wall((189.43,325.3),(183.8,300.56));mark(w);L=w.L
# concrete base, industrial cladding, continuous raised timber roof fascia
w.box(L/2,.10,3.22,L,6.44,.15,0x777d7e)
for t in np.arange(.4,L,.99):w.box(float(t),.185,3.18,.018,6.32,.018,0x505657)
for h in [1.05,2.15,3.3,4.45,5.6,6.4]:w.box(L/2,.19,h,L,.025,.018,0x969c9a)
w.box(L/2,.12,6.95,L,1.4,.16,0x343c3e)
for t in np.arange(.6,L,1.16):w.glass(float(t),.24,6.98,1.09,1.30,0,0x646d71)
for j in range(11):
 y=7.67+j*.165
 w.box(L/2,.14,y,L,.162,.20,[0x996947,0xa37450,0x9d6d4b,0x8b5e42][j%4])
w.box(L/2,.15,9.49,L,.10,.29,0x535b60)
for t in [16.0,21.3]:
 w.glass(t,.25,2.65,2.18,1.28,0,0x505b61)
 w.box(t,.22,1.08,1.45,2.18,.15,0x777a76)
 w.box(t+.49,.33,1.07,.06,.28,.055,0xaab0ae)
w.box(3.1,.51,2.43,5.7,4.5,.83,0x797e80)
w.decal('pickup',3.0,.98,3.43,4.65,.67)
w.box(9.0,.30,4.26,5.1,1.7,.18,0x777a77)
w.decal('rewe',9.0,.412,4.26,5.0,1.60)
# yellow parcel lockers, separate doors and handles, terminal display
for j in range(10):
 t=6.7+j*.48
 w.box(t,.61,1.13,.46,2.14,.67,0xeab82c if j%3 else 0xf2c63b)
 for h in [.33,.82,1.32,1.83]:
  w.box(t,.96,h,.422,.43,.015,0xe4b122 if j%2 else 0xf3c137)
  w.box(t+.15,.984,h-.1,.055,.025,.018,0x5e5c53)
w.box(9.1,.99,1.65,.38,.48,.032,0x535b53)
w.box(9.1,1.02,1.73,.20,.15,.018,0x243a46)
stats['REWE']=1
# Thomas Philipps: full length roadside face with a red frieze and barred windows
w=Wall((159.44,94.71),(150.29,34.33));mark(w);L=w.L
w.box(L/2,.12,2.68,L,5.36,.18,0xeceae4)
w.box(L/2,.27,4.38,L,.52,.14,0xc72e32)
w.box(L/2,.25,5.32,L,.20,.20,0x51565a)
for t in [5.8,11.5,18.3,42.0,50.1,55.7]:
 w.glass(t,.30,1.96,2.52,1.54,0,0xc53634)
 for j in range(11):w.box(t-1.2+j*.24,.47,1.96,.032,1.52,.045,0x4b4e50)
 for h in [1.51,2.29]:w.box(t,.47,h,2.42,.035,.045,0x515354)
for t in [28.9,33.2]:
 w.glass(t,.30,1.42,3.96,2.73,2,0xbe3030)
 w.box(t,.46,1.4,.074,2.75,.10,0xc73433)
 w.box(t-.13,.52,1.2,.08,.34,.06,0xbabdbb)
w.box(31,.29,4.36,9,1.1,.18,0xf2f0eb)
w.decal('thomas',31,.40,4.36,8.8,.90)
stats['Thomas Philipps']=1
# cart shelters stand in the mapped parking polygon, open at both ends.
parking=unary_union([Polygon(p).buffer(0) for p,s in city['P'] if Polygon(p).distance(foot[1396])<30])
for t,side in [(12,8.0),(40,8.0)]:
 x,z,_=w.pt(t,side);a=w.a
 c,s=math.cos(a),math.sin(a)
 def p(u,v,y):return x+u*c+v*s,z+u*s-v*c,y
 if not all(parking.covers(Point(*p(u,v,0)[:2])) for u in (-2.7,2.7) for v in (-1.3,1.3)):continue
 # long axis follows the frontage; half-cylinder of sheet metal and red bows
 for j in range(12):
  q0,q1=j*math.pi/12,(j+1)*math.pi/12
  pts=[p(u,math.cos(q)*1.10,.66+math.sin(q)*1.08) for u,q in [(-2.5,q0),(2.5,q0),(2.5,q1),(-2.5,q1)]]
  panel('',pts,'Solid',0xb5bbb9 if j%2 else 0xa8afae)
 for u in [-2.5,-1.25,0,1.25,2.5]:
  for j in range(13):
   q=j*math.pi/12
   cube(*p(u,math.cos(q)*1.13,.66+math.sin(q)*1.10),a,.06,.17,.12,0xb53c39)
  for v in (-1.12,1.12):cube(*p(u,v,.34),a,.06,.68,.06,0xb53c39)
 for v in [-1.12,1.12]:
  cube(*p(0,v,.25),a,5.1,.075,.075,0xbb3c37)
  cube(*p(0,v,.63),a,5.1,.065,.07,0xbb3c37)
 stats['cart shelters']+=1
# Commercial buildings: joined ground-floor glazing, gray balconies, facade bands.
# Use individual LGB wall surfaces with correct facade boundaries and local height.
for idx in (1336,535,1277,715,571):
 v,_,_,faces,_=d[idx]
 done=[]
 for face in faces:
  vs=np.array([v[j] for j in face]);lo=vs[vs[:,2]<.2]
  if len(lo)<2:continue
  p,q=max(((tuple(x[:2]),tuple(y[:2])) for x in lo for y in lo),key=lambda t:math.dist(*t))
  if math.dist(p,q)<4.1:continue
  w=exterior(p,q,foot[idx]);L=w.L
  if w.dz>-.57:continue # west-facing
  H=float(max(vs[:,2]));base=min(3.65,H-.3)
  if H<3.4 or any(math.dist(w.pt(L/2,0)[:2],r)<.45 for r in done):continue
  done.append(w.pt(L/2,0)[:2]);mark(w)
  w.box(L/2,.12,base/2,L-.025,base,.16,0xf1eee6)
  bays=max(1,round(L/2.9))
  for j in range(bays):
   t=(j+.5)*L/bays;ww=L/bays
   w.glass(t,.26,1.55,ww-.19,2.54,2 if j%3==0 else 0)
   w.box(t,.345,1.53,.067,2.51,.10,0xdcded9)
   w.box(t,.26,3.01,ww-.08,.31,.12,0xe7e4db)
   if H>=5.95:
    for y in [4.52,7.30]:
     if y+1.1>=H:continue
     w.glass(t,.24,y,1.45,1.92,0)
     if j%2==0:w.balcony(t,.17,y-.97,min(ww-.14,2.65),.93)
    stats['market bays']+=1
  if L>6 and idx in (1336,535,1277):
   tag='paper' if idx==1277 else 'filipino' if idx==535 else None
   if tag:w.decal(tag,L*.48,.355,3.12,min(5.25,L*.87),.50)
   if idx==1277:
    w.box(L*.5,.65,2.68,min(5.5,L-.2),.10,1.25,0xc7bda7)
  stats['market walls']+=1
# Visible road details: curb strips, young trees/supports, signal arms, and verge fencing.
roadgeom=unary_union([l.buffer(w/2+.03,cap_style=2) for l,w,n in road])
allpaths=unary_union([LineString(p).buffer(w/2+.25) for p,w,k,*_ in city['R']])
ft=STRtree(foot)
def free(x,z,rad=0.3):
 p=Point(x,z)
 return not allpaths.intersects(p.buffer(rad)) and foot[ft.nearest(p)].distance(p)>rad+.3
l100=[l for l,width,name in road if name=='Prenzlauer Straße']
for l in l100:
 for a,b in zip(list(l.coords),list(l.coords)[1:]):
  w=Wall(a,b);L=w.L
  if L<.2:continue
  # Short curb sections; skip every access intersection by probing adjacent road buffers.
  for j in range(max(1,math.ceil(L/3))):
   u=(j+.5)*L/max(1,math.ceil(L/3));seg=L/max(1,math.ceil(L/3))
   x0,z0,_=w.pt(u,0)
   if not(-499<x0<499 and -499<z0<499):continue
   for side in (-1,1):
    x,z,_=w.pt(u,side*3.68)
    if roadgeom.intersects(Point(x,z).buffer(.10)):continue
    # leave mapped footpath/drive entries uninterrupted
    if not any(k!='rail' and k!='footway' and LineString(p).distance(Point(x,z))<ww/2+.16 for p,ww,k,*_ in city['R'] if ww<3.7 and len(p)>1):
     w.box(u,side*3.63,.064,seg-.025,.128,.20,0xa8a8a2)
     stats['curb segments']+=1
 # young roadside tree planting, only in verges clear of mapped paths and other buildings.
 for t in np.arange(15,l.length-8,28):
  p=l.interpolate(t);q=l.interpolate(t+1);w=Wall((p.x,p.y),(q.x,q.y))
  for side in (-1,1):
   x,z,_=w.pt(0,side*5.7)
   if not(-495<x<495 and -495<z<495 and free(x,z,1)):continue
   cube(x,z,1.72,0,.15,3.44,.15,0x86745d,1)
   cube(x,z,3.62,0,1.6,2.2,1.6,0x547942,2)
   cube(x+.28,z+.13,4.28,0,1.23,1.68,1.3,0x638849,2)
   pts=[(x+.56*math.cos(j*math.tau/3),z+.56*math.sin(j*math.tau/3)) for j in range(3)]
   for u,v in pts:cube(u,v,.85,0,.09,1.7,.09,0x765e44)
   for (u,v),(s,r) in zip(pts,pts[1:]+pts[:1]):rod(u,v,1.25,s,r,1.25,.08,0x7a6248)
   stats['guarded trees']+=1
# Road signals at the OSM mapped crossing points (decorative, no traffic AI).
for x,z in [(58.42,-296.66),(144.61,188.37)]:
 l=min(l100,key=lambda l:l.distance(Point(x,z)));t=l.project(Point(x,z))
 p=l.interpolate(max(0,t-2));q=l.interpolate(min(l.length,t+2));w=Wall((p.x,p.y),(q.x,q.y));at=w.L/2
 for side in [-1,1]:
  xx,zz,_=w.pt(at+side*3.0,side*4.6)
  if not free(xx,zz,.2):continue
  w.box(at+side*3.0,side*4.6,2.9,.15,5.8,.15,0x777f81)
  # reach above one lane; supports outside drivable asphalt.
  epoint=w.pt(at+side*3.0,side*.9,5.64)
  rod(xx,zz,5.64,epoint[0],epoint[1],5.64,.12,0x777f81)
  w.box(at+side*3.0,side*.9,5.22,.30,.88,.36,0x252a2c)
  for j,col in enumerate([0x592427,0x6d5727,0x58ce75]):
   w.box(at+side*3.0+.18*side,side*.9,5.49-j*.27,.041,.19,.20,col)
  stats['signal heads']+=1
# Low wire fencing in grass along REWE frontage, no driveway obstruction.
w=Wall((178.1,299.5),(183.7,324.4))
if all(free(*w.pt(t,0)[:2],.12) for t in [2,8,14,20]):
 for t in np.arange(1,23,2):w.box(float(t),0,.53,.048,1.06,.048,0x384441)
 for h in [.14,.40,.71,.98]:w.box(11.5,0,h,22,.023,.024,0x43534c)
 stats['fence']=1
# Replace only old facade panels on upgraded wall segments. Preserve real building shells, roofs, collision data.
fronttree=STRtree(fronts)
def altered(x,z,y):
 if y<.35 or not(110<x<195 and -183<z<331):return False
 p=Point(x,z)
 return fronts[fronttree.nearest(p)].distance(p)<.48
def serialize(par,s,v,ids):return st(par)+st(s)+I(len(v)//36)+v+I(len(ids)//4)+ids
new=[]
for par,s,v,ids,raw in meshes:
 if par!='Town' or s not in ('Surface1','Surface2') or len(v)%144 or len(ids)%24:
  new.append(raw);continue
 # Only standard quad groups; verify expected index pattern.
 inds=np.frombuffer(ids,dtype='<u4').reshape(-1,6)
 if len(inds)!=len(v)//144 or not np.all(inds[:,0]==np.arange(len(inds))*4):
  new.append(raw);continue
 ar=np.frombuffer(v,dtype=np.dtype([('xyz','<f4',(3,)),('n','<f4',(3,)),('uv','<f4',(2,)),('color','<u4')])).reshape(-1,4)
 keep=[]
 for j,r in enumerate(ar):
  x,y,z=np.mean(r['xyz'],axis=0)
  keep.append(abs(r['n'][0,1])>.35 or not altered(x,-z,y))
 if all(keep):new.append(raw);continue
 idx=np.flatnonzero(keep);n=len(idx)
 if n:
  out=ar[idx].tobytes();ii=(np.arange(n,dtype=np.uint32)[:,None]*4+np.array([0,1,2,0,2,3],dtype=np.uint32)).tobytes()
  new.append(serialize(par,s,out,ii))
 stats['old panels replaced']+=len(keep)-n
for (s,*_), (v,idx) in surf.items():
 new.append(serialize('Town',s,bytes(v),pack('<%dI'%len(idx),*idx)))
bs=[]
for j,(k,buf) in enumerate(batches):
 if j>=361 and k==0:
  out=bytearray()
  for i in range(0,len(buf),32):
   x,y,z,*_=unpack_from('<7fI',buf,i)
   if not altered(x,-z,y):out+=buf[i:i+32]
  buf=out
 if buf:bs.append((k,buf))
bs.extend((k,buf) for (k,*_),buf in extra.items())
out=B[:offset]+I(len(new))+b''.join(new)+B[end:batch]+I(len(bs))+b''.join(I(k)+I(len(buf)//32)+buf for k,buf in bs)+B[walls:]
gz=gzip.compress(out,6,mtime=0)
for j in range(3):Path('Town%d.bytes'%j).write_bytes(gz[len(gz)*j//3:len(gz)*(j+1)//3])
A.save('Surface2.png')
print(dict(stats),'raw bytes',len(out),'compressed',len(gz))
