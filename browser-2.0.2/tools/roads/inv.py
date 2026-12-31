# where the old map has signs, covers, drains: quads of the atlas layers 33, 36, 37
import sys;sys.path.insert(0,'/home/claude/yd')
import os;os.chdir('/home/claude/yd')
import numpy as np,collections,json,math
from game import Part,parts
os.chdir('/home/claude/rd')
# regions in the 2048 atlas (x,y,w,h) as seen in the picture
R33=dict(yield_=(8,966,244,244),prio=(262,966,244,244),zone30=(520,966,240,244),nostop=(774,966,244,244),pedx=(1028,966,244,244),park=(1284,966,244,244),bus=(1540,966,244,244),cross=(1796,966,244,244),cover=(4,1222,246,246),drain=(260,1222,240,246),town=(512,1218,516,252),leaves=(1030,1222,240,240))
out=[]
for k in parts:
    p=Part(k);h=p.mesh()
    if h is None:continue
    V,N,mt,uv,col,ix=h;m=mt[ix[:,0]]
    for M in(33,36,37):
        t=np.flatnonzero(m==M)
        if not len(t):continue
        c=V[ix[t]].mean(1);u=uv[ix[t]].mean(1)*2048;n=N[ix[t[:]][:,0]];ar=np.linalg.norm(np.cross(V[ix[t,1]]-V[ix[t,0]],V[ix[t,2]]-V[ix[t,0]]),axis=1)/2
        for i in range(len(t)):out.append((k,int(t[i]),M,*[round(float(v),2) for v in c[i]],round(float(u[i,0])),round(float(u[i,1])),*[round(float(v),2) for v in n[i]],round(float(ar[i]),3)))
json.dump(out,open('inv_raw.json','w'));print(len(out))
def name(u,v):
    for n,(x,y,w,h) in R33.items():
        if x-6<=u<=x+w+6 and y-6<=v<=y+h+6:return n
    if v<900:return 'street%d_%d'%(v//64,u//512)
    return '?%d,%d'%(u//64*64,v//64*64)
c=collections.Counter()
for q in out:
    if q[2]==33:c[name(q[6],q[7]).split('_')[0][:6] if name(q[6],q[7]).startswith('street') else name(q[6],q[7])]+=1
print(c)
