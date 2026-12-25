"""small structures found in the surface model: is it a roof (smooth, straight edges, not green, not sand) in the aerial photo of 2026?"""
import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/gen')
from base import hgt,dop
import ground as GR
from base import HW;H_N=int(HW*10)
H=np.array(hgt(),np.float32);D=dop();L=GR.poi['extra'];R=[]
for i,b in enumerate(L):
    if b.get('bad') or b.get('train'):continue
    p=np.array(b['p'],float)*[1,-1];a,c=p.min(0),p.max(0)
    if np.abs(p).max()>598:continue
    j0,i0,j1,i1=int((a[0]+HW)/.2)-3,int((HW-c[1])/.2)-3,int((c[0]+HW)/.2)+4,int((HW-a[1])/.2)+4;i0,j0=max(i0,0),max(j0,0)
    m=np.zeros((i1-i0,j1-j0),np.uint8);cv2.fillPoly(m,[np.round(np.stack([(p[:,0]+HW)/.2-j0,(HW-p[:,1])/.2-i0],1)).astype(np.int32)],1)
    h=H[i0:i1,j0:j1];m=m[:h.shape[0],:h.shape[1]];e=cv2.erode(m,np.ones((3,3),np.uint8));e=e if e.sum()>20 else m
    y,x=np.nonzero(e);v=h[y,x];gx=cv2.Laplacian(cv2.GaussianBlur(h,(3,3),0),cv2.CV_32F);rough=float(np.percentile(np.abs(gx[e>0]),60))
    d=cv2.dilate(m,np.ones((5,5),np.uint8))-cv2.dilate(m,np.ones((3,3),np.uint8));o=cv2.erode(m,np.ones((3,3),np.uint8));drop=float(np.median(h[m>0])-np.percentile(h[d>0],35)) if d.any() else 0
    im=np.array(D[i0:i1,j0:j1,:3],np.float32);c3=im[e>0];mean=c3.mean(0);green=float((c3[:,1]-(c3[:,0]+c3[:,2])/2).mean());g=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32);tex=float(np.abs(cv2.Laplacian(g,cv2.CV_32F)[e>0]).mean())
    R.append((i,[float(p[:,0].mean()),float(p[:,1].mean())],round(b['area']),b['h'],round(rough,2),round(drop,2),round(green,1),round(tex,1)))
if __name__=='__main__':
    q=np.array([r[4:] for r in R]);print(len(R),np.percentile(q,(10,50,75,90),0).round(2).tolist())
    s=q[:,0]/.35+np.maximum(0,1.6-q[:,1])/.8+np.maximum(0,q[:,2]-4)/6+q[:,3]/40
    o=np.argsort(-s);n0,n1=int(sys.argv[1]),int(sys.argv[2]);S=int(sys.argv[3]) if len(sys.argv)>3 else 150;C=1500//S;out=[]
    for k in o[n0:n1]:
        r=R[k];b=L[r[0]];p=np.array(b['p'],float)*[1,-1];x,z=r[1];w2=max(np.ptp(p,0).max()/2+3.5,7);x0,y0=int((x-w2+HW)/.2),int((HW-z-w2)/.2);w=int(2*w2/.2);im=np.zeros((w,w,3),np.uint8);kk=np.array(D[max(0,y0):y0+w,max(0,x0):x0+w,:3])[...,::-1];im[:kk.shape[0],:kk.shape[1]]=kk;im=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA);t=np.round(np.stack([(p[:,0]-x+w2)/(2*w2)*S,(z+w2-p[:,1])/(2*w2)*S],1)*8).astype(np.int32);cv2.polylines(im,[t],1,(0,255,255),1,8,3);cv2.putText(im,f'{r[0]} h{r[3]:.1f} r{r[4]} d{r[5]}',(3,12),0,.36,(255,255,255),1);out.append(im)
    while len(out)%C:out.append(out[0]*0)
    cv2.imwrite('/tmp/o.jpg',np.vstack([np.hstack(out[i:i+C]) for i in range(0,len(out),C)]),[1,88])
def sheet(ids,out='/tmp/o.jpg',S=250,C=6,ext=6.5):
    T=[]
    for j in ids:
        b=L[j];p=np.array(b['p'],float)*[1,-1];x,z=(p.min(0)+p.max(0))/2;w2=max(np.ptp(p,0).max()/2+ext,11);x0,y0=int((x-w2+HW)/.2),int((HW-z-w2)/.2);w=int(2*w2/.2);im=np.zeros((w,w,3),np.uint8);kk=np.array(D[max(0,y0):y0+w,max(0,x0):x0+w,:3])[...,::-1];im[:kk.shape[0],:kk.shape[1]]=kk;im=cv2.resize(im,(S,S),interpolation=cv2.INTER_CUBIC);im=cv2.convertScaleAbs(im,alpha=1.15,beta=12)
        t=np.round(np.stack([(p[:,0]-x+w2)/(2*w2)*S,(z+w2-p[:,1])/(2*w2)*S],1)*8).astype(np.int32);cv2.polylines(im,[t],1,(0,255,255),1,8,3);cv2.putText(im,f"{j} h{b['h']:.1f} {x:.0f}/{z:.0f} {b['L']:.0f}x{b['W']:.0f}",(3,13),0,.42,(255,255,255),1);T.append(im)
    while len(T)%C:T.append(T[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(T[i:i+C]) for i in range(0,len(T),C)]),[1,88])
