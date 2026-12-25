"""how much sky every place sees: houses and crowns take light away, 0.6 m"""
from houses import *
import trees as TR
from ground import C_
def sky(W):
    g=cv2.resize(hm(),(2048,2048),interpolation=cv2.INTER_AREA);top=cv2.resize(np.where(TOP>-90,TOP,-50).astype(np.float32),(2048,2048),interpolation=cv2.INTER_AREA)
    for x,z,r,m in [(i[0],i[2],.33*i[4]*TR.SIZEM[n][1]*3,i[1]+i[5]*TR.SIZEM[n][0]*.62) for n in TR.SIZEM for i in W.inst[n]]:   # crowns count half
        j=(int((x+E_)/.6),int((E_-z)/.6));q=np.zeros_like(top) if 0 else None;y,x_=j[1],j[0];k=max(1,int(r/.6*.55));s=top[max(0,y-k):y+k+1,max(0,x_-k):x_+k+1];np.maximum(s,g[max(0,y-k):y+k+1,max(0,x_-k):x_+k+1]+(m-ground(x,z))*.42,out=s)
    top=np.maximum(top,g);o=np.zeros_like(g);C_.sky(np.ascontiguousarray(g),np.ascontiguousarray(top.astype(np.float32)),2048,.6,o);inside=cv2.resize((TOP>-90).astype(np.uint8),(2048,2048),interpolation=0)>0;q=o.copy();w=(~inside).astype(np.float32);b=cv2.GaussianBlur(o*w,(0,0),2)/np.maximum(cv2.GaussianBlur(w,(0,0),2),1e-3);q[inside]=b[inside];np.save(DATA+'ao.npy',cv2.GaussianBlur(q,(0,0),.8))
