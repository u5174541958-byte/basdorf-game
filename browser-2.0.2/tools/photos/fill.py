# second look at the tree cover: where the survey shows a crown and the game still has a hole wide enough, a tree is planted (near streets and ways only) -> fill_raw.pkl
import sys,json,math,pickle,collections,numpy as np,cv2
sys.path.insert(0,'/home/claude/rl')
from free import *
import free
from yardhit import yardhit
MD=json.load(open('/home/claude/vg/models.json'));T=pickle.load(open('trees.pkl','rb'))['inst'];SW=pickle.load(open('swap.pkl','rb'))[1]
HS=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');NV=np.load('/home/claude/geo/ndvi.npy',mmap_mode='r');RGB=np.load('/home/claude/geo/rgbi.npy',mmap_mode='r')
h=cv2.blur(np.asarray(HS,np.float32),(5,5))[2::5,2::5]/100;nv=np.asarray(NV[2::5,2::5],np.float32);n=h.shape[0];B=np.zeros((n,n),np.uint8)
FP=[p for p in pickle.load(open('/home/claude/sv/houses.pkl','rb'))[3] if p.area>6]
for p in FP:
    g=p.buffer(1.4)
    for q in (g.geoms if hasattr(g,'geoms') else [g]):cv2.fillPoly(B,[np.array([((x+520),(1520-z)) for x,z in q.exterior.coords]).round().astype(np.int32)],1)
veg=(h>4)&(h<33)&(B==0)&(nv>12);G=np.zeros((n,n),np.uint8);free.own+=[(t[1],t[3]) for t in T]
for x,z,w in [(q[3],q[5],MD[q[2]]['w']*q[7]) for q in X['I'] if q[2]<=13]+[(t[1],t[3],MD[t[0]]['w']*t[5]) for t in T+SW]:cv2.circle(G,(int(round(x+520)),int(round(1520-z))),max(2,int(round(w+1.0))),1,-1)
D=np.ones((n,n),np.uint8)
for w in [w for w in net.ways() if w.name]:cv2.polylines(D,[np.stack([w.P[:,0]+520,1520-w.P[:,1]],1).round().astype(np.int32)],False,0,1)
d=cv2.distanceTransform(D,cv2.DIST_L2,5);LIM=float(sys.argv[1]) if len(sys.argv)>1 else 45
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)).astype(np.float32);mis=(veg&(G==0)&(d<LIM+4)).astype(np.float32);cnt=cv2.filter2D(mis,-1,K,borderType=cv2.BORDER_CONSTANT);print('cells',int(mis.sum()),'full',K.sum())
key=cnt*100+h;key[(cnt<12)|(d>LIM)|(d<3.2)]=0;o=np.argsort(-key,axis=None)[:int((key>0).sum())];new=[];st=collections.Counter()
for f in o:
    i,j=divmod(int(f),n)
    w=mis[max(0,i-2):i+3,max(0,j-2):j+3];
    if w.shape!=(5,5) or (w*K).sum()<12:st['filled meanwhile']+=1;continue
    x,z=j-520+.5,1520-i-.5;H=float(np.percentile(np.asarray(HS[i*5-5:i*5+10,j*5-5:j*5+10]),92))/100
    if not 4<H<33:continue
    pl=bool(contains_xy(PV,x,z));q=None
    for r in(0,.7,1.4,2.1):
        for a in np.arange(0,6.28,6.3 if r==0 else .8):
            p=(x+r*math.cos(a),z+r*math.sin(a))
            if not ok(p[0],p[1],.12,pl or bool(contains_xy(PV,*p))) and not yardhit(*p):q=p;break
        if q:break
    if q is None:st['no room']+=1;w*=0;continue
    b=(slice(i*5-4,i*5+9),slice(j*5-4,j*5+9));nvv=float(np.median(NV[b]));c=np.median(np.array(RGB[b[0],b[1],:3]).reshape(-1,3),0);new.append((round(q[0],2),round(q[1],2),H,nvv,c.tolist(),'',float(d[i,j])));free.own.append(q);st['new']+=1;st['on a plot']+=pl
    rad=max(2,int(round(min(6.,1.2+.24*H)*.5+1.1)));cv2.circle(mis,(j,i),rad,0,-1)
print(dict(st));A=np.array([t[2] for t in new]);print('height',np.percentile(A,[5,25,50,75,95]).round(1));pickle.dump(new,open('fill_raw.pkl','wb'))
g=collections.Counter((math.floor(t[0]/153.6),math.floor(t[1]/153.6)) for t in new);print('parts',len(g),'largest',g.most_common(8))
