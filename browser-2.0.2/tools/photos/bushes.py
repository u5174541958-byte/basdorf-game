# thickets of 1.4 to 4.5 m along the streets that the survey shows and the game lacks -> bush.pkl
import sys,json,math,pickle,random,collections,numpy as np,cv2
sys.path.insert(0,'/home/claude/rl')
from free import *
import free
from yardhit import yardhit
MD=json.load(open('/home/claude/vg/models.json'));T=pickle.load(open('trees.pkl','rb'))['inst'];rng=random.Random(41)
HS=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');NV=np.load('/home/claude/geo/ndvi.npy',mmap_mode='r')
h=cv2.blur(np.asarray(HS,np.float32),(5,5))[2::5,2::5]/100;nv=np.asarray(NV[2::5,2::5],np.float32);n=h.shape[0];B=np.zeros((n,n),np.uint8)
for p in pickle.load(open('/home/claude/sv/houses.pkl','rb'))[3]:
    if p.area>2:
        g=p.buffer(1.3)
        for q in (g.geoms if hasattr(g,'geoms') else [g]):cv2.fillPoly(B,[np.array([((x+520),(1520-z)) for x,z in q.exterior.coords]).round().astype(np.int32)],1)
G=np.zeros((n,n),np.uint8);small=cv2.erode(h,np.ones((3,3)))   # wider than a post or a parked car edge
for q in X['I']:
    if 14<=q[2]<=19:cv2.circle(G,(int(round(q[3]+520)),int(round(1520-q[5]))),max(1,int(round(MD[q[2]]['w']*q[7]*.6+.7))),1,-1)
for t in [(q[3],q[5]) for q in X['I'] if q[2]<=13]+[(t[1],t[3]) for t in T]:cv2.circle(G,(int(round(t[0]+520)),int(round(1520-t[1]))),1,1,-1)
D=np.ones((n,n),np.uint8)
for w in net.ways():
    if w.name:cv2.polylines(D,[np.stack([w.P[:,0]+520,1520-w.P[:,1]],1).round().astype(np.int32)],False,0,1)
d=cv2.distanceTransform(D,cv2.DIST_L2,5);P=np.zeros((n,n),np.uint8)
for g in (PV.geoms if hasattr(PV,'geoms') else [PV]):cv2.fillPoly(P,[np.array([((x+520),(1520-z)) for x,z in g.buffer(.6).exterior.coords]).round().astype(np.int32)],1)
m=(h>1.3)&(h<4.6)&(nv>20)&(B==0)&(P==0)&(G==0)&(d<26)&(d>3)&(small>.7);lab=cv2.blur(m.astype(np.float32),(3,3));print('cells',int(m.sum()))
key=np.where(m&(lab>.6),lab*10+h,0);o=np.argsort(-key,axis=None)[:int((key>0).sum())];new=[];st=collections.Counter();u=m.copy()
for f in o:
    i,j=divmod(int(f),n)
    if not u[i,j]:continue
    x,z=j-520+.5+rng.uniform(-.3,.3),1520-i-.5+rng.uniform(-.3,.3);w=ok(x,z,.35)
    if w and w not in('tree','shrub'):st[w]+=1;u[i,j]=False;continue
    H=float(h[i,j]);k=rng.choice([14,15,16,17]);s=H/MD[k]['h'];r=min(max(.85,s*.8),2.1);y=float(ground(x,z))
    new.append([k,round(x,2),round(y-.08,3),round(z,2),round(rng.random()*6.283,3),round(r,3),round(min(s,2.7),3),round(r,3)]);free.own.append((x,z));st['new']+=1
    cv2.circle(uu:=u.astype(np.uint8),(j,i),max(1,int(round(r*.75))),0,-1);u=uu.astype(bool)
# the edge of the wood east of the main street is closed down to the ground on the photos (2009845929, 2009846121, 2029091225)
TA=np.array([(q[3],q[5]) for q in X['I'] if q[2]<=13]+[(t[1],t[3]) for t in T],float);KA=cKDTree(TA);W=[w for w in net.ways() if w.name=='Prenzlauer Straße'];last=None
for w in W:
    for p,t in zip(w.P[::3],w.T[::3]):
        if not 575<p[1]<900:continue
        n=np.array([-t[1],t[0]]);n=n if n[0]>0 else -n
        for off in(8.2,9.9,11.8,13.8,16.):
            if rng.random()<.42:continue
            x,z=p+n*(off+rng.uniform(-.6,.6))+t*rng.uniform(-.7,.7)
            if KA.query((x,z),3)[0][-1]>9 or ok(x,z,.45) not in('','tree') or free.own and min(math.hypot(a-x,b_-z) for a,b_ in free.own[-400:])<1.25:continue
            H=rng.uniform(1.3,2.9);k=rng.choice([14,15,16,17]);s=H/MD[k]['h'];r=min(max(.9,s*.95),1.9);y=float(ground(x,z));new.append([k,round(float(x),2),round(y-.08,3),round(float(z),2),round(rng.random()*6.283,3),round(r,3),round(s,3),round(r,3)]);free.own.append((x,z));st['edge of the wood']+=1
print(dict(st));pickle.dump(new,open('bush.pkl','wb'));A=np.array([t[6]*1.6 for t in new]);print('height',np.percentile(A,[5,50,95]).round(1));g=collections.Counter((math.floor(t[1]/153.6),math.floor(t[3]/153.6)) for t in new);print(len(g),g.most_common(6))
