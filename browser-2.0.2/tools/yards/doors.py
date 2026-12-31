# doors and garage gates that the game draws: x,z,normal,width,height,sill,kind
import pickle,json,numpy as np,collections,math
from game import M,D as DD,ground
from shapely.geometry import Point
from shapely.strtree import STRtree
E=pickle.load(open('extract.pkl','rb'));PR=pickle.load(open('props.pkl','rb'))
H={40,41,42,43,52,53,54,49};GAR={44,45,46,48,51};Q=collections.defaultdict(list)
for k,i,q,P,n,wh in E['DR']:Q[(k,q,round(float(n[0]),2),round(float(n[2]),2),round(float(wh[0]),2),round(float(wh[1]),2),round(float(P.mean(0)@n),1))].append((int(i),P,n))
R=[]
for (k,q,*_),l in Q.items():
    l.sort(key=lambda t:t[0]);u=[]
    for i,P,n in l:                                   # two triangles of one opening follow each other
        if u and i-u[-1][0]<=2 and np.min(np.linalg.norm(P[:,None]-u[-1][1][None],axis=2))<.02:u[-1]=(i,np.vstack([u[-1][1],P]),n)
        else:u.append((i,P,n))
    for i,P,n in u:
        a,b=P.min(0),P.max(0);c=(a+b)/2;w=math.hypot(b[0]-a[0],b[2]-a[2]);R.append([float(c[0]),float(c[2]),float(n[0]),float(n[2]),float(w),float(b[1]-a[1]),float(a[1]),'h' if q in H else 'g' if q in GAR else 'u',int(q)])
for v in json.load(open(DD+'fronts.json')).values():
    for x,z,nx,nz,L,g,Hh,area,mat,s in v.get('doors',[]):
        util=area<50 or Hh<2.5;dbl=util and L>=2.95 and area>=12;w=min(2.85,L-.45) if dbl else 1.01;o=-.22*L if L>5.1 else 0;R.append([x-o*nz,z+o*nx,nx,nz,w,min(Hh-.13,2.16),g-.03,'g' if dbl else 'u' if util else 'h',900])
for v in json.load(open(DD+'districts.json')).values():
    for r in v:
        if r[0]=='wall':
            _,x,y,z,a,b,c,d,s,num=r[:10];wide=d and b>=3.25;w=min(2.72,b-.58) if wide else 1.04;o=-b*.205 if b>=5.8 else 0;R.append([x-o*a[1],z+o*a[0],a[0],a[1],w,2.1,y,'g' if wide else 'u' if d else 'h',901])
        if r[0]=='trim':
            _,x,y,z,a,b,c,d=r[:8]
            for l,t,B,T,i,vv in d:
                if B<.42 and T-B>1.78:o=(l+t)/2;R.append([x-o*a[1],z+o*a[0],a[0],a[1],t-l,T-B,y+B,'h',902])
g=ground([r[0]+r[2]*.5 for r in R],[r[1]+r[3]*.5 for r in R])
R=[r+[float(r[6]-q)] for r,q in zip(R,g) if np.isfinite(q)]
json.dump(R,open('doors.json','w'))
print(len(R),collections.Counter(r[7] for r in R),'sill above ground',np.percentile([r[9] for r in R if r[7]=='h'],[1,10,50,90,99]).round(2),'widths',np.percentile([r[4] for r in R if r[7]=='h'],[1,50,99]).round(2))
pr=[r for r in PR['R'] if r['priv']];T=STRtree([Point(r[0],r[1]) for r in R]);c=collections.Counter()
for p in pr:
    near=[R[i] for i in T.query(p['g'].buffer(.3)) if p['g'].buffer(.3).contains(Point(R[i][0],R[i][1]))]
    h=[r for r in near if r[7]=='h' and r[9]<1.6];z=(0 if p['g'].centroid.y<500 else 1) if p['g'].centroid.x<500 else (2 if p['g'].centroid.y<500 else 3)
    c[(z,'house door' if h else 'no door')]+=1;c[(z,'garage gate' if any(r[7]=='g' for r in near) else 'no garage')]+=1
print(sorted(c.items()))
