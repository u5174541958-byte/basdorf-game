"""Generate original vehicle, cockpit and character models for BASDORF's native BDC2 format.
No third-party meshes/textures; all existing terrain/environment data retained."""
from pathlib import Path
import math, json, gzip, struct, hashlib
import numpy as np
from collections import defaultdict
D=Path(__file__).resolve().parents[1]/'dist'
SRC=D/'core-environment-55a3d340.bin'
raw=gzip.decompress(SRC.read_bytes());n=struct.unpack_from('<I',raw,4)[0];meta=json.loads(raw[8:8+n]);base=(8+n+3)&~3
def arr(k):
 o,c,t=meta['a'][k];return np.frombuffer(raw,{'i2':'<i2','i1':'i1','u1':'u1','u4':'<u4'}[t],count=c,offset=base+o).copy()
positions=arr('mp').tolist();normals=arr('mn').tolist();uvs=arr('mu').tolist();colors=arr('mc').tolist();indices=arr('mi').tolist()
models=meta['models'];geo=[];bounds=[]
C=lambda *a:tuple(a)
PAINT=(204,219,232); RUB=(30,32,34); TRIM=(37,42,45); SIL=(177,184,190); BLACK=(16,18,21); LEATHER=(60,52,48); DARK=(48,51,55); RED=(179,22,25); GLASS=(72,91,105); SKIN=(194,151,117); HAIR=(60,42,31); JACKET=(71,90,81); JEANS=(55,63,76); BOOT=(43,42,41)
def reset():geo.clear();bounds.clear()
def norm(x):x=np.array(x,float);return x/(np.linalg.norm(x)+1e-12)
def tri(a,b,c,col,mat=64,ns=None):
 vv=np.array([a,b,c],float); nn=np.cross(vv[1]-vv[0],vv[2]-vv[0]);l=np.linalg.norm(nn)
 if l<1e-9:return
 if ns is None:ns=[nn/l]*3
 for v,n in zip(vv,ns):geo.append((v,n,col,mat));bounds.append(v)
def quad(a,b,c,d,col,mat=64,center=None):
 if center is not None and np.dot(np.cross(np.subtract(b,a),np.subtract(c,a)),np.mean([a,b,c,d],0)-center)<0:a,b,c,d=d,c,b,a
 tri(a,b,c,col,mat);tri(a,c,d,col,mat)
def box(c,size,col,mat=64,r=0):
 c=np.array(c);q=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*np.array(size)/2+c
 for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)]:quad(*(q[i] for i in f),col,mat,c)
def ell(c,scale,col,mat=64,seg=24,rows=12):
 c=np.array(c);s=np.array(scale);v=[];ns=[]
 for j in range(rows+1):
  a=-math.pi/2+j*math.pi/rows
  for i in range(seg):
   b=i*math.tau/seg;d=np.array([math.cos(a)*math.cos(b),math.sin(a),math.cos(a)*math.sin(b)]);v.append(c+s*d);ns.append(norm(d/s))
 for j in range(rows):
  for i in range(seg):
   a=j*seg+i;b=j*seg+(i+1)%seg;d=(j+1)*seg+i;e=(j+1)*seg+(i+1)%seg
   for q in [(a,b,d),(b,e,d)]:
    vv=[v[k] for k in q];nn=[ns[k] for k in q]
    if np.dot(np.cross(vv[1]-vv[0],vv[2]-vv[0]),sum(nn))<0:vv.reverse();nn.reverse()
    tri(*vv,col,mat,nn)
