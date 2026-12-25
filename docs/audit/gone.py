"""Buildings of the official LoD2 model that the 2026 surface model does not show: at least a fifth of the footprint (0.6 m inside the walls) lies at ground level."""
import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/gen')
from base import hgt
from ground import lod2_raw as lod2
from base import HW;H_N=int(HW*10)
H=np.array(hgt(),np.float32);R=[]
for b in lod2():
    c=b['c']
    if np.abs(c).max()>560:continue
    fs=[q[:,[0,2]] for q in b['G']];a=np.concatenate(fs);x0,x1,z0,z1=a[:,0].min()-1,a[:,0].max()+1,a[:,1].min()-1,a[:,1].max()+1;i0,i1,j0,j1=int((HW-z1)/.2),int((HW-z0)/.2)+1,int((x0+HW)/.2),int((x1+HW)/.2)+1
    if min(i0,j0)<0 or max(i1,j1)>H_N:continue
    m=np.zeros((i1-i0,j1-j0),np.uint8)
    for f in fs:cv2.fillPoly(m,[np.round(np.stack([(f[:,0]+HW)/.2-j0,(HW-f[:,1])/.2-i0],1)).astype(np.int32)],1)
    ar=float(m.sum())*.04;e=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    if e.sum()<20:e=cv2.erode(m,np.ones((3,3),np.uint8))
    if e.sum()<8:continue
    h=H[i0:i1,j0:j1][e>0];top=max(p[:,1].max() for p in b['R']);lo=min(p[:,1].min() for p in b['G']);R.append((b['id'][-9:],b['fn'],round(float(c[0]),1),round(float(c[1]),1),round(ar),round(float(top-lo),1),*[round(float(v),2) for v in np.percentile(h,(10,25,50,75,90))]))
json.dump(R,open('/home/claude/v11/data/heights.json','w'))
if __name__=='__main__':
    print(len(R));g=[r for r in R if r[7]<.8];print('at ground level:',len(g))
    for r in sorted(g,key=lambda r:-r[4]):print(*r)
