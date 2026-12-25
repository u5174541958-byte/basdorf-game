"""Contact sheet: ortho photo of 2026 with the outline of a building of the official 3D model."""
import json,sys,numpy as np,cv2,pickle
sys.path.insert(0,'/home/claude/v11/gen')
from base import dop,hgt
from base import HW;H_N=int(HW*10)
W={o[0]:o for o in pickle.load(open('/home/claude/v11/data/world.pkl','rb')) if o[1]=='building'}
D=dop();H=hgt();names=[n for n in sys.argv[2].split(',') if any(k.endswith(n) for k in W)];cols=int(sys.argv[3]);S=230;out=[]
for i,n in enumerate(names):
    o=W[[k for k in W if k.endswith(n)][0]];v=o[5][0].reshape(-1);k=len(v)//3*3;p=v['p'][:k].reshape(-1,3,3);nn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);u=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);t=p[u[:,1]>.25][:,:,[0,2]]
    a,b=t.min((0,1)),t.max((0,1));c=(a+b)/2;r=max(max(b-a)/2+5,11);x0,y0=int((c[0]-r+HW)/.2),int((HW-c[1]-r)/.2);w=int(2*r/.2);im=np.zeros((w,w,3),np.uint8);q=np.array(D[max(0,y0):y0+w,max(0,x0):x0+w,:3]);im[max(0,-y0):max(0,-y0)+q.shape[0],max(0,-x0):max(0,-x0)+q.shape[1]]=q;f=S/w;im=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC)
    m=np.zeros((S,S),np.uint8)
    for q in t:cv2.fillPoly(m,[np.round(np.stack([(q[:,0]-c[0]+r)/(2*r)*S,(c[1]+r-q[:,1])/(2*r)*S],1)).astype(np.int32)],255)
    m=cv2.dilate(m,np.ones((3,3),np.uint8));cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(im,cs,-1,(0,255,255),1);cv2.putText(im,f'{i} {n[-5:]}',(4,14),0,.42,(0,0,0),3);cv2.putText(im,f'{i} {n[-5:]}',(4,14),0,.42,(255,255,255),1);out.append(im)
while len(out)%cols:out.append(out[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(out[i:i+cols]) for i in range(0,len(out),cols)]),[1,90])
