"""Original, metric, low-poly environmental prop meshes for the BASDORF browser.
Append geometry to the existing model core; preserve every original model ID.
No external assets or photos copied. All dimensions in metres.
"""
import numpy as np, math, json, gzip, struct, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
B=ROOT/'browser'
class Mesh:
 def __init__(self):self.p=[];self.n=[];self.c=[];self.u=[]
 def tri(self,a,b,c,color,mat=64):
  a,b,c=map(lambda x:np.asarray(x,float),(a,b,c));n=np.cross(b-a,c-a);l=np.linalg.norm(n)
  if l<1e-8:return
  self.p.extend([a,b,c]);self.n.extend([[*np.rint(n/l*127).astype(int),mat]]*3);self.c.extend([[*color,255]]*3);self.u.extend([[0,0],[0,1024],[1024,1024]])
 def quad(self,a,b,c,d,col,mat=64):
  self.tri(a,b,c,col,mat);self.tri(a,c,d,col,mat)
 def box(self,x,y,z,w,h,d,col,mat=64):
  a,b=x-w/2,x+w/2;c,e=y,y+h;f,g=z-d/2,z+d/2
  for q in [[(a,c,f),(a,e,f),(b,e,f),(b,c,f)],[(b,c,g),(b,e,g),(a,e,g),(a,c,g)],[(a,c,g),(a,e,g),(a,e,f),(a,c,f)],[(b,c,f),(b,e,f),(b,e,g),(b,c,g)],[(a,e,f),(a,e,g),(b,e,g),(b,e,f)],[(a,c,g),(a,c,f),(b,c,f),(b,c,g)]]:
   self.quad(*q,col,mat)
 def tube(self,a,b,r1,r2,col,mat=64,n=10):
  a,b=np.array(a,float),np.array(b,float);axis=b-a;axis/=np.linalg.norm(axis);u=np.cross(axis,[0,1,0] if abs(axis[1])<.9 else [1,0,0]);u/=np.linalg.norm(u);v=np.cross(axis,u)
  A=[a+r1*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n)) for i in range(n)];B=[b+r2*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n)) for i in range(n)]
  for i in range(n):
   j=(i+1)%n;self.quad(A[i],A[j],B[j],B[i],col,mat);self.tri(a,A[j],A[i],col,mat);self.tri(b,B[i],B[j],col,mat)
 def leaf(self,a,b,w,col):
  a,b=np.array(a),np.array(b);d=b-a;u=np.array([-d[2],0,d[0]]);u=u/max(1e-8,np.linalg.norm(u))*w;mid=(a+b)*.5;mid[1]+=.025
  for t in [(a,mid+u,b),(a,b,mid-u)]:
   self.tri(*t,col);self.tri(*t[::-1],col)