def beam(a,b,r,col,mat=64,seg=12,rr=None):
 a,b=np.array(a,float),np.array(b,float);f=norm(b-a);u=norm(np.cross(f,[0,1,0] if abs(f[1])<.9 else [1,0,0]));v=np.cross(f,u);rr=r if rr is None else rr
 dirs=[math.cos(i*math.tau/seg)*u+math.sin(i*math.tau/seg)*v for i in range(seg)]
 for i in range(seg):
  j=(i+1)%seg;A=a+r*dirs[i];B=a+r*dirs[j];C=b+rr*dirs[j];D=b+rr*dirs[i]
  for vs,ns in [([A,B,C],[dirs[i],dirs[j],dirs[j]]),([A,C,D],[dirs[i],dirs[j],dirs[i]])]:
   if np.dot(np.cross(vs[1]-vs[0],vs[2]-vs[0]),sum(ns))<0:vs.reverse();ns.reverse()
   tri(*vs,col,mat,ns)
  for c,p,q,n in [(a,A,B,-f),(b,D,C,f)]:
   if np.dot(np.cross(p-c,q-c),n)<0:p,q=q,p
   tri(c,p,q,col,mat,[n,n,n])
def path(points,r,col,mat=64,seg=10):
 for a,b in zip(points,points[1:]):beam(a,b,r,col,mat,seg)
def torus(c,R,r,col,mat=64,axis='z',seg=48,sides=10):
 c=np.array(c);v=[];ns=[]
 for j in range(seg):
  a=j*math.tau/seg
  for i in range(sides):
   b=i*math.tau/sides;n=np.array([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]);p=np.array([(R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b)])
   if axis=='x':p=p[[2,0,1]];n=n[[2,0,1]]
   v.append(c+p);ns.append(n)
 for j in range(seg):
  for i in range(sides):
   a=j*sides+i;b=j*sides+(i+1)%sides;d=((j+1)%seg)*sides+i;e=((j+1)%seg)*sides+(i+1)%sides
   for q in [(a,d,b),(b,d,e)]:
    vv=[v[k] for k in q];nn=[ns[k] for k in q]
    if np.dot(np.cross(vv[1]-vv[0],vv[2]-vv[0]),sum(nn))<0:vv.reverse();nn.reverse()
    tri(*vv,col,mat,nn)
def save(name,replace=False):
 global models
 start=len(indices);v0=len(positions)//3;key={}
 for p,n,c,m in geo:
  pp=tuple(np.round(p*200).astype(int));nn=tuple(np.clip(np.round(n*120),-127,127).astype(int));cc=tuple(c)+(255,);k=(pp,nn,cc,m)
  if k not in key:
   key[k]=len(positions)//3;positions.extend(pp);normals.extend((*nn,m));uvs.extend([0,0]);colors.extend(cc)
  indices.append(key[k])
 b=np.asarray(bounds);r=max(np.linalg.norm(b,axis=1));data={'name':name,'lod':[[start,len(indices)-start]],'dist':[400],'r':round(float(r),3),'h':round(float(b[:,1].max()),3),'w':round(float(max(abs(b[:,0]))),3)}
 if replace:
  old=next(i for i,m in enumerate(models) if m['name']==name);models[old]=data
 else:models.append(data)
 print(name,len(indices)-start,'indices',len(key),'vertices')
 reset()

