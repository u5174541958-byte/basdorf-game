"""trunks and lamps that stand on a street, drive or path: distance to the axis smaller than half its width.   treeway.py"""
import sys,pickle,json,math,numpy as np,collections;sys.path.insert(0,'/home/claude/v11/gen')
from base import *;from classes import road_table
I=pickle.load(open(DATA+'inst.pkl','rb'));T=road_table();print({k:len(v) for k,v in list(I.items())[:40]})
A=[];B=[];H=[];K=[]
for t in T:
    g=t['g'];w=t.get('w',2.);h=w/2 if not isinstance(w,(list,tuple)) else max(w)
    for a,b in zip(g,g[1:]):A.append(a);B.append(b);H.append(h);K.append((t['k'],t.get('n',''),t['i']))
A,B,H=np.array(A),np.array(B),np.array(H);D=B-A;L=np.maximum((D**2).sum(1),1e-9);out=[]
TREES=[k for k in I if k.rstrip('0123456789') in('pine','spruce','oak','lin','linden','maple','birch','bir','hor','map','fru','fruit','horn','beech','robinia','tree','chestnut','larch','poplar','willow','ash')]
for k in TREES:
    for i in I[k]:
        x,z=i[0],i[2]
        if max(abs(x),abs(z))>505:continue
        s=np.clip(((x-A[:,0])*D[:,0]+(z-A[:,1])*D[:,1])/L,0,1);r=np.hypot(A[:,0]+D[:,0]*s-x,A[:,1]+D[:,1]*s-z)-H;j=int(r.argmin())
        if r[j]<.15:out.append((k,round(x,1),round(z,1),round(float(r[j]),2),*K[j]))
print(TREES);print(len(out),collections.Counter(o[4] for o in out))
for o in sorted(out,key=lambda o:o[3])[:40]:print(o)
json.dump(out,open(DATA+'treeway.json','w'))