def models():
 gray=(113,119,119);dark=(46,51,48);wood=(126,95,65);metal=(105,112,112);white=(222,222,212);green=(54,83,42)
 out={}
 def add(n,m,dist,h,w,r,solid=False,shadow=True):out[n]=(m,dict(name=n,dist=[dist],h=h,w=w,r=r,noshadow=int(not shadow)),solid)
 m=Mesh(); # U-shaped rain gutter, local Z direction, 1 m module.
 for i in range(10):
  a=math.pi+i*math.pi/10;b=math.pi+(i+1)*math.pi/10
  for r in (.073,.066):
   q=[(r*math.cos(a),r*math.sin(a),-.5),(r*math.cos(b),r*math.sin(b),-.5),(r*math.cos(b),r*math.sin(b),.5),(r*math.cos(a),r*math.sin(a),.5)]
   m.quad(*q,gray,66);m.quad(*q[::-1],gray,66)
 add('env_gutter',m,105,.15,.15,1,False)
 m=Mesh();m.tube((0,0,0),(0,1,0),.043,.043,gray,66);add('env_downpipe',m,100,1,.086,1,False)
 m=Mesh();m.tube((0,0,0),(0,.72,0),.19,.25,green);m.box(0,.71,0,.53,.065,.51,dark);m.box(0,.76,.14,.21,.045,.045,gray);m.tube((-.23,.095,-.17),(.23,.095,-.17),.095,.095,dark);m.box(0,.22,.21,.33,.31,.012,(73,105,64));add('env_bin',m,95,.82,.56,.67,True)
 m=Mesh();m.box(0,0,0,.07,1.05,.07,metal,66);m.box(0,.98,0,.38,.30,.23,(65,73,71),65);m.box(0,1.19,.122,.29,.032,.025,(23,27,25));m.box(0,1.04,.123,.27,.11,.015,(99,106,103));m.box(.09,1.09,.135,.04,.025,.02,metal,66);m.box(0,1.28,0,.42,.045,.25,metal,66);add('env_mailbox',m,92,1.33,.43,.75,True)
 m=Mesh(); # slim wood garden fence section end cap on existing posts
 m.box(0,0,0,.09,.045,.09,(95,103,101),66);m.box(0,.045,0,.106,.022,.106,(111,117,115),66);add('env_fencecap',m,60,.095,.13,.18,False)
 m=Mesh(); # actual table and two chairs, one compact asset
 for x in (-.53,.53):
  for z in (-.32,.32):m.box(x,0,z,.065,.72,.065,dark)
 for z in np.linspace(-.34,.34,6):m.box(0,.72,z,1.29,.055,.109,wood)
 for z in (-.96,.96):
  for x in (-.21,.21):
   for t in (-.19,.19):m.box(x,0,z+t,.047,.45,.047,dark)
  for t in np.linspace(-.19,.19,4):m.box(0,.45,z+t,.47,.045,.09,wood)
  for x in (-.21,.21):m.box(x,.45,z+math.copysign(.20,z),.045,.44,.045,dark)
  for h in (.64,.77,.88):m.box(0,h,z+math.copysign(.20,z),.47,.07,.035,wood)
 add('env_garden_set',m,100,.95,1.35,1.5,True)
 m=Mesh(); # plank deck, local 1x1 unit; texture via slat geometry
 for i in range(8):m.box(0,0,-.4375+i*.125,1,.07,.119,(125+(i%3)*9,102+(i%3)*6,77+(i%3)*5))
 add('env_deck',m,95,.07,1,.8,False)
 m=Mesh(); # German roadside guidepost, approximate generic not official placement.
 m.box(0,0,0,.115,1.02,.105,white);m.box(0,.72,0,.119,.23,.11,(30,33,31));m.box(0,.795,-.057,.05,.115,.008,(222,221,202),65);m.box(0,.83,.057,.055,.055,.009,white,65);m.box(0,.76,.057,.055,.046,.009,white,65)
 add('env_reflector',m,105,1.02,.12,.55,True)
 m=Mesh(); # cast iron access cover, low relief and radial grid
 m.tube((0,.001,0),(0,.014,0),.36,.36,(91,86,79),66,n=24);m.tube((0,.014,0),(0,.022,0),.314,.314,(53,54,51),66,n=24)
 for x in np.linspace(-.24,.24,7):
  d=2*math.sqrt(.30**2-x*x);m.box(x,.022,0,.012,.008,d,(112,107,99),66);m.box(0,.022,x,d,.008,.012,(112,107,99),66)
 add('env_manhole',m,70,.03,.72,.52,False,False)
 m=Mesh(); # bus stop pole; round yellow disk, green H without imported logo
  # Existing yellow plate is at 2.42m; overlay H on both faces, original pole preserved.
 for z in (-.032,.032):
  for x in (-.075,.075):m.box(x,2.28,z,.05,.28,.009,(37,105,51))
  m.box(0,2.395,z,.19,.05,.01,(37,105,51))
 m.box(0,1.53,0,.32,.49,.075,metal,66);m.box(0,1.55,-.043,.29,.45,.013,white)
 for i in range(7):m.box(0,1.58+i*.052,-.052,.23,.008,.004,(91,96,87))
 add('env_busstop',m,140,2.7,.5,1.5,False)
 m=Mesh(); # split fallen branch with smaller offshoots
 m.tube((-.56,.055,-.05),(.58,.095,.07),.075,.044,(91,70,43),64,n=8);m.tube((-.12,.08,0),(.15,.16,.36),.033,.012,(108,84,52),64,n=7);m.tube((.12,.08,.04),(.37,.14,-.27),.027,.01,(99,78,50),64,n=7);add('env_branch',m,44,.18,1.15,.7,False,False)
 m=Mesh(); # fern: tapered fronds with leaflets, full geometric silhouettes
 for k in range(7):
  a=math.tau*k/7+.13;d=np.array([math.cos(a),0,math.sin(a)]);u=np.array([-d[2],0,d[0]])
  def pt(t):return d*(.48*t)+[0,.13+.38*math.sin(t*2.15),0]
  last=np.array([0.,.025,0.])
  for i in range(1,7):
   t=i/7;q=pt(t);m.tube(last,q,.009,.006,(84,112,49),64,n=4);last=q
   leaf=(.11*(1-t)*math.sin(t*2.7)+.018)
   for s in (-1,1):m.leaf(q,q+u*s*leaf+d*.058+[0,.02,0],leaf*.30,(62+6*(i%3),111+4*(i%3),42))
  m.leaf(last,pt(1),.027,(80,120,49))
 add('env_fern',m,48,.53,1.05,.7,False,False)
 m=Mesh(); # mossy ground stones
 for x,z,w,h in [(-.12,-.05,.32,.10),(.16,.09,.21,.07),(.06,-.2,.15,.05)]:
  m.tube((x,0,z),(x,h,z),w/2,w*.29,(81,99,53),64,n=7)
 add('env_moss',m,37,.10,.55,.42,False,False)
 m=Mesh(); # small grass tussock with bent blades; no obstructive collision
 for i in range(19):
  a=i*2.39996;u=np.array([math.cos(a),0,math.sin(a)]);base=u*(.03+.09*(i%4)/3);h=.26+.045*(i%5);mid=base+u*.06+[0,h*.57,0];tip=base+u*.14+[0,h,0];v=np.array([-u[2],0,u[0]])*.022
  for t in [(base-v,base+v,mid+v*.45),(base-v,mid+v*.45,mid-v*.45),(mid-v*.45,mid+v*.45,tip)]:
   col=(104+i%4*11,126+i%3*9,56+i%5*4);m.tri(*t,col);m.tri(*t[::-1],col)
 add('env_tussock',m,58,.45,.52,.45,False,False)
 return out

