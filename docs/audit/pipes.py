"""downpipes: elbows without a pipe below them, pipes that end in the air.   pipes.py [world.pkl]"""
import sys,pickle,json,numpy as np
sys.path.insert(0,'/home/claude/v11/gen');from base import *;from houses import GALV;from pack import ground
from scipy.spatial import cKDTree
W=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else DATA+'world.pkl','rb'));out=[];n=0
for o in W:
    if o[1] not in('building','structure'):continue
    P=[]
    for t in o[5][:2]:
        if t is None or not len(t):continue
        m=t['m'].reshape(-1,3)[:,0]==GALV;P.append(t['p'].reshape(-1,3,3)[m])
    if not P:continue
    P=np.concatenate(P)
    if not len(P):continue
    e=np.ptp(P,axis=1);h=np.hypot(e[:,0],e[:,2]);el=(e[:,1]>.12)&(e[:,1]<1.2)&(h>.1)&(h<1.3);ve=(h<.09)&(e[:,1]>.1)
    if not el.any():continue
    Q=P[el].reshape(-1,3);low=[]
    # lower ends of the elbows: points that have elbow points above and beside them, none below
    T=cKDTree(Q[:,[0,2]]);seen=np.zeros(len(Q),bool)
    lo=P[el];k=lo[...,1].argmin(1);L=lo[np.arange(len(lo)),k]
    G=cKDTree(L);use=np.zeros(len(L),bool)
    for i in range(len(L)):
        if use[i]:continue
        j=G.query_ball_point(L[i],.14);use[j]=True;low.append(L[j].mean(0))
    V=P[ve]
    for c in low:
        n+=1;ok=False
        if len(V):
            q=V.reshape(-1,3);d=np.hypot(q[:,0]-c[0],q[:,2]-c[2])<.16;ok=bool((q[d,1]<c[1]-.12).any())
        if not ok:out.append((o[0],*c.round(2).tolist(),round(float(c[1]-ground(c[0],c[2])),1)))
print('elbows',n,'without pipe',len(out));
for r in out[:12]:print(r)
json.dump(out,open(DATA+'pipes.json','w'))