# Sculpted lower body, with true wheel arch openings on each side.
def lower_body():
 zkeys=np.array([-2.36,-2.27,-2.0,-1.45,-.8,0,.9,1.44,2.0,2.25,2.36])
 widths=np.array([.56,.78,.88,.915,.885,.875,.885,.915,.86,.78,.55])
 tops=np.array([.62,.76,.81,.82,.84,.83,.80,.80,.74,.66,.57])
 zs=np.unique(np.r_[np.linspace(-2.36,2.36,135),zkeys,[-1.40-.37,-1.40+.37,1.44-.37,1.44+.37]])
 rows=[]
 for z in zs:
  w=np.interp(z,zkeys,widths);yt=np.interp(z,zkeys,tops);a=min(abs(z+1.40),abs(z-1.44));yb=max(.21,.325+math.sqrt(max(0,.37**2-a*a)) if a<.37 else .21)
  rows.append([[-w*.91,.22,z],[-w,yb,z],[-w,.58 if yb<.58 else yb+.01,z],[-w*.99,yt-.08,z],[-w*.89,yt,z],[-w*.55,yt+.023,z],[0,yt+.033,z],[w*.55,yt+.023,z],[w*.89,yt,z],[w*.99,yt-.08,z],[w,max(.58,yb+.01),z],[w,yb,z],[w*.91,.22,z]])
 # open lower arc at wheels — no side skin below arch; underside only inner narrow flat strip.
 for j in range(len(rows)-1):
  for i in range(1,len(rows[j])-2):
   col=PAINT
   quad(rows[j][i],rows[j+1][i],rows[j+1][i+1],rows[j][i+1],col,67,[0,.40,(zs[j]+zs[j+1])/2])
 for row in [rows[0],rows[-1]]:
  c=[0,.45,row[0][2]];p=row[1:-1]
  for a,b in zip(p,p[1:]):tri(c,a,b,PAINT,67) if row is rows[-1] else tri(c,b,a,PAINT,67)
 box([0,.27,0],[1.35,.14,4.36],TRIM,72)
 for x in [-.89,.89]:
  box([x,.32,0],[.035,.13,1.95],TRIM,65)
  # realistic panel gaps and side handles
  for z in [-.91,.05,.97]:
   path([[x,.40,z],[x,.63,z],[x*.985,.805,z]],.004,BLACK,72,5)
  for z in [-.48,.61]:box([x,.73,z],[.034,.028,.16],SIL,66)
 # wheel arch trim (painted inner lip)
 for x in [-.918,.918]:
  for z in [-1.4,1.44]:
   p=[[x,.325+math.sin(a)*.37,z+math.cos(a)*.37] for a in np.linspace(0,math.pi,28)]
   path(p,.012,TRIM,65,6)

def exterior():
 lower_body()
 # sloping roof and glass, sedan silhouette. Cabin is separate from shell.
 sections=[(-1.36,.63,.835),(-1.05,.69,1.17),(-.69,.67,1.405),(-.45,.64,1.46),(.10,.64,1.46),(.34,.66,1.40),(.67,.70,1.18),(1.00,.72,.83)]
 for i in range(len(sections)-1):
  z,w,y=sections[i];zz,ww,yy=sections[i+1]
  # main roof/windscreen/rear windscreen
  glass=i in [0,1,5,6];mat=69 if glass else 67;co=GLASS if glass else PAINT
  quad([-w,y,z],[w,y,z],[ww,yy,zz],[-ww,yy,zz],co,mat,[0,.83,(z+zz)/2])
  for side in [-1,1]:
   # side glazing down to waist with discrete pillars
   quad([side*w,y,z],[side*ww,yy,zz],[side*.80,.835,zz],[side*.80,.835,z],GLASS,69,[0,1.02,(z+zz)/2])
   path([[side*w,y,z],[side*ww,yy,zz]],.018,SIL,66,8)
 for x in [-1,1]:
  for z,w,y in [sections[1],sections[3],sections[5],sections[6]]:
   path([[x*w,y,z],[x*.80,.84,z]],.027,TRIM,65,8)
  path([[x*.80,.842,-1.29],[x*.81,.842,.95]],.015,SIL,66,8)
  # mirrors
  beam([x*.80,.90,.64],[x*.98,.93,.72],.038,TRIM,65,10)
  ell([x*1.005,.96,.72],[.135,.069,.128],PAINT,67,16,8)
  box([x*1.01,.966,.605],[.175,.078,.018],SIL,65)
 # shaped front grille and six satin metal ribs
 box([0,.48,2.326],[1.06,.24,.033],BLACK,65)
 for i in range(8):box([0,.383+i*.027,2.349],[1.02,.010,.015],SIL,66)
 box([0,.28,2.313],[1.34,.075,.04],TRIM,72)
 # light assemblies with LED accents
 for side in [-1,1]:
  x=side*.65;ell([x,.66,2.205],[.235,.081,.15],BLACK,65,20,8)
  ell([x,.671,2.303],[.198,.050,.054],(233,238,245),70,24,8)
  path([[side*.43,.717,2.23],[side*.66,.708,2.28],[side*.82,.685,2.18]],.019,(222,236,255),70)
  ell([x,.64,-2.29],[.22,.082,.08],RED,71,20,8)
  path([[side*.39,.65,-2.34],[side*.79,.645,-2.31]],.025,(220,31,32),71)
 box([0,.48,-2.347],[.54,.125,.02],(231,233,226),65);box([0,.43,2.366],[.54,.125,.02],(231,233,226),65)
 box([-.251,.48,-2.36],[.038,.12,.02],(32,62,132),65);box([-.251,.43,2.379],[.038,.12,.02],(32,62,132),65)
 for x in [-.57,.57]:beam([x,.24,-2.22],[x,.24,-2.39],.035,SIL,66)
 save('detail_car')
