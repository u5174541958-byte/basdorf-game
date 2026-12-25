"""modules of 0.9 that are still used (measured hedge rows, stalls, REWE and Fontanestrasse models)"""
import os,sys
import numpy as np
_c=os.getcwd();os.chdir('/home/claude/v08/gen');sys.path.insert(1,'/home/claude/v08/gen')
import site_rewe as SR,real09 as RW,site_town as ST
os.chdir(_c)
# ---- gable walls: the earlier tiler left spikes where the slope crossed a tile; cut every tile exactly along the roof line
_wallp=ST.wallp
def wallp(a,b,y0,y1,mat,col,hy=None):
    if hy is None or abs(hy[0]-hy[1])<.05 or mat not in('plaster','paint'):return _wallp(a,b,y0,y1,mat,col,hy)
    a,b=np.array((a[0],0,a[2])),np.array((b[0],0,b[2]));L=np.linalg.norm(b-a);r=(b-a)/L;Y=np.array((0,1.,0));n=np.cross(r,Y);tw=th=4.2;x,yy=RW.PH[mat];g=lambda u,v:((x*512+8+496*u/tw+.5)/2048,1-(yy*512+8+496*(1-v/th))/1024);top=lambda s:hy[0]+(hy[1]-hy[0])*s/L;s=0.
    while s<L-1e-3:
        w=min(tw,L-s);y=y0
        while y<max(top(s),top(s+w))-1e-3:
            P=[(0.,0.),(w,0.),(w,th),(0.,th)];o=[]
            for p,q in zip(P,P[1:]+P[:1]):        # keep what lies below the roof line
                d0,d1=top(s+p[0])-y-p[1],top(s+q[0])-y-q[1]
                if d0>=0:o.append(p)
                if (d0>=0)!=(d1>=0):t=d0/(d0-d1);o.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
            for i in range(1,len(o)-1,2):
                t=[o[0],o[i],o[i+1],o[i+2] if i+2<len(o) else o[i+1]];ST.add('Surface36',[a+r*(s+u)+Y*(y+v) for u,v in t],n,[g(u,v) for u,v in t],col)
            y+=th
        s+=w
    return r,n,L
ST.wallp=wallp
