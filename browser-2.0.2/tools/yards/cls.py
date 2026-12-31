# colliders of the old map: assumed fence (goes), seen fence, hedge, wall
import pickle,json,numpy as np,collections,math
from scipy.spatial import cKDTree
from game import ground
E=pickle.load(open('extract.pkl','rb'));F=json.load(open('oldf.json'));W=E['W'];A=np.array([q[2:] for q in W],float)
def pts(l,st=.1):
    o=[]
    for (a,b) in l:
        n=max(2,int(math.dist(a,b)/st)+1);u=np.linspace(0,1,n)[:,None];o.append(np.array(a)+(np.array(b)-np.array(a))*u)
    return np.vstack(o)
Ka=cKDTree(pts([s['e'] for s in F if s['ass']]));Ks=cKDTree(pts([s['e'] for s in F if not s['ass']]))
H=[i for i in E['I'] if i[2] in(18,19)];Kh=cKDTree(np.array([[i[3],i[5]] for i in H]));Hy=np.array([[i[4],i[8]*1.24,i[9],i[7]] for i in H])
g=ground((A[:,0]+A[:,2])/2,(A[:,1]+A[:,3])/2);hh=np.maximum(A[:,5],A[:,6])-A[:,4];top=np.maximum(A[:,5],A[:,6])-g;C=[]
for i,a in enumerate(A):
    c='wall'
    if hh[i]<4.2 and top[i]<3.4:
        n=max(3,int(math.hypot(a[2]-a[0],a[3]-a[1])/.4)+1);u=np.linspace(.04,.96,n)[:,None];p=a[:2]+(a[2:4]-a[:2])*u
        if (Ka.query(p)[0]<.11).mean()>.8 and .75<top[i]<1.75:c='ass'
        elif (Ks.query(p)[0]<.11).mean()>.8:c='seen'
        else:
            m=(a[:2]+a[2:4])/2;d,k=Kh.query(m,k=2)
            if d[0]<1.25 and top[i]<3.2:c='hedge'
    C.append(c)
print(collections.Counter(C),'top of walls',np.percentile(top[[c=='wall' for c in C]],[1,5,25,50]).round(2))
json.dump([[q[0],q[1],*[round(float(v),3) for v in q[2:]],c,round(float(t),2)] for q,c,t in zip(W,C,top)],open('walls.json','w'))
