"""Generate articulated character, UV-mapped face and cockpit display in BDC2."""
from pathlib import Path
src=Path(__file__).with_name('build_actors.py').read_text()
exec(src.split('# Sculpted lower body')[0].replace('core-environment-55a3d340','core-mercedes-68ff92e3').replace('p*200','p*5000').replace('uvs.extend([0,0])','uvs.extend(uv(p,m))'))
from math import sin,cos,pi,exp
SKIN=(216,163,138);TEE=(32,31,37);DEN=(45,45,49);SOLES=(186,180,167)
def uv(p,m):
 x,y,z=p
 if m==104:
  u,v=((536-x*2250)/1536,(339-y*2300)/1024)
 elif m==107:u,v=(1210+x*129)/1536,(382-y*275)/1024
 elif m==105:u,v=.5+x/.288,.5-y/.162
 elif m==106:u,v=(1282-(x+.10)*675)/1536,(227-(y-.387)*605)/1024
 else:return [0,0]
 return np.clip(np.round([32767*u,32767*v]),0,32767).astype(int).tolist()
def rings(P,col,mat=64,segs=32,fold=0,face=False):
 pts=[]
 for y,w,d,z in P:
  row=[]
  for i in range(segs):
   a=2*pi*i/segs;v=cos(a);s=sin(a);r=1+fold*(sin(a*9+y*7)+.42*cos(a*15-y*11)+.34*sin(y*55+a*4))
   x=w*s*r;Z=z+d*v*r
   if face and v>0:
    def g(X,Y,W,H):return exp(-((abs(x)-X)/W)**2-((y-Y)/H)**2)
    Z+=v*(.021*g(0,-.032,.011,.021)+.012*g(0,-.012,.010,.038)+.009*g(.01,-.039,.009,.007)+.006*g(.035,.014,.028,.011)-.008*g(.036,0,.020,.013)+.011*g(.043,-.027,.023,.02)+.009*g(0,-.071,.029,.012)+.005*g(0,-.112,.026,.014))
   row.append(np.array([x,y,Z]))
  pts.append(row)
 N=[]
 for j,row in enumerate(pts):
  N.append([norm(np.cross(row[(i+1)%segs]-row[i-1],pts[min(len(pts)-1,j+1)][i]-pts[max(0,j-1)][i])) for i in range(segs)])
 for j in range(len(P)-1):
  for i in range(segs):
   k=(i+1)%segs
   for ids in [[(j,i),(j,k),(j+1,k)],[(j,i),(j+1,k),(j+1,i)]]:
    tri(*(pts[a][b] for a,b in ids),col,mat if not face or cos(2*pi*(i+.5)/segs)>0 else 64,[N[a][b] for a,b in ids])
 for j in [0,-1]:
  center=np.array([0,P[j][0],P[j][3]])
  for i in range(segs):tri(center,pts[j][i+j],pts[j][i-1-j],col)
# Vertical sections aligned with the portrait's hairline, brow, cheeks and jaw
pr=[(-.135,.013,.028,.048),(-.127,.032,.046,.032),(-.107,.055,.064,.016),(-.085,.067,.078,.004),(-.06,.072,.089,-.002),(-.03,.079,.095,-.008),(0,.078,.098,-.009),(.04,.081,.099,-.009),(.08,.078,.094,-.01),(.108,.065,.076,-.01),(.125,.025,.038,-.012)]
rings([[y]+[np.interp(y,[p[0] for p in pr],[p[i] for p in pr]) for i in range(1,4)] for y in np.linspace(-.135,.125,62)],SKIN,104,88,face=True)
for s in (-1,1):
 ell([s*.077,-.029,-.006],[.014,.033,.019],SKIN)
 ell([s*.088,-.03,-.003],[.005,.018,.009],(169,107,94),64,12,8)
# Hair mass and layered asymmetric ringlets around the centre part
ell([0,.021,-.054],[.096,.125,.082],(40,25,20))
ell([0,.102,-.001],[.092,.047,.088],(47,30,22))
rng=np.random.default_rng(42)
for s in [-1,1]:
 for i in range(39):
  a=(i+.45)*pi/39;back=(1-cos(a))/2;l=rng.uniform(-.014,.014)
  color=tuple(int(x*rng.uniform(.85,1.25)) for x in [57,36,26]);roots=[]
  for j in range(15):
   t=j/14;f=i*1.9+t*(15+back*5);h=.136+.011*sin(i*1.7)-t*(.080+back*.200+.072*sin(a)+l)
   r=.017+.098*sin(t*2.15)+.013*cos(f)+l*.52
   roots.append(np.array([s*(r*sin(a)+(.064*(1-back)**5+.012*sin(f))*t),h+.009*cos(f),r*cos(a)*1.13-.018+.009*sin(f)]))
  last=None
  for j,A in enumerate(roots):
   tangent=norm(roots[min(j+1,14)]-roots[max(j-1,0)])
   U=norm(np.cross(tangent,[0,0,1] if last is None else V));V=np.cross(U,tangent)
   row=[]
   for k in range(7):
    N=U*cos(k*2*pi/7)+V*sin(k*2*pi/7);row.append((A+(.0115*(1-(j/14)**3)+.0006)*N,N))
   if last:
    for k in range(7):
     for triad in [[last[k-1],row[k-1],row[k]],[last[k-1],row[k],last[k]]]:
      vv,ns=zip(*triad);tri(*vv,color,64,ns)
   last=row
  if i%4==0:ell(roots[8],[.016,.023,.016],color,64,10,7)
