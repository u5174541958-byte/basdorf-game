# species, size and turn of the missing street trees; the old avenue of the main street is closed up as on the photos -> trees.pkl
import sys,json,math,pickle,random,collections,numpy as np
sys.path.insert(0,'/home/claude/rl')
from free import *
import free
from yardhit import yardhit
import cover
MD=json.load(open('/home/claude/vg/models.json'));IX={m['name']:i for i,m in enumerate(MD)};T0=pickle.load(open('/home/claude/rl/trees_raw.pkl','rb'));T0+=pickle.load(open('/home/claude/rl/fill_raw.pkl','rb')) if len(sys.argv)>1 else [];FPS=[p for p in pickle.load(open('/home/claude/sv/houses.pkl','rb'))[3] if p.area>6];HT=STRtree(FPS)
T0=[t for t in T0 if not yardhit(t[0],t[1])];free.own+=[(t[0],t[1]) for t in T0];tn=np.array([(q[3],q[5]) for q in X['I'] if any(t in NM[q[2]] for t in('linden','maple','oak','horn','fruit','birch','pine','spruce'))],float);tk=[NM[q[2]] for q in X['I'] if any(t in NM[q[2]] for t in('linden','maple','oak','horn','fruit','birch','pine','spruce'))];K=cKDTree(tn);HS=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');rng=random.Random(41);out=[];st=collections.Counter()
def put(x,z,H,kind,young=False):
    p=Point(x,z);j=HT.nearest(p);room=max(1.5,FPS[int(j)].distance(p)+.9)
    if cover.covered(x,z):st['under a roof, left out']+=1;return
    rr=cover.room(x,z);room=min(room,max(1.2,rr+.9)) if rr==rr else room
    nm={'decid':rng.choice(['linden1','linden2','maple1','maple1','horn1','oak1']),'avenue':rng.choice(['maple1','maple1','linden1','linden2','horn1']),'pine':rng.choice(['pine1','pine2','pine3']),'birch':rng.choice(['birch1','birch2']),'spruce':rng.choice(['spruce1','spruce2'])}[kind];m=MD[IX[nm]];s=H/m['h'];w=s
    if kind in('decid','avenue'):w=min(1.12,s*(.92+.14*rng.random()))
    if kind=='pine':w=min(1.2,s)
    w=max(.35,min(w,room/m['w']*1.05));y=float(ground(x,z));out.append([IX[nm],round(x,2),round(y-.06,3),round(z,2),round(rng.random()*6.283,3),round(w,3),round(s,3),round(w,3)]);st[kind]+=1
    r=(.17 if kind in('decid','avenue') else .14)*max(.6,w)+.03;SOL.append([x,z,r,y-.2,y+3.5])
    if young:YOUNG.append((x,z,y))
SOL=[];YOUNG=[]
for x,z,H,nv,(r,g,b),nm,d in T0:
    near=[tk[int(i)] for i in np.atleast_1d(K.query((x,z),6)[1])];pn=sum('pine' in t or 'spruce' in t for t in near);lum=(r+g+b)/3
    if nv<18 or (g-r>9 and nv>=36 and lum>84) or (g-r>13 and lum>92):k='decid'
    elif H>9 and pn>=3:k='pine'
    elif lum<78 and H>6:k='pine' if rng.random()<.8 else 'spruce'
    else:k='birch' if rng.random()<.35 else 'decid'
    if k=='decid' and nm in('Prenzlauer Straße',):k='avenue'
    put(x,z,min(H,24. if k=='pine' else 18.5),k)
base=len(out)
# the avenue: photos show old maples and limes on both sides between Tannenstrasse and the wood, gaps only at shops and junctions
A=[w for w in net.ways() if w.name=='Prenzlauer Straße' and w.P[:,1].min()<690];free.own+=[tuple(p) for p in []]
for sd in(1,-1):
    s=0;pts=np.concatenate([w.P for w in A]);tt=np.concatenate([w.T for w in A]);tt=np.where((tt[:,1]<0)[:,None],-tt,tt);o=np.argsort(pts[:,1]);pts,tt=pts[o],tt[o];last=-1e9
    for p,t in zip(pts,tt):
        if not -500<p[1]<690 or -400<p[1]<-300 and sd<0 or 250<p[1]<330 or 60<p[1]<190 and sd<0 and rng.random()<.35:continue
        if p[1]-last<11:continue
        n=np.array([-t[1],t[0]])*sd;ok_=None
        for off in(5.6,6.1,5.2,6.7,7.4):
            q=p+n*off;d1=K.query(q)[0];d2=min([math.hypot(a[1]-q[0],a[3]-q[1]) for a in out] or [99])
            if d1<9.5 or d2<9.5:ok_=None;break
            if not ok(q[0],q[1],.1) and net.sd(*q)<-1.0:ok_=q;break
        if ok_ is None:continue
        q=ok_;last=p[1];yg=rng.random()<.26;put(float(q[0]),float(q[1]),rng.uniform(5.2,7.5) if yg else rng.uniform(12.5,17.),'avenue',yg);free.own.append((float(q[0]),float(q[1])))
print('from the height model',base,'avenue closed up with',len(out)-base,dict(st),'young with stakes',len(YOUNG));pickle.dump(dict(inst=out,solid=SOL,young=YOUNG),open('/home/claude/rl/trees.pkl','wb'))
