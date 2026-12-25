"""outlines only OpenStreetMap knows, against surface model and aerial photo of 2026"""
import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/gen')
from base import hgt,dop
import ground as GR
from base import HW;H_N=int(HW*10)
H=np.array(hgt(),np.float32);D=dop();L=GR.osm_only();R=[]
for b in L:b['p']=[[a,-c] for a,c in b['p']];b['c']=[b['c'][0],-b['c'][1]]      # that list counts z to the south
for i,b in enumerate(L):
    p=np.array(b['p'],float);a,c=p.min(0),p.max(0);j0,i0,j1,i1=int((a[0]+HW)/.2)-1,int((HW-c[1])/.2)-1,int((c[0]+HW)/.2)+2,int((HW-a[1])/.2)+2
    m=np.zeros((i1-i0,j1-j0),np.uint8);cv2.fillPoly(m,[np.round(np.stack([(p[:,0]+HW)/.2-j0,(HW-p[:,1])/.2-i0],1)).astype(np.int32)],1);e=cv2.erode(m,np.ones((3,3),np.uint8))
    if e.sum()<20:e=m
    h=H[i0:i1,j0:j1];y,x=np.nonzero(e);v=h[y,x];best=9
    for ang in(0,):
        A=np.c_[x,y,np.ones(len(x))];w=np.ones(len(x),bool)
        for _ in range(6):
            s=np.linalg.lstsq(A[w],v[w],rcond=None)[0];r=np.abs(A@s-v);w=r<=np.percentile(r,70)
        best=float(np.percentile(r,60))
    im=np.array(D[i0:i1,j0:j1,:3],np.float32)[e>0].mean(0);R.append((i,b['c'],b['area'],b['h'],*np.percentile(v,(10,25,50,75,90)).round(2),round(best,2),im.astype(int).tolist()))
if __name__=='__main__':
    print(len(R));g=[r for r in R if r[9]>.3 or r[5]<1.2]
    print('suspicious',len(g))
    S=170;out=[]
    for r in g:
        b=L[r[0]];p=np.array(b['p'],float);x,z=b['c'];q=max(np.ptp(p,0).max()/2+4,9);x0,y0=int((x-q+HW)/.2),int((HW-z-q)/.2);w=int(2*q/.2);im=np.zeros((w,w,3),np.uint8);k=np.array(D[max(0,y0):y0+w,max(0,x0):x0+w,:3])[...,::-1];im[:k.shape[0],:k.shape[1]]=k;im=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA);t=np.round(np.stack([(p[:,0]-x+q)/(2*q)*S,(z+q-p[:,1])/(2*q)*S],1)).astype(np.int32);cv2.polylines(im,[t],1,(0,255,255),1);cv2.putText(im,f'{r[0]} h{r[3]:.1f} r{r[9]}',(3,12),0,.38,(255,255,255),1);out.append(im)
    n=int(sys.argv[1]) if len(sys.argv)>1 else 0;out=out[n:n+60]
    while len(out)%10:out.append(out[0]*0)
    cv2.imwrite('/tmp/o.jpg',np.vstack([np.hstack(out[i:i+10]) for i in range(0,len(out),10)]),[1,88])
    json.dump([r[:3] for r in g],open('/tmp/sus.json','w'))
