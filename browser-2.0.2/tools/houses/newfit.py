# outlines of the buildings that stand in the survey of 1 May 2026 and that the game did not have -> new.json
import sys,json,math,numpy as np,cv2
def rectfit(pts,w):
    "best oriented rectangle: angle by the smallest outline of the point cloud, sides at the 3 % points"
    best=None
    for a in np.arange(0,90,2):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a));u=pts[:,0]*c+pts[:,1]*s;v=-pts[:,0]*s+pts[:,1]*c
        a0,a1=np.percentile(u,[2.5,97.5]);b0,b1=np.percentile(v,[2.5,97.5]);A=(a1-a0+.2)*(b1-b0+.2)
        if best is None or A<best[0]:best=(A,a,a0,a1,b0,b1)
    A,a,a0,a1,b0,b1=best;c,s=math.cos(math.radians(a)),math.sin(math.radians(a));m=((a0+a1)/2,(b0+b1)/2)
    return (m[0]*c-m[1]*s,m[0]*s+m[1]*c,a1-a0+.2,b1-b0+.2,a,len(pts)*.04/A)
from scipy import ndimage as ni
H=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');V=np.load('/home/claude/geo/ndvi.npy',mmap_mode='r');R=np.load('/home/claude/geo/rgbi.npy',mmap_mode='r');T=np.load('/home/claude/yd/gtop.npy',mmap_mode='r')
L=json.load(open('/home/claude/ad/miss46.json'));SKIP={0,1,16,28,30,32,2,3,4,6,20,35,40}      # dirt heaps, the circus of that week, and the ones that are modelled by hand
out=[]
def fit(x,z,lo=170,hi=1300,vx=6,m=26,own=True):
    i,j=int((1520-z)*5),int((x+520)*5);w=m*5;h=np.array(H[i-w:i+w,j-w:j+w]).astype(float);v=cv2.blur(np.array(V[i-w:i+w,j-w:j+w]).astype(np.float32),(5,5));t=np.array(T[i-w:i+w,j-w:j+w])
    M=((h>lo)&(h<hi)&(v<vx)).astype(np.uint8)
    if own:M[cv2.dilate((t>120).astype(np.uint8),np.ones((3,3),np.uint8))>0]=0
    M=cv2.morphologyEx(M,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));l,n=ni.label(M);c=l[w-4:w+5,w-4:w+5];c=c[c>0]
    if not len(c):
        d=ni.distance_transform_edt(l==0,return_indices=True);k=l[d[1][0][w,w],d[1][1][w,w]]
    else:k=np.bincount(c).argmax()
    ii,jj=np.nonzero(l==k);p=np.column_stack([(jj+j-w+.5)/5-520,1520-(ii+i-w+.5)/5]);r=rectfit(p,1);hh=h[ii,jj]/100;rg=np.array(R[i-w:i+w,j-w:j+w,:3])[ii,jj]
    return dict(rect=[round(float(q),2) for q in r],h=[round(float(q),2) for q in np.percentile(hh,[8,50,92])],rgb=[int(q) for q in np.median(rg,0)],n=len(ii)*.04)
if __name__=='__main__':
    for k,(A,x,z,h,f) in enumerate(L):
        if k in SKIP:continue
        q=fit(x,z,lo=max(150,h*100-120));q['k']=k;out.append(q);print(k,(x,z),q['rect'],q['h'],q['rgb'],round(q['n']))
    json.dump(out,open('/home/claude/rl/new.json','w'))