save('p_head')
rings([(-.085,.178,.105,0),(.025,.183,.113,0),(.10,.169,.108,0)],DEN)
rings([(.44,.084,.063,0),(.548,.055,.06,.003),(.65,.055,.059,.006)],SKIN)
rings([(-.045,.197,.133,.008),(-.031,.197,.133,.008),(.014,.192,.13,.004),(.048,.185,.127,0),(.083,.184,.128,.004),(.114,.178,.125,0),(.193,.174,.119,0),(.268,.179,.119,0),(.342,.19,.127,0),(.395,.194,.12,0),(.425,.208,.107,0),(.453,.207,.09,0),(.476,.150,.078,0),(.495,.084,.068,0)],TEE,107,60,.028)
beam([0,.483,0],[0,.497,0],.083,(41,40,44),64,36,.077)
ell([-.1,.387,.109],[.036,.041,.009],TEE,106,24,12)
save('p_body',True)
ell([0,-.024,0],[.074,.070,.08],TEE)
rings([(-.29,.047,.049,0),(-.23,.055,.056,0),(-.10,.066,.067,0)],SKIN)
rings([(-.216,.081,.085,0),(-.203,.082,.086,0),(-.146,.079,.081,0),(-.082,.081,.084,0),(-.025,.08,.084,0),(.013,.072,.077,0)],TEE,64,32,.035)
save('p_uarm',True)
ell([0,0,0],[.048,.046,.048],SKIN)
rings([(-.26,.029,.034,0),(-.174,.033,.038,0),(-.077,.046,.05,0),(-.035,.048,.05,0),(0,.046,.048,0)],SKIN)
save('forearm')
def palm(grip):
 ell([0,-.037,0],[.029,.056,.042],SKIN,64,16,10)
 for i in range(4):
  z=(i-1.5)*.018
  end=-.11+abs(i-1)*.008
  path([[0,-.059,z],[.005,end,z],[.028 if grip else .013,end+(.003 if grip else -.026),z],[.048 if grip else .019,end+(.024 if grip else -.039),z]],.009,SKIN,64,8)
 beam([0,-.024,.029],[.03,-.071,.043],.015,SKIN,64,10,.011)
palm(False);save('hand_idle');palm(True);save('hand_grip')
ell([0,-.037,0],[.099,.098,.103],DEN)
rings([(-.432,.073,.078,.002),(-.39,.075,.08,.003),(-.344,.076,.08,0),(-.24,.083,.086,0),(-.056,.098,.103,0)],DEN,64,32,.024)
save('p_thigh',True)
ell([0,0,0],[.072,.067,.077],DEN)
rings([(-.397,.068,.071,0),(-.372,.071,.074,.004),(-.352,.068,.073,.007),(-.314,.064,.066,0),(-.24,.063,.071,-.004),(-.122,.073,.079,-.008),(0,.071,.077,0)],DEN,64,32,.035)
rings([(-.47,.062,.14,.064),(-.451,.066,.143,.064),(-.443,.065,.141,.064)],SOLES)
rings([(-.444,.065,.141,.064),(-.424,.064,.14,.064),(-.402,.059,.114,.046),(-.369,.057,.076,0)],(24,24,28))
for i in range(4):beam([-.034,-.382-i*.007,.067+i*.019],[.034,-.381-i*.007,.067+i*.019],.003,(124,123,128),64,6)
save('p_shin',True)
# Aluminium rim and deep mounting base. Local -Z faces the seats.
box([0,0,.053],[.267,.154,.094],TRIM)
box([0,0,.011],[.315,.187,.021],SIL,100)
box([0,0,.006],[.311,.183,.015],BLACK)
quad([-.144,.081,-.002],[.144,.081,-.002],[.144,-.081,-.002],[-.144,-.081,-.002],BLACK,105)
save('car_display')
def pack():
 exec(('out=bytearray();newmeta={}'+src.split('out=bytearray();newmeta={}')[1]).replace('core-driving-','core-avatar-').replace('driving-core','avatar-core'),globals())
pack()
