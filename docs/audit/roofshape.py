"""where the shape of a roof disagrees with the measured surface: area of the footprint with more than 1 m difference, trees left out (green or rough surface).
roofshape.py [world.pkl] -> data/roofshape.json: name, x, z, m2, bad m2 (surface lower), bad m2 (surface higher), median of what is left"""
import sys,json,pickle,numpy as np
sys.path.insert(0,'/home/claude/v11/gen');from base import *
W=pickle.load(open(sys.argv[1] if len(sys.argv)>1 and sys.argv[1]!='-' else DATA+'world.pkl','rb'));S=np.array(np.load(RASTER+'s.npy',mmap_mode='r'),np.float32)-62;D=np.array(dop());N=S.shape[0];s=2*HW/N
v=(D[...,3].astype(np.float32)-D[...,2])/(D[...,3].astype(np.float32)+D[...,2]+1);v=cv2.GaussianBlur(v,(0,0),1.5);m1=cv2.blur(S,(5,5));lap=np.abs(cv2.Laplacian(cv2.GaussianBlur(S,(0,0),.8),cv2.CV_32F,ksize=1));rough=cv2.blur(lap,(9,9));del D,m1,lap
def raster(t,j0,i0,w,h):
    top=np.full((h,w),-99.,np.float32)
    for q in t:
        A=np.c_[(q[:,0]+HW)/s-j0,(HW-q[:,2])/s-i0];x0,y0=np.floor(A.min(0)).astype(int).clip(0,(w-1,h-1));x1,y1=np.ceil(A.max(0)).astype(int).clip(0,(w-1,h-1));M=np.c_[A,np.ones(3)].T
        if abs(np.linalg.det(M))<1e-6:continue
        X,Y_=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);L=np.linalg.solve(M,np.stack([X.ravel(),Y_.ravel(),np.ones(X.size)]));ok=(L>=-.02).all(0).reshape(X.shape);y=(q[:,1]@L).reshape(X.shape);z=top[y0:y1+1,x0:x1+1];z[ok]=np.maximum(z[ok],y[ok])
    return top
R=[]
if __name__=='__main__':
    for o in W:
        if o[1]!='building':continue
        t=o[5][0]
        if t is None or not len(t):continue
        p=t['p'].reshape(-1,3,3).astype(float);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);l=np.linalg.norm(n,axis=1)+1e-9;p=p[(n[:,1]>.25*l)&(l/2>.03)]
        if not len(p):continue
        a,b=p.min((0,1)),p.max((0,1));j0,i0=int((a[0]+HW)/s)-2,int((HW-b[2])/s)-2;w,h=int((b[0]-a[0])/s)+5,int((b[2]-a[2])/s)+5
        if min(i0,j0)<0 or i0+h>N or j0+w>N:continue
        top=raster(p,j0,i0,w,h);m=cv2.erode((top>-90).astype(np.uint8),np.ones((7,7),np.uint8))>0
        if m.sum()<60:continue
        d=S[i0:i0+h,j0:j0+w]-top;r_=rough[i0:i0+h,j0:j0+w];tree=(r_>.16)|(v[i0:i0+h,j0:j0+w]>.12)&(r_>.07);tree=cv2.dilate(tree.astype(np.uint8),np.ones((3,3),np.uint8))>0;k=m&~tree
        if k.sum()<40:continue
        R.append((o[0],round(float((a[0]+b[0])/2),1),round(float((a[2]+b[2])/2),1),round(float(m.sum()*s*s)),round(float((k&(d<-1)).sum()*s*s),1),round(float((k&(d>1)).sum()*s*s),1),round(float(np.median(d[k])),2),round(float(k.sum()/m.sum()),2)))
    json.dump(R,open(DATA+'roofshape.json','w'),ensure_ascii=False);print(len(R),'houses with a readable roof');A=[r for r in R if r[4]+r[5]>max(6,.12*r[3])];print('wrong shape',len(A),'of them in the playable area',sum(max(abs(r[1]),abs(r[2]))<505 for r in A))
    for r in sorted(A,key=lambda r:-(r[4]+r[5]))[:int(sys.argv[2]) if len(sys.argv)>2 else 70]:print(' ',*r)
