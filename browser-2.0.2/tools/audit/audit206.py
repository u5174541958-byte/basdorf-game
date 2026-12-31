# how complete every zone is: counted from the data of the game, not guessed; zones as on the map of the game (lines at 500 m)
import sys,os,json,pickle,math,collections,numpy as np
sys.path.insert(0,'/home/claude/sv');sys.path.insert(0,'/home/claude/rl');sys.path.insert(0,'/home/claude/rd')
sys.argv=['x','40']
from marks17 import M,XZ
from pts import xz
import kvs,net,notes2 as Q
from scipy.spatial import cKDTree
W_,R_,H_,FP,HP=pickle.load(open('/home/claude/sv/houses.pkl','rb'));_,SEEN=pickle.load(open('/home/claude/rl/paint.pkl','rb'));Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'))
zone=lambda x,z:(2 if x>=500 else 0)+(1 if z>=500 else 0)
o={k:collections.Counter() for k in range(4)};own=set(HP.values())
for j,p in enumerate(FP):
    if p.area<14:continue
    k=zone(p.centroid.x,p.centroid.y);o[k]['buildings']+=1
    if p.area>=45:o[k]['houses']+=1;o[k]['houses with photo colours']+=j in SEEN
noted={n for n,v in Q.N.items() if v.get('F') is not None}|Q.OPEN
for q in Z:
    k=zone(*q['c'][:2]);o[k]['plots']+=1;o[k]['plots with the fence of a photo']+=q['n'] in noted
    for a,b in(('props','p'),('gates','g')):o[k][a]+=len(q.get(b,[]) or [])
S=[]
for l in open('/home/claude/sv/shots.txt'):
    a=l.split()
    if len(a)>1 and '/' in a[1]:
        try:S.append(xz(*map(float,a[1].split('/')[:2])))
        except Exception:pass
S+=[xz(*map(float,a.split('/'))) for a in '52.71087/13.44178 52.71116/13.44405 52.70882/13.43666 52.71242/13.43700 52.70885/13.43845 52.71022/13.43814 52.71389/13.43569 52.71285/13.43266 52.71758/13.43548 52.71736/13.43457 52.71392/13.44546'.split()]
KV=np.array([(p['x'],p['z']) for p in kvs.D.values()]);SE=cKDTree(np.r_[KV,np.array(S,float)]);AL=cKDTree(np.r_[KV,XZ]);miss=collections.Counter()
for w in net.ways():
    if not w.name or w.h in('track',):continue
    d=SE.query(w.P)[0];a=AL.query(w.P)[0]
    for p,e,f in zip(w.P,d,a):
        if not(-500<p[0]<1500 and -500<p[1]<1500):continue
        k=zone(*p);o[k]['street m']+=1;o[k]['street m on a photo']+=e<38;o[k]['street m with an open photo at all']+=f<30
        if f>=30:miss[(k,w.name)]+=1
X=pickle.load(open('/home/claude/yd/extract.pkl','rb'));NM=[m['name'] for m in json.load(open('/home/claude/vg/models.json'))];T=pickle.load(open('/home/claude/rl/trees.pkl','rb'))['inst'];TR=[(float(q[3]),float(q[5])) for q in X['I'] if q[2]<=13]+[(q[1],q[3]) for q in T if q[0]<=13];KT=cKDTree(TR)
for x,z in TR:o[zone(x,z)]['trees']+=1
for q in X['I']:
    if 14<=q[2]<=19:o[zone(float(q[3]),float(q[5]))]['bushes']+=1
ND=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');NV=np.load('/home/claude/geo/ndvi.npy',mmap_mode='r');i,j=np.mgrid[110:10090:10,110:10090:10];h=np.array(ND[i,j]);v=np.array(NV[i,j]);x=j/5-520;z=1520-i/5;c=(h>600)&(v>12)&(abs(x-500)<1000)&(abs(z-500)<1000);d=KT.query(np.c_[x[c],z[c]])[0];kz=(x[c]>=500)*2+(z[c]>=500)
for k in range(4):o[k]['crown cells']=int((kz==k).sum());o[k]['crown cells with a tree']=int((d[kz==k]<5.5).sum())
json.dump({k:{a:int(b) for a,b in v.items()} for k,v in o.items()},open('/home/claude/ad/audit206.json','w'),indent=1)
names=sorted({n for v in o.values() for n in v})
for n in names:print(f'{n:38s}',*[f'{o[k][n]:8d}' for k in range(4)])
pc=lambda a,b:[f'{100*o[k][a]/max(1,o[k][b]):7.0f}%' for k in range(4)]
print('houses with photo colours',*pc('houses with photo colours','houses'));print('fences of photos',*pc('plots with the fence of a photo','plots'));print('streets seen on photos',*pc('street m on a photo','street m'));print('streets with an open photo',*pc('street m with an open photo at all','street m'));print('crowns that have a tree',*pc('crown cells with a tree','crown cells'))
print('streets without any open photo:');[print('  zone',k,', '.join(f'{n} {m} m' for (a,n),m in miss.most_common() if a==k and m>40)) for k in range(4)]
