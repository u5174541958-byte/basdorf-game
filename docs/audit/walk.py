"""contact sheets of the whole map for the eye: along every street (ground) or square by square from above.
walk.py street|top out_prefix [quality] [sheet numbers]      WEB as in shoot.py"""
import sys,os,math,json,subprocess;sys.path[:0]=['/home/claude/v11/gen','/home/claude/v11/audit']
import numpy as np
from look_ import gy
mode,out,q=sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else '1';only=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else None;V=[]
if mode=='street':
    from base import roads
    seen=[];W=sorted((r[0] for r in roads()),key=lambda p:-np.hypot(*np.diff(p,axis=0).T).sum());STEP=48.
    for p in W:
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
        for s in np.arange(min(12.,d[-1]/2),d[-1],STEP):
            k=min(np.searchsorted(d,s,side='right')-1,len(p)-2);t=(p[k+1]-p[k])/max(1e-6,d[k+1]-d[k]);c=p[k]+t*(s-d[k])
            if np.abs(c).max()>500 or any(math.dist(c,o)<26 for o in seen):continue
            seen.append(c);a=math.degrees(math.atan2(*t))
            for g in(24,204):V.append((c[0],c[1],a+g,3.,1.7,74))
else:
    for j in range(10):
        for i in range(10):
            x,z=-450+100*i,450-100*j;a=math.radians(200 if (i+j)%2 else 20);h=78.;d=66.
            V.append((x-math.sin(a)*d,z-math.cos(a)*d,math.degrees(a),50.,h,64))
cols,rows,w,h=(5,6,312,200) if mode=='street' else (3,3,520,390);n=cols*rows;N=(len(V)+n-1)//n;print(len(V),'views',N,'sheets')
if q=='n':sys.exit()
for s in range(N):
    if only and s not in only:continue
    v=V[s*n:(s+1)*n];r=subprocess.run(['python3','/home/claude/v11/shoot.py',f'{out}{s:02d}.jpg',str(w),str(h),q,';'.join(','.join(f'{k:.2f}' for k in u) for u in v),str(cols)],capture_output=True,text=True)
    if r.returncode or 'ERR' in r.stdout:print(s,r.stdout[-300:],r.stderr[-300:])
    json.dump(v,open(f'{out}{s:02d}.json','w'))
