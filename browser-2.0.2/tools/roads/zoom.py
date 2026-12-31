# enlarged straightened piece: zoom.py OUT t0 t1 omax scale(px per m)
import sys,numpy as np,cv2;sys.path.insert(0,'/home/claude/rd');from net import *
A=np.load('l100in.npy');RGB=np.load('/home/claude/geo/rgbi.npy',mmap_mode='r')
def strip(t0,t1,om,k,A=A,om0=None):
    P,s=resample(A,1.);t=np.arange(t0,t1,1/k);X0=np.interp(t,np.arange(len(P)),P[:,0]);Z0=np.interp(t,np.arange(len(P)),P[:,1]);T=tangents(P);tx=np.interp(t,np.arange(len(P)),T[:,0]);tz=np.interp(t,np.arange(len(P)),T[:,1]);o=np.arange(-(om0 or om),om,1/k);X=X0[None]+tz[None]*o[:,None];Z=Z0[None]-tx[None]*o[:,None];j=((X+520)*5-.5).astype(np.float32);i=((1520-Z)*5-.5).astype(np.float32);i0,i1,j0,j1=max(0,int(i.min())-3),int(i.max())+4,max(0,int(j.min())-3),int(j.max())+4;q=np.array(RGB[i0:i1,j0:j1,:3])[:,:,::-1];r=cv2.remap(q,j-j0,i-i0,cv2.INTER_CUBIC);r=np.clip(r.astype(np.float32)*1.3,0,255).astype(np.uint8)
    for v in range(int(np.ceil(t0)),int(t1)+1):
        x=int((v-t0)*k);cv2.line(r,(x,0),(x,14 if v%5==0 else 5),(0,255,255),1)
        if v%5==0:cv2.putText(r,str(v),(x+2,24),0,.42,(0,255,255),1,16)
    for v in range(-int(om0 or om),int(om)+1):
        y=int((v+(om0 or om))*k);cv2.line(r,(0,y),(12 if v%5==0 else 5,y),(0,200,255),1)
        if v%2==0:cv2.putText(r,str(v),(14,y+4),0,.4,(0,200,255),1,16)
    return r
if __name__=='__main__':cv2.imwrite(sys.argv[1],strip(float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),om0=float(sys.argv[6]) if len(sys.argv)>6 else None))
