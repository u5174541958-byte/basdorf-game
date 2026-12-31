# houses of the first map whose height is wrong (survey of 1 May 2026): their old body goes, newb.py builds the measured one -> hide.pkl
import sys,pickle,collections,numpy as np,math
sys.path.insert(0,'/home/claude/au');from lib import load,ground
from shapely.geometry import Point,Polygon
from shapely import contains_xy,prepare
W_,R_,H_,FP,HP=pickle.load(open('/home/claude/sv/houses.pkl','rb'))
IDS=[2061,2072,2172,2239,2092,2032,1824]+[j for j,p in enumerate(FP) if p.distance(Point(1473.5,667.))<1.2 and j!=2092]
if __name__=='__main__':
    print([(j,round(FP[j].area),[round(v) for v in FP[j].centroid.coords[0]]) for j in IDS]);O=collections.defaultdict(lambda:{'n':[],'f':[]});cn=collections.Counter()
    for j in IDS:
        q=FP[j].buffer(.85);prepare(q);x0,z0,x1,z1=q.bounds
        for a in range(math.floor(x0/153.6),math.floor(x1/153.6)+1):
            for b in range(math.floor(z0/153.6),math.floor(z1/153.6)+1):
                for kind in 'nf':
                    d=load(f'{a},{b}',kind)
                    if d is None:continue
                    I=d['I'];ok=(I<d['base']).all(1);V=d['V'][I];ins=contains_xy(q,V[:,:,0].ravel(),V[:,:,2].ravel()).reshape(-1,3).all(1)&ok;g=ground(V[:,:,0].mean(1),V[:,:,2].mean(1));up=V[:,:,1].max(1)-g;t=np.flatnonzero(ins&(up>-.6));O[f'{a},{b}'][kind]+=t.tolist();cn[j,kind]+=len(t)
                    if len(t):cn[j,kind,'top']=round(float(up[t].max()),1);cn[j,kind,'mat']=dict(collections.Counter(d['M'][I[t,0]].tolist()).most_common(6))
    print(dict(cn));pickle.dump(dict(hide={k:{a:sorted(set(b)) for a,b in v.items()} for k,v in O.items()},poly=[list(FP[j].exterior.coords) for j in IDS],ids=IDS),open('/home/claude/rl/hide.pkl','wb'));print({k:{a:len(b) for a,b in v.items()} for k,v in O.items()})
