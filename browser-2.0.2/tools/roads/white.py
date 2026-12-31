# road paint on the aerial photo of May 2026: local brightness against the surroundings
import numpy as np,cv2
RGB=np.load('/home/claude/geo/rgbi.npy',mmap_mode='r')
def wmap(x0,z0,x1,z1):
    i0,i1=int((1520-z1)*5),int((1520-z0)*5);j0,j1=int((x0+520)*5),int((x1+520)*5);i0,j0=max(0,i0),max(0,j0);a=np.array(RGB[i0:i1,j0:j1,:3]).astype(np.float32);v=a.min(2);bg=cv2.medianBlur(v.astype(np.uint8),13).astype(np.float32);w=np.clip(v-bg,-10,80);sat=a.max(2)-a.min(2);w[sat>46]=0;return w,(i0,j0)
def at(w,o,x,z):
    i=((1520-np.asarray(z,float))*5-.5-o[0]).astype(np.float32);j=((np.asarray(x,float)+520)*5-.5-o[1]).astype(np.float32);sh=j.shape;q=lambda a:a.reshape(-1,1) if a.ndim<2 else a;return cv2.remap(w,q(j),q(i),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).reshape(sh)