exterior()

# Wheels: tyre, sidewall, detailed alloy spokes, brake disk and contrasting caliper.
torus([0,0,0],.255,.07,RUB,72,axis='x',seg=64,sides=18)
for x in [-.094,.094]:torus([x,0,0],.247,.018,(39,40,41),72,'x',48,10)
beam([-.105,0,0],[.115,0,0],.223,(49,52,54),66,64)
torus([.125,0,0],.21,.012,SIL,66,'x',64,10)
beam([.12,0,0],[.137,0,0],.055,SIL,66,32)
for i in range(10):
 a=i*math.tau/10;b=a+.085
 beam([.143,.053*math.cos(a),.053*math.sin(a)],[.132,.195*math.cos(b),.195*math.sin(b)],.018,SIL,66,8)
for i in range(5):
 a=i*math.tau/5;beam([.144,.034*math.cos(a),.034*math.sin(a)],[.149,.034*math.cos(a),.034*math.sin(a)],.007,BLACK,66,8)
# subtle tread slots by blocks, not excessive geometry
for i in range(64):
 a=i*math.tau/64;path([[-.055,.316*math.cos(a),.316*math.sin(a)],[.055,.316*math.cos(a+.025),.316*math.sin(a+.025)]],.006,(21,23,24),72,5)
save('detail_wheel')

# First-person shell: hood, door panels, roof, structural pillars; transparent windshield opening.
lower_body()
# Hood included above, but driver is above beltline. Separate black cabin sill and interior doors.
for side in [-1,1]:
 x=side*.79
 box([x,.79,-.08],[.16,.33,1.8],TRIM,65)
 ell([x*.91,.85,-.13],[.075,.055,.72],LEATHER,64,16,8)
 box([x*.91,.87,.16],[.09,.025,.27],SIL,66);box([x*.90,.891,.20],[.06,.015,.11],BLACK,65)
 path([[side*.63,1.44,-.55],[side*.67,1.40,.26],[side*.74,1.03,.82],[side*.79,.84,1.00]],.047,DARK,64)
 path([[side*.63,1.44,-.55],[side*.68,1.39,-1.02],[side*.80,.85,-1.18]],.042,DARK,64)
 # side mirror outside shell
 ell([side*1.0,.96,.72],[.12,.068,.12],PAINT,67,20,10)
 box([side*1.0,.965,.608],[.17,.085,.014],(133,155,167),65)
 # seats, stitched leather, headrest
 xx=side*.41
 ell([xx,.46,-.59],[.28,.11,.34],LEATHER,64,24,12)
 ell([xx,.80,-.92],[.265,.43,.105],LEATHER,64,24,12)
 ell([xx,1.22,-1.0],[.17,.17,.10],LEATHER,64,24,10)
 for dx in [-.19,.19]:path([[xx+dx,.51,-.89],[xx+dx,.86,-.84],[xx+dx,1.11,-.90]],.008,(130,107,88),64,8)
