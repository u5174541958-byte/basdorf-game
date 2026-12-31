# low buildings that stand in the 2026 height model but not in the game
import numpy as np,cv2,pickle,math,json,collections
from scipy import ndimage as nd
o='/home/claude/geo/'
H=np.load(o+'ndsm.npy',mmap_mode='r');V=np.load(o+'ndvi.npy',mmap_mode='r');R=np.load(o+'rgbi.npy',mmap_mode='r');T=np.load('gtop.npy',mmap_mode='r')
N=10200;S=1700;pad=60;out=[]
D=pickle.load(open('base.pkl','rb'))
from shapely.geometry import Point,Polygon,box
from shapely.strtree import STRtree
from shapely import affinity
RES={'Wohnbaufläche','Fläche gemischter Nutzung','Sport-, Freizeit- und Erholungsfläche','Industrie- und Gewerbefläche','Fläche besonderer funktionaler Prägung'}
U=[g for a,g in D['U'] if a.get('nutzart') in RES];UT=STRtree(U)
xy=lambda j,i:((j+.5)/5-520,1520-(i+.5)/5)
def rectfit(pts,w):
    "best oriented rectangle: angle by the smallest outline of the point cloud, sides at the 3 % points"
    best=None
    for a in np.arange(0,90,3):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a));u=pts[:,0]*c+pts[:,1]*s;v=-pts[:,0]*s+pts[:,1]*c
        a0,a1=np.percentile(u,[2.5,97.5]);b0,b1=np.percentile(v,[2.5,97.5]);A=(a1-a0+.2)*(b1-b0+.2)
        if best is None or A<best[0]:best=(A,a,a0,a1,b0,b1)
    A,a,a0,a1,b0,b1=best;c,s=math.cos(math.radians(a)),math.sin(math.radians(a));m=((a0+a1)/2,(b0+b1)/2)
    return (m[0]*c-m[1]*s,m[0]*s+m[1]*c,a1-a0+.2,b1-b0+.2,a,len(pts)*.04/A)
if __name__=="__main__":
  pass
for i0 in (range(0,N,S) if __name__=="__main__" else []):
    for j0 in range(0,N,S):
        a,b=max(0,i0-pad),max(0,j0-pad);i1,j1=min(N,i0+S+pad),min(N,j0+S+pad)
        h=np.array(H[a:i1,b:j1]);v=np.array(V[a:i1,b:j1]);t=np.array(T[a:i1,b:j1])
        g=cv2.dilate((t>120).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))>0
        vb=cv2.blur(v.astype(np.float32),(5,5));m=((h>165)&(h<620)&(vb<15)&~g).astype(np.uint8)
        # flat surfaces only: small local spread of the height
        hf=cv2.GaussianBlur(h.astype(np.float32),(0,0),1.2);gx=cv2.Sobel(hf,cv2.CV_32F,1,0,ksize=3)/8/20;gy=cv2.Sobel(hf,cv2.CV_32F,0,1,ksize=3)/8/20;sl=np.hypot(gx,gy)
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
        lb,n=nd.label(m)
        if not n:continue
        for k,sc in enumerate(nd.find_objects(lb),1):
            q=lb[sc]==k;ar=q.sum()*.04
            if ar<3.2 or ar>260:continue
            ii,jj=np.nonzero(q);ii=ii+sc[0].start+a;jj=jj+sc[1].start+b;ci,cj=ii.mean(),jj.mean()
            if not(i0<=ci<i0+S and j0<=cj<j0+S):continue
            x,z=xy(jj,ii);p=np.column_stack([x,z]);cx,cz=p.mean(0)
            if not any(U[u].contains(Point(cx,cz)) for u in UT.query(Point(cx,cz))):continue
            hh=h[sc][q];s=sl[sc][q];vv=v[sc][q];rgb=np.array(R[ii.min():ii.max()+1,jj.min():jj.max()+1,:3])[ii-ii.min(),jj-jj.min()]
            r=rectfit(p,1);out.append(dict(c=[float(cx),float(cz)],a=float(ar),h=[float(w) for w in np.percentile(hh,[10,50,90])],v=float(np.median(vv)),s=float(np.median(s)),rect=[float(w) for w in r],rgb=[int(w) for w in np.median(rgb,0)],sd=float(hh.std())))
if __name__=="__main__":json.dump(out,open('blobs.json','w'));print('blobs',len(out),'fill>.7',sum(b['rect'][5]>.7 for b in out),collections.Counter(int(b['h'][1]//50*50) for b in out).most_common(9))
