# walls and roofs of the houses seen on the street photos get the colours seen there -> paint.pkl {(part,kind): (vertices, [(material, r,g,b, [vertex numbers])])}
import sys,pickle,collections,math,numpy as np
sys.path.insert(0,'/home/claude/au');sys.path.insert(0,'/home/claude/sv')
from lib import *
import notes2 as q
from shapely import points
from shapely.strtree import STRtree
W,R,H,FP,HP=pickle.load(open('/home/claude/sv/houses.pkl','rb'));ND={k:pickle.load(open(f'/home/claude/au/nudge_{k}.pkl','rb')) for k in 'nf'}
# ---- which building gets what
B=collections.defaultdict(dict)
for n,v in q.N.items():
    if n in HP:B[HP[n]].update({k:v[k] for k in('W','R','U','D','shut','flowers','shutters','solar','W2') if k in v and v[k]})
for j,v in q.B.items():
    if v:B[j].update({k:x for k,x in v.items() if x is not None})
# buildings met by the line of sight
from photo import ray
for kind,ph,px,off,k in q.O:
    if kind=='hit':
        j,d=ray(ph,px)
        if j is not None:B[j].update({a:x for a,x in k.items() if a in('W','R')});print('seen',ph,px,'-> building',j,'at',round(d,1),'m')
MW={'pl':0,'br':2,'wd':7,'st':1,'sheet':5};MR={'tile':3,'felt':4,'sheet':5,'flat':4}
WALL={0,1,2,5,7,108,109,110,111,153,64};ROOF={3,4,5,9,19,20,21,22,23}
ids=[j for j in B if FP[j].area>6];T=STRtree([FP[j].buffer(.45) for j in ids]);out={};used=collections.Counter();what=[]
for kind in 'nf':
    for k in parts(kind):
        d=load(k,kind);I=d['I'];Q=d['V'][I];c=Q.mean(1);i,j=T.query(points(c[:,0],c[:,2]),predicate='within')
        if not len(i):continue
        g=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);a=np.linalg.norm(g,axis=1)/2;ny=g[:,1]/np.maximum(a*2,1e-9);M=d['M'][I[:,0]].astype(int);C=d['C'][I[:,0]][:,:3];L=[];P0=np.isin(d['P'],[0,1])
        for u in np.unique(j):
            b=ids[u];t=i[j==u];t=t[P0[t]&(a[t]>.004)];v=B[b]
            for key,mats,sel in(('W',WALL,abs(ny[t])<.25),('R',ROOF,abs(ny[t])>.12)):
                if key not in v:continue
                s=t[sel&np.isin(M[t],list(mats))]
                if not len(s):continue
                h=collections.Counter()
                lift=collections.Counter();lo=min(c[s][:,1])
                for x in s:
                    z_=(int(M[x]),*map(int,C[x]));h[z_]+=a[x];lift[z_]+=a[x]*(c[x,1]-lo)
                tot=sum(h.values());keep={c_ for c_,ar in h.items() if ar>(.16 if key=='W' else .10)*tot or key=='R'}
                if key=='W':        # plinths and dark trims stay what they are
                    top=h.most_common(1)[0][0];keep={c_ for c_ in keep if c_==top or lift[c_]/h[c_]>1.15}
                m,rgb=v[key]
                if m in('br','sheet'):l_=.3*rgb[0]+.59*rgb[1]+.11*rgb[2];rgb=tuple(int(min(255,(q_*.55+l_*.45)*1.12)) for q_ in rgb)
                mat=(MW if key=='W' else MR)[m]
                if key=='R' and m=='flat':s=s[abs(ny[s])>.9]
                w=sorted({int(x) for y in s if (int(M[y]),*map(int,C[y])) in keep for x in I[y]});L.append((mat,*rgb,w));used[kind,key]+=1
                if kind=='n':what.append((b,key,k,len(w)))
        if L:
            cnt=ND[kind][k][0] if k in ND[kind] else len(d['V']);L=[(m,r,g_,b_,[x for x in w if x<cnt]) for m,r,g_,b_,w in L];out[k,kind]=(cnt,L)
pickle.dump((out,dict(B)),open('/home/claude/rl/paint.pkl','wb'));print('buildings',len(B),'painted',dict(used),'parts',len(out),'corners',sum(len(w[4]) for _,l in out.values() for w in l))
miss=[b for b in B if ('W' in B[b] or 'R' in B[b]) and b not in {x[0] for x in what}];print('nothing found for',miss)
