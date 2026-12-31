# windows of the game: centre, normal, size, sill above ground (for balconies)
import json,pickle,numpy as np,collections,math
from game import *
Q=[]
for k in parts:
    p=Part(k);m=p.mesh()
    if not m:continue
    P,Nn,mt,uv,col,ix=m;s=np.flatnonzero(mt[ix[:,0]]==32);last=None
    for i in s:
        c=col[ix[i][0]];q=int(c[2])
        if q>=40:last=None;continue
        V=P[ix[i]];n=Nn[ix[i][0]]
        if last and i-last[0]<=2 and last[3]==q and np.min(np.linalg.norm(V[:,None]-last[1][None],axis=2))<.02 and abs(n-last[2]).max()<.02:
            W=np.vstack([last[1],V]);a,b=W.min(0),W.max(0);Q.append([float((a[0]+b[0])/2),float((a[2]+b[2])/2),float(n[0]),float(n[2]),float(math.hypot(b[0]-a[0],b[2]-a[2])),float(b[1]-a[1]),float(a[1]),q]);last=None
        else:last=(i,V,n,q)
g=ground([r[0]+r[2]*.5 for r in Q],[r[1]+r[3]*.5 for r in Q]);Q=[r+[float(r[6]-h)] for r,h in zip(Q,g) if np.isfinite(h)]
json.dump(Q,open('windows.json','w'));a=np.array([r[8] for r in Q]);print(len(Q),'windows; upper floor (2.6-4.4 m)',int(((a>2.6)&(a<4.4)).sum()),np.histogram(a,[-1,.2,.6,1.2,1.8,2.4,3,3.6,4.2,5,6,9,20]))
