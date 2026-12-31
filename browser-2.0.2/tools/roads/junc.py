# junctions of the street network: node -> arms (way, direction out, half widths, street name, class)
from net import *
def build(R=None,minor=False):
    R=R or ways();D=collections.defaultdict(list)
    for w in R:
        if w.h=='track' and not w.name and not minor:continue
        if w.h=='service' and not minor and not w.name and w.t.get('service')=='driveway':continue
        for k,n in enumerate(w.refs):
            for s in(-1,1):
                if 0<=k+s<len(w.refs):D[n].append((w,k,s))
    J=[]
    for n,l in D.items():
        if len(l)<3:continue
        p=np.array(pos[n])
        if not inn(p):continue
        A=[]
        for w,k,s in l:
            q=np.array([pos[r] for r in(w.refs[k:] if s>0 else w.refs[:k+1][::-1])]);P,u=resample(q,.5);m=min(len(P)-1,24);d=P[m]-P[min(4,m-1)];d=d/max(np.hypot(*d),1e-9);A.append(dict(w=w,dir=d,ang=math.degrees(math.atan2(d[0],d[1]))%360,P=P,name=w.name,h=w.h,sgn=s,len=u[-1]))
        J.append(dict(n=n,p=p,A=sorted(A,key=lambda a:a['ang'])))
    return J
if __name__=='__main__':
    J=build();print(len(J))
    for j in sorted(J,key=lambda j:(-j['p'][1])):print(j['n'],j['p'].round(1),[(a['name'] or a['h'][:4],round(a['ang'])) for a in j['A']])
