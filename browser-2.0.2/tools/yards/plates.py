# house numbers that the old map already has (digit quads, material 36)
import numpy as np,json
from game import Part,parts
from scipy.spatial import cKDTree
R=[]
for k in parts:
    p=Part(k);h=p.mesh()
    if h is None:continue
    V,N,mt,uv,col,ix=h;t=np.flatnonzero(mt[ix[:,0]]==36)
    if not len(t):continue
    c=V[ix[t]].mean(1);T=cKDTree(c);seen=np.zeros(len(t),bool)
    for i in range(len(t)):
        if seen[i]:continue
        g=[i];q=[i];seen[i]=True
        while q:
            for j in T.query_ball_point(c[q.pop()],.34):
                if not seen[j]:seen[j]=True;g.append(j);q.append(j)
        m=c[g].mean(0);R.append([round(float(m[0]),2),round(float(m[2]),2),round(float(m[1]),2),len(g)//2])
json.dump(R,open('plates.json','w'));print(len(R),np.bincount([r[3] for r in R]))
