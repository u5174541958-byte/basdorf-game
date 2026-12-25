"""aerial photo with the roof outline of the model, measured surface minus model beside it (blue: model too high, red: too low, +-3 m).   roofpic.py out.jpg id,id,... cols"""
import sys,pickle;sys.path.insert(0,'/home/claude/v11/gen');from base import *
import numpy as np
W=pickle.load(open(DATA+'world.pkl','rb'));S=np.load(RASTER+'s.npy',mmap_mode='r');Dp=dop();N=S.shape[0];s=2*HW/N;out=[];K=230
for k in sys.argv[2].split(','):
    o=next((o for o in W if o[0].endswith(k)),None)
    if o is None:print('no',k);continue
    v=o[5][0];p=v['p'].reshape(-1,3,3).astype(float);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);l=np.linalg.norm(n,axis=1)+1e-9;t=p[(n[:,1]>.25*l)&(l/2>.05)];a,b=t.min((0,1)),t.max((0,1));c=(a+b)/2;r=max(max(b[0]-a[0],b[2]-a[2])/2+4,9);m=int(2*r/s);j0,i0=int((c[0]-r+HW)/s),int((HW-c[2]-r)/s)
    im=cv2.resize(np.array(Dp[max(0,i0):i0+m,max(0,j0):j0+m,:3]),(K,K),interpolation=1);top=np.full((m,m),-99.,np.float32)
    for q in t[np.argsort(t[...,1].mean(1))]:
        A=np.c_[(q[:,0]-c[0]+r)/s,(c[2]+r-q[:,2])/s];x0,y0=np.floor(A.min(0)).astype(int).clip(0,m-1);x1,y1=np.ceil(A.max(0)).astype(int).clip(0,m-1);X,Y_=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);M=np.linalg.det(np.c_[A,np.ones(3)])
        if abs(M)<1e-6:continue
        L=np.linalg.solve(np.c_[A,np.ones(3)].T,np.stack([X.ravel(),Y_.ravel(),np.ones(X.size)]));ok=(L>=-.02).all(0).reshape(X.shape);y=(q[:,1]@L).reshape(X.shape);z=top[y0:y1+1,x0:x1+1];z[ok]=np.maximum(z[ok],y[ok])
    d=np.where(top>-90,np.asarray(S[i0:i0+m,j0:j0+m])-62-top,0);d=np.nan_to_num(d);e=np.zeros((m,m,3),np.uint8);e[...]=np.where(top[...,None]>-90,255,150);f=np.clip(d/3,-1,1)[...,None];e=np.where(top[...,None]>-90,255-np.abs(f)*np.where(f>0,np.array((255,255,0)),np.array((0,255,255))),e).astype(np.uint8);e=cv2.resize(e,(K,K),interpolation=0)
    cs,_=cv2.findContours(cv2.resize((top>-90).astype(np.uint8),(K,K),interpolation=0),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(im,cs,-1,(0,255,255),1);cv2.putText(im,k[-5:],(4,14),0,.45,(255,255,255),2);cv2.putText(im,k[-5:],(4,14),0,.45,(0,0,0),1);out.append(np.hstack([im,e]))
cols=int(sys.argv[3])
while len(out)%cols:out.append(out[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(out[i:i+cols]) for i in range(0,len(out),cols)]),[1,88])
