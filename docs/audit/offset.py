"""Roofs of the official LoD2 model that are displaced as a whole against the surface model of 2026."""
import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/gen')
from base import hgt,samp
from ground import lod2_raw as lod2
from pack import ground
H=np.array(hgt(),np.float32);out=[]
def tri_pts(P):
    P=np.asarray(P);n=np.zeros(3)
    for i in range(len(P)):n+=np.cross(P[i],P[(i+1)%len(P)])
    n/=np.linalg.norm(n)+1e-9;f=P[:,[0,2]].astype(np.float32)
    return n if n[1]>0 else -n,f
for b in lod2():
    if np.abs(b['c']).max()>560:continue
    D=[]
    for P in b['R']:
        n,f=tri_pts(P)
        if n[1]<.15:continue
        a,c=f.min(0),f.max(0);xs=np.arange(a[0]+.15,c[0],.3);zs=np.arange(a[1]+.15,c[1],.3)
        for x in xs:
            for z in zs:
                if cv2.pointPolygonTest(f,(float(x),float(z)),True)>.35:
                    y=P[0,1]-((x-P[0,0])*n[0]+(z-P[0,2])*n[2])/n[1];D.append((x,z,y))
    if len(D)<8:continue
    D=np.array(D);g=np.array([ground(x,z) for x,z in D[::max(1,len(D)//400),:2]]);D=D[::max(1,len(D)//400)];hs=samp(H,D[:,0],D[:,1],.2)+g;d=hs-D[:,2];m=float(np.median(d));mad=float(np.median(np.abs(d-m)))
    if abs(m)>.7:out.append((b['id'][-9:],round(float(b['c'][0])),round(float(b['c'][1])),len(b['R']),round(m,2),round(mad,2),round(float(np.median(D[:,2]-g)),2)))
json.dump(out,open('/home/claude/v11/data/offsets.json','w'))
o=[r for r in out if r[5]<.55]
print(len(out),len(o))
for r in sorted(o,key=lambda r:r[4]):print(*r)
