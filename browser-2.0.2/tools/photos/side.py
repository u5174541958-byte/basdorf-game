# which plots lie left and right in front of a photo: side.py lat/lng/heading ...
import sys,math,pickle,numpy as np
sys.path.insert(0,'/home/claude/sv')
from pts import xz
from shapely.geometry import Polygon,LineString
Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'))
FL=[]
for z in Z:
    for s,_,P in z['f']:FL.append((z,[(p[0],p[1]) for p in P]))
    for h in z['h']:FL.append((z,[(p[0],p[1]) for p in h[3]]))
for a in sys.argv[1:]:
    la,ln,hd=[float(v) for v in a.split('/')];p=xz(la,ln);h=math.radians(hd);f=np.array([math.sin(h),math.cos(h)]);r=np.array([math.cos(h),-math.sin(h)]);R={}
    for z,P in FL:
        Q=np.array(P)-p;u,v=Q@f,Q@r;m=(abs(v)<13)&(u>-4)&(u<62)
        if m.any():
            k=(z['n'],'R' if np.median(v[m])>0 else 'L');q=R.setdefault(k,[99,-99,99,z['adr']]);q[0]=min(q[0],u[m].min());q[1]=max(q[1],u[m].max());q[2]=min(q[2],abs(v[m]).min())
    print(a,'at',np.round(p,1))
    for s in 'LR':print('  ',s,'; '.join(f"{k[0]} ({q[3]}) {q[0]:.0f}..{q[1]:.0f} off {q[2]:.0f}" for k,q in sorted(R.items(),key=lambda t:t[1][0]) if k[1]==s))
