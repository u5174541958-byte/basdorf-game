"""modules of 0.9 that are still used (measured hedge rows, stalls, REWE and Fontanestrasse models)"""
import os,sys
import numpy as np
_c=os.getcwd();os.chdir('/home/claude/v08/gen');sys.path.insert(1,'/home/claude/v08/gen')
import site_rewe as SR,real09 as RW,site_town as ST
os.chdir(_c)
# ---- gable walls: the earlier tiler left spikes where the slope crossed a tile; cut every tile exactly along the roof line
_wallp=ST.wallp
def wallp(a,b,y0,y1,mat,col,hy=None):
    if mat=='plaster' and col in(0xf2e6c4,0xb4523e):                          # Fontanestrasse rows on the walk video 12.2026: white, the cafe corner and the links salmon red
        x_,z_=(a[0]+b[0])/2,(a[2]+b[2])/2;col=0xc46a58 if col==0xb4523e or 30<x_<48.4 and 447<z_<463.5 and not(x_>46.2 and z_>461.4) else 0xf6f4ee
    if mat=='plaster' and col==0xf2dcae:col=0xfff4dc                          # station annex: cream, walk video 12.2026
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
# ---- roof pieces with four corners that do not lie in one plane (hips and valleys): split along the line through the corner that is out of plane, otherwise a hole stays open
_roof=ST.roof
def roof(poly,*a,**k):
    if a and a[0]==0xe2cec6:a=(0xb08e84,*a[1:])                              # Fontanestrasse rows: dark red-brown tiles, walk video 12.2026
    P=np.asarray(poly,float)
    if len(P)==4:
        dv=[]
        for i in range(4):
            q=[P[j] for j in range(4) if j!=i];n=np.cross(q[1]-q[0],q[2]-q[0]);n/=np.linalg.norm(n)+1e-9;dv.append(abs((P[i]-q[0])@n))
        i=int(np.argmax(dv))
        if dv[i]>.05:_roof([P[i],P[(i+1)%4],P[(i+2)%4]],*a,**k);_roof([P[i],P[(i+2)%4],P[(i+3)%4]],*a,**k);return
    _roof(poly,*a,**k)
ST.roof=roof
# ---- Fontanestrasse after the walk video 12.2026
import rows11;rows11.install()
# ---- REWE: the metal roof edge went round the front only; behind, the roof sheet hung in the air 0.3 m above the walls
_front=SR.shop_front
def shop_front(*a,**k):
    r=_front(*a,**k);X0,X1,N0=-38.85,33.25,-28.4;f,g=(lambda d:SR.TOP(d)-.34),(lambda d:SR.TOP(d)+.06);XL,XR,D=X0-.45,X1+.35,-34.8
    for s,d0,d1,sg in((-23.9,D,N0-.3,-1),(39.3,D,-11.4,1)):SR.wedge(s,d0,d1,f,g,'pan',9,sg,.95);SR.wedge(s-.02*sg,d0,d1,f,g,'pan',9,-sg,.7)
    for s0,s1,d,sg in((XL,-23.9,N0-.3,-1),(-23.9,39.3,D,-1),(XR,39.3,-11.4,1)):                        # sg: edge looks north (-1) or south (1)
        for q,dd,kk in((sg,0,.95),(-sg,-.02*sg,.7)):SR.face(SR.W(s1 if q<0 else s0,d+dd,f(d)),-SR.U3 if q<0 else SR.U3,SR.Y,s1-s0,.40,'pan',9.,.4,kk)
    for q in((XL,-23.5,N0-.3,N0+.02),(-23.9,39.3,D,-34.38),(-23.9,-23.5,D,N0),(38.88,39.3,D,-11.4),(XR,39.3,-11.82,-11.4)):SR.slab(*q,f,0,'pan',9.,.8,down=True)
    return r
SR.shop_front=shop_front