# roof liner and sun visors (far above eye), rearview mirror.
box([0,1.44,-.19],[1.24,.055,1.10],DARK,64)
box([-.43,1.345,.27],[.43,.035,.15],LEATHER,64);box([.42,1.345,.27],[.43,.035,.15],LEATHER,64)
beam([0,1.39,.46],[0,1.30,.48],.025,TRIM);box([0,1.285,.49],[.30,.105,.04],BLACK,65);box([0,1.285,.462],[.274,.082,.008],(112,133,145),65)
# dashboard: sculpted top and leather fascia, satin trim, air vents and digital infotainment bezel.
ell([0,.86,.66],[.82,.145,.32],DARK,64,32,15)
box([0,.79,.51],[1.49,.14,.15],TRIM,64)
box([0,.825,.426],[1.43,.030,.018],SIL,66)
# instrument binnacle, visible face points toward driver (negative z)
ell([-.43,.995,.54],[.305,.146,.11],BLACK,65,24,14)
box([-.43,1.0,.427],[.49,.195,.026],BLACK,65)
for x in [-.552,-.308]:
 beam([x,1.005,.419],[x,1.005,.396],.104,(20,25,30),65,48)
 torus([x,1.005,.391],.103,.006,SIL,66,seg=48,sides=8)
 for i in range(25):
  a=math.radians(225-i*270/24);R=.090;R0=.076 if i%4==0 else .084
  path([[x+R0*math.cos(a),1.005+R0*math.sin(a),.384],[x+R*math.cos(a),1.005+R*math.sin(a),.384]],.0025,(210,225,230),77,6)
# central display face width .40 height .23; slightly raised to be readable.
box([.19,1.03,.455],[.43,.255,.065],BLACK,65)
box([.19,1.03,.420],[.407,.230,.010],(28,38,47),65)
for x in [.02,.20,.38,.62]:
 box([x,.875,.427],[.12,.065,.028],BLACK,65)
 for j in range(5):box([x,.850+j*.011,.41],[.105,.003,.008],SIL,66)
# center console shifter and cupholders
box([.0,.58,-.26],[.235,.26,.93],LEATHER,64)
box([0,.725,-.19],[.17,.024,.24],SIL,65)
box([0,.76,-.15],[.07,.08,.105],BLACK,65)
for z in [-.48,-.64]:torus([0,.708,z],.057,.006,SIL,66,axis='z',seg=24,sides=6) # decorative ring
# original style climate buttons.
for x in np.linspace(-.11,.11,7):box([x,.765,.392],[.025,.024,.025],BLACK,65)
save('cockpit_shell')

# Steering wheel, built around local Z axis; rotation independent of body.
torus([0,0,0],.175,.023,BLACK,64,seg=64,sides=12)
# 3 spokes and horn hub
for a in [math.radians(20),math.radians(160),math.radians(270)]:
 beam([0,0,0],[.158*math.cos(a),.158*math.sin(a),0],.026,TRIM,65,12)
ell([0,0,-.013],[.087,.068,.035],DARK,64,24,12)
ell([0,0,-.043],[.024,.021,.004],SIL,66,16,6)
# stitched grip segments left and right; two driver gloves/hands on rim, rotate with wheel.
for side in [-1,1]:
 a=(.155*side,.025,-.015);ell(a,[.041,.055,.033],SKIN,64,16,10)
 for i in range(4):ell([side*(.167+i*.003),.056-i*.025,.006],[.017,.017,.024],SKIN,64,12,8)
 ell([side*.151,-.035,-.025],[.043,.036,.055],JACKET,64,16,10)
save('cockpit_wheel')
# Needle points to right at zero rotation, actual gauge angle set by JS.
quad([-.013,-.012,0],[.089,0,0],[-.013,.012,0],[-.02,0,0],(243,83,59),77,[0,0,.01])
ell([0,0,-.002],[.012,.012,.008],(211,218,222),66,12,6)
save('gauge_needle')

# Character, original neutral adult model. Existing joint locations and animation are preserved.
# torso hips, tapered torso, neck, head with ears, eyes and hair.
ell([0,.085,0],[.185,.14,.115],JEANS,64,28,12)
ell([0,.29,.0],[.182,.23,.112],JACKET,64,32,16)
ell([0,.43,0],[.228,.125,.115],JACKET,64,32,14)
ell([0,.485,-.05],[.16,.11,.102],(65,81,73),64,24,12) # hood folded behind collar
path([[0,.12,.111],[0,.27,.12],[0,.47,.108]],.005,(147,154,146),66,8)
for side in [-1,1]:
 path([[side*.14,.16,.099],[side*.085,.24,.12]],.004,TRIM,64,7)
 path([[side*.085,.47,.10],[side*.075,.36,.115]],.004,(170,168,155),64,6)