def create_core():
 src=B/'core-867a4004.bin';raw=gzip.decompress(src.read_bytes());n=struct.unpack_from('<I',raw,4)[0];j=json.loads(raw[8:8+n]);base=(8+n+3)&~3
 arrays={k:np.frombuffer(raw,'<'+t,c,base+o).copy() for k,(o,c,t) in j['a'].items()}
 catalogue=models();p=[];norm=[];col=[];uv=[];ix=[];at=len(arrays['mi']);start=len(arrays['mp'])//3
 for name,(m,meta,solid) in catalogue.items():
  count=len(m.p);meta['lod']=[[at,count]];j['models'].append(meta);at+=count;p.extend(m.p);norm.extend(m.n);col.extend(m.c);uv.extend(m.u);ix.extend(range(start,start+count));start+=count
 for k,a in [('mp',np.rint(np.asarray(p)*200)),('mn',norm),('mu',uv),('mc',col),('mi',ix)]:arrays[k]=np.concatenate((arrays[k],np.asarray(a).ravel().astype(arrays[k].dtype)))
 data=bytearray()
 for k,a in arrays.items():
  while len(data)%4:data.append(0)
  j['a'][k]=[len(data),len(a),a.dtype.str[1:]];data.extend(a.tobytes())
 head=json.dumps(j,separators=(',',':')).encode();r=bytearray(b'BDC2'+struct.pack('<I',len(head))+head)
 while len(r)%4:r.append(0)
 r+=data;packed=gzip.compress(r,compresslevel=9,mtime=0);name='core-environment-'+hashlib.sha256(packed).hexdigest()[:8]+'.bin';(B/name).write_bytes(packed)
 return [name,len(packed),len(r)],{m['name']:i for i,m in enumerate(j['models'])},catalogue
if __name__=='__main__':print(create_core()[0])
