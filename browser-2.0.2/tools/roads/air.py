# aerial photo crops: air.py OUT size_m px cols  name:x,z ...
import sys,cv2,numpy as np
RGB=np.load('/home/claude/geo/rgbi.npy',mmap_mode='r')
def crop(x,z,S,N,k=1.25):
    n=int(S*5);i0=int((1520-z-S/2)*5);j0=int((x-S/2+520)*5);a=np.zeros((n,n,3),np.uint8);i1,j1=max(0,i0),max(0,j0);b=RGB[i1:min(10200,i0+n),j1:min(10200,j0+n),:3];a[i1-i0:i1-i0+b.shape[0],j1-j0:j1-j0+b.shape[1]]=b
    a=a[:,:,::-1].astype(np.float32);m=np.percentile(a,97);a=np.clip(a*min(2.,235/max(m,1)),0,255).astype(np.uint8);return cv2.resize(a,(N,N),interpolation=cv2.INTER_LANCZOS4)
if __name__=='__main__':
    S,N,c=float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);T=[]
    for q in sys.argv[5:]:
        n,p=q.split(':');x,z=map(float,p.split(','));a=crop(x,z,S,N);cv2.rectangle(a,(0,0),(N,15),(0,0,0),-1);cv2.putText(a,f'{n} {x:.0f}/{z:.0f}',(3,12),0,.42,(0,255,255),1,16);T.append(a)
    while len(T)%c:T.append(T[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]),[cv2.IMWRITE_JPEG_QUALITY,88])