ell([0,.568,0],[.068,.092,.067],SKIN,64,24,12)
ell([0,.712,.006],[.105,.145,.092],SKIN,64,36,22)
ell([0,.645,.027],[.084,.072,.077],SKIN,64,24,14)
# hair cap, ears, nose, eyes and subtle eyebrows
ell([0,.78,-.012],[.107,.086,.091],HAIR,64,30,14)
ell([0,.755,-.066],[.101,.106,.037],HAIR,64,24,14)
for side in [-1,1]:
 ell([side*.105,.716,-.005],[.020,.035,.018],SKIN,64,16,12)
 ell([side*.040,.733,.085],[.023,.008,.006],(223,220,211),64,16,8)
 ell([side*.040,.734,.091],[.008,.007,.003],(62,78,79),64,16,8)
 path([[side*.022,.751,.086],[side*.056,.756,.081]],.004,HAIR,64,6)
ell([0,.704,.097],[.020,.035,.026],SKIN,64,18,12);path([[-.024,.665,.083],[0,.662,.093],[.024,.665,.083]],.0033,(122,75,65),64,7)
save('p_body',True)
# Upper arm and forearm local segment origins are the original shoulder & elbow.
ell([0,-.047,0],[.084,.095,.075],JACKET,64,24,12)
beam([0,-.02,0],[0,-.265,0],.073,JACKET,64,24,.055)
ell([0,-.26,0],[.056,.048,.052],JACKET,64,24,10)
save('p_uarm',True)
beam([0,.012,0],[0,-.24,0],.056,JACKET,64,24,.039)
beam([0,-.205,0],[0,-.245,0],.042,(48,63,56),64,20)
ell([0,-.282,.004],[.041,.061,.029],SKIN,64,24,12)
for side in [-1,1]:ell([side*.029,-.286,.021],[.013,.034,.014],SKIN,64,12,6)
save('p_farm',True)
ell([0,-.043,0],[.11,.11,.106],JEANS,64,24,12)
beam([0,-.04,0],[0,-.405,0],.098,JEANS,64,28,.067)
ell([0,-.38,.006],[.069,.055,.071],JEANS,64,24,12)
save('p_thigh',True)
ell([0,-.045,0],[.067,.073,.064],JEANS,64,24,12)
beam([0,-.04,0],[0,-.42,0],.068,JEANS,64,28,.045)
ell([0,-.456,.065],[.071,.058,.145],BOOT,64,28,14)
ell([0,-.487,.067],[.071,.022,.144],(96,96,92),64,24,9)
for i in range(4):path([[-.037,-.415,.065+i*.022],[.037,-.415,.065+i*.022]],.0033,(153,153,148),64,6)
save('p_shin',True)

# Preserve all original environment model indices and byte arrays before appended geometry.
out=bytearray();newmeta={}
for k,data,dtype,t in [('mp',positions,'<i2','i2'),('mn',normals,'i1','i1'),('mu',uvs,'<i2','i2'),('mc',colors,'u1','u1'),('mi',indices,'<u4','u4')]:
 while len(out)%4:out.append(0)
 newmeta[k]=[len(out),len(data),t];out.extend(np.array(data,dtype=dtype).tobytes())
meta['a']=newmeta;meta['models']=models
j=json.dumps(meta,separators=(',',':')).encode();header=b'BDC2'+struct.pack('<I',len(j))+j;header+=b'\0'*(-len(header)%4);uncompressed=header+out
gz=gzip.compress(uncompressed,compresslevel=9,mtime=0);name='core-driving-'+hashlib.sha256(gz).hexdigest()[:8]+'.bin';(D/name).write_bytes(gz)
(D/'driving-core.json').write_text(json.dumps({'core':[name,len(gz),len(uncompressed)]}))
print('generated',name,len(gz),len(uncompressed))
