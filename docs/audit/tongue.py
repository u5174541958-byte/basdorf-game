"""roof faces of the official model that run down to the ground"""
import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/gen')
from base import hgt
from pack import ground
from ground import lod2
from base import HW;H_N=int(HW*10)
H=np.array(hgt(),np.float32);R=[]
def hs(q):     # heights of the 2026 surface model inside a plan polygon
    a=np.asarray(q,float);x0,z1=a.min(0)[0]-.4,a.max(0)[1]+.4;j0,i0=int((x0+HW)/.2),int((HW-z1)/.2);w,h=int((np.ptp(a[:,0])+.8)/.2)+2,int((np.ptp(a[:,1])+.8)/.2)+2;m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.round(np.stack([(a[:,0]+HW)/.2-j0,(HW-a[:,1])/.2-i0],1)).astype(np.int32)],1)
    if min(i0,j0)<0 or i0+h>H_N or j0+w>H_N:return np.zeros(0)
    e=cv2.erode(m,np.ones((3,3),np.uint8));e=e if e.sum()>6 else m;return H[i0:i0+h,j0:j0+w][e>0]
def clip(P,y,above):
    o=[]
    for a,b in zip(P,np.roll(P,-1,0)):
        ia,ib=(a[1]>=y)==above,(b[1]>=y)==above
        if ia:o.append(a)
        if ia!=ib:o.append(a+(b-a)*((y-a[1])/(b[1]-a[1])))
    return np.array(o)
if __name__=='__main__':
    n=0
    for b in lod2():
        if np.abs(b['c']).max()>560:continue
        g=float(np.median([ground(*p[[0,2]]) for q in b['G'] for p in q])) if b['G'] else 0
        eaves=sorted(float(q[:,1].min()-g) for q in b['R'] if np.ptp(q[:,1])>.3);top=max(q[:,1].max() for q in b['R'])-g
        T=[q for q in b['R'] if min(p[1]-ground(p[0],p[2]) for p in q)<1.2 and np.ptp(q[:,1])>1.2]
        if not T:continue
        n+=1;hi=[e for e in eaves if e>1.9];ev=hi[0] if hi else 0
        for q in T:
            f=clip(q,g+min(max(ev,2.2),3.2),False);A=cv2.contourArea(f[:,[0,2]].astype(np.float32)) if len(f)>2 else 0;A0=cv2.contourArea(q[:,[0,2]].astype(np.float32));h=hs(f[:,[0,2]]) if A>.5 else np.zeros(0);R.append((b['id'][-9:],b['fn'],*b['c'].round(1).tolist(),round(top,1),round(ev,1),len(T),round(A0,1),round(A,1),round(float(q[:,1].min()-g),2),*(np.percentile(h,(10,50,90)).round(1).tolist() if len(h) else [])))
    print(n,'buildings',len(R),'faces')
    for r in sorted(R,key=lambda r:-r[8]):print(*r)
