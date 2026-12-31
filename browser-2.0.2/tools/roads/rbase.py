# distance fields of carriageway and paving (0.6 m grid, metres, positive inside) from the map parts
import sys,os,json;sys.path.insert(0,'/home/claude/yd');os.chdir('/home/claude/yd')
import numpy as np
from game import *
os.chdir('/home/claude/rd');n=256
S=[np.full((3412,3412),-2.5,np.float32) for _ in range(3)]
for k in parts:
    p=Part(k);q=p.get('mk')
    if q.size!=262144:continue
    f=q.astype(np.uint8).copy().reshape(-1)
    for d in(M['eastFixes'],M['detailFixes']):
        for ch,at,v in d.get(k,[]):o=ch*n*n+at;f[o:o+len(v)]=np.maximum(f[o:o+len(v)],v)
    for at,v in M['surfaceFixes'].get(k,[]):o=2*n*n+at;f[o:o+len(v)]=np.maximum(f[o:o+len(v)],v)
    for ch,at,v in M['roadPass'].get(k,[]):o=ch*n*n+at;f[o:o+len(v)]=v
    a=f.reshape(4,n,n).astype(np.float32);i,j=map(int,k.split(','));X=i*PS;Zt=(j+1)*PS;c0=round((X+523.2)/.6);r0=round((1523.4-Zt)/.6);r1,c1=max(0,r0),max(0,c0)
    for t,ch in enumerate((0,1,2)):
        q=((a[ch]/255-.5)*5)[r1-r0:,c1-c0:];h=min(q.shape[0],3412-r1);w=min(q.shape[1],3412-c1)
        if h>0 and w>0:S[t][r1:r1+h,c1:c1+w]=q[:h,:w]
np.save('sd.npy',S[0]);np.save('sv.npy',S[1]);np.save('sl.npy',S[2]);print([float((s>0).mean()) for s in S],M.keys() if len(M)<60 else len(M))
