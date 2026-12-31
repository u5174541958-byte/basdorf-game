# everything solid or visible near the ground, in one table
import numpy as np,json,collections,pickle
from game import *
W=[];C=[];B=[];I=[];F=[];DR=[]
for k in parts:
    p=Part(k)
    w=p.get('cs')
    if w is not None and len(w):w=w.reshape(-1,7).astype(float);w[:,[0,2]]+=p.x;w[:,[1,3]]+=p.z;w[:,4:]+=p.y;W+=[(k,i,*r) for i,r in enumerate(w)]
    c=p.get('cc')
    if c is not None and len(c):c=c.reshape(-1,5).astype(float);c[:,0]+=p.x;c[:,1]+=p.z;c[:,3:]+=p.y;C+=[(k,i,*r) for i,r in enumerate(c)]
    b=p.get('cb')
    if b is not None and len(b):b=b.reshape(-1,7).astype(float);b[:,0]+=p.x;b[:,1]+=p.y;b[:,2]+=p.z;B+=[(k,i,*r) for i,r in enumerate(b)]
    d=p.get('id')
    if d is not None and len(d):
        d=d.reshape(-1,11).astype(float)
        for m,s,n in p.J['inst']:
            q=d[s:s+n]
            for i,r in enumerate(q):I.append((k,s+i,m,r[0]+p.x,r[1]+p.y,r[2]+p.z,*r[3:]))
    m=p.mesh()
    if m:
        P,Nn,mt,uv,col,ix=m;t=mt[ix[:,0]]
        # which range (base, fine, decal, cut) every triangle belongs to
        r=np.full(len(ix),-1)
        for _,rr,_g2 in p.J['cells']:
            for q,(a,n) in enumerate(rr):r[a//3:(a+n)//3]=q
        s=np.flatnonzero(t==74)
        for i in s:F.append((k,i,r[i],P[ix[i]],uv[ix[i]],col[ix[i][0]],Nn[ix[i][0]]))
        s=np.flatnonzero(t==32)
        idd=(col[ix[s][:,0]][:,2]).astype(int)
        for i,q in zip(s,idd):
            if q>=40:DR.append((k,i,q,P[ix[i]],Nn[ix[i][0]],col[ix[i][0]][:2]/255*6))
pickle.dump(dict(W=W,C=C,B=B,I=I,F=F,DR=DR),open('extract.pkl','wb'))
print('walls',len(W),'poles',len(C),'boxes',len(B),'inst',len(I),'fence tris',len(F),'door tris',len(DR))
print(collections.Counter(i[2] for i in I).most_common(50))
print(collections.Counter(f[2] for f in F),collections.Counter(d[2] for d in DR))
