# triangles of the old map near a place: near.py x z r [matfilter]
import sys,os;sys.path.insert(0,'/home/claude/yd');os.chdir('/home/claude/yd')
import numpy as np,collections
from game import Part,parts,ground,M
os.chdir('/home/claude/rd')
x,z,r=map(float,sys.argv[1:4])
for i in range(int(np.floor((x-r)/153.6)),int(np.floor((x+r)/153.6))+1):
    for j in range(int(np.floor((z-r)/153.6)),int(np.floor((z+r)/153.6))+1):
        k=f'{i},{j}'
        if k not in M['chunks']:continue
        p=Part(k);h=p.mesh()
        if h is None:continue
        V,N,mt,uv,col,ix=h;c=V[ix].mean(1);s=np.hypot(c[:,0]-x,c[:,2]-z)<r;t=np.flatnonzero(s)
        if not len(t):continue
        g=ground(c[t,0],c[t,2]);hh=c[t,1]-g;m=mt[ix[t,0]];cc=col[ix[t,0]]
        print(k,'cells',len(p.J['cells']),'tris',len(t));K=collections.defaultdict(list)
        for a,b,d,e in zip(m,map(tuple,cc[:,:3].tolist()),hh,t):K[(int(a),b)].append((d,e))
        for q,l in sorted(K.items(),key=lambda a:-len(a[1]))[:int(sys.argv[4]) if len(sys.argv)>4 else 24]:d=[v[0] for v in l];print('  mat',q[0],'col',q[1],'n',len(l),'height %.2f..%.2f'%(min(d),max(d)),'tri',min(v[1] for v in l),max(v[1] for v in l))
