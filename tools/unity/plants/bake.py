"""Bakes twigs with many leaves into square pictures: colour+openness, normal+light that shines through+shade. Leaves come from scans (leaves.py), needles and twigs are made here."""
import numpy as np,numba as nb,sys,os,pickle
from leaves import crops,lin,enc
@nb.njit(cache=True,fastmath=True)
def draw(P,off,dim,tex,rgb,nor,zb,cnt,res,S):
    # P rows: picture, x,y,z (foot), T(3), B(3), N(3), width, length, tint(3), fold, bend
    for k in range(P.shape[0]):
        r=P[k];i=int(r[0]);h,w=dim[i,0],dim[i,1];o=off[i];bx,by,bz=r[1],r[2],r[3];Tx,Ty,Tz,Bx,By,Bz,Nx,Ny,Nz=r[4],r[5],r[6],r[7],r[8],r[9],r[10],r[11],r[12];W,L=r[13],r[14]
        det=Tx*By-Ty*Bx
        if abs(det)<.06:continue
        x0=1e9;x1=-1e9;y0=1e9;y1=-1e9
        for a in(-.5,.5):
            for b in(0.,1.):
                x=bx+a*W*Tx+b*L*Bx;y=by+a*W*Ty+b*L*By;x0=min(x0,x);x1=max(x1,x);y0=min(y0,y);y1=max(y1,y)
        px=res/S;X0=max(0,int((x0+S*.5)*px));X1=min(res-1,int((x1+S*.5)*px)+1);Y0=max(0,int(y0*px));Y1=min(res-1,int(y1*px)+1);back=Nz<0
        for yy in range(Y0,Y1+1):
            for xx in range(X0,X1+1):
                dx=(xx+.5)/px-S*.5-bx;dy=(yy+.5)/px-by;u=(dx*By-dy*Bx)/det;v=(Tx*dy-Ty*dx)/det;s=u/W+.5;t=v/L
                if s<=0 or s>=1 or t<=0 or t>=1:continue
                fx=s*w-.5;fy=(1-t)*h-.5;ix=int(max(0,min(w-1,round(fx))));iy=int(max(0,min(h-1,round(fy))));q=o+iy*w+ix
                if tex[q,3]<.5:continue
                cnt[yy,xx]+=1;z=bz+u*Tz+v*Bz+r[19]*L*t*t*Nz*.0
                if z<=zb[yy,xx]:continue
                zb[yy,xx]=z;nx=tex[q,4]+(r[18] if s>.5 else -r[18]);ny=tex[q,5]+r[19]*(t-.3);nz=max(tex[q,6],.2)
                gx=nx*Tx+ny*Bx+nz*Nx;gy=nx*Ty+ny*By+nz*Ny;gz=nx*Tz+ny*Bz+nz*Nz
                if back:gx=-gx;gy=-gy;gz=-gz
                l=1./np.sqrt(gx*gx+gy*gy+gz*gz+1e-9);nor[yy,xx,0]=gx*l;nor[yy,xx,1]=gy*l;nor[yy,xx,2]=gz*l
                e=1.16 if back else 1.
                rgb[yy,xx,0]=tex[q,0]*r[15]*e;rgb[yy,xx,1]=tex[q,1]*r[16]*e;rgb[yy,xx,2]=tex[q,2]*r[17]*(e*1.08 if back else 1.)
class Lib:
    """Pictures of leaves in one long list."""
    def __init__(s):s.t=[];s.off=[];s.dim=[];s.n=0;s.by={}
    def add(s,name,L,mean=None):
        ids=[];
        if mean is not None:
            w0=np.concatenate([l['rgb'][l['a']>.6] for l in L]).mean(0);k=np.array(mean)/w0
        for l in L:
            h,w=l['a'].shape;rgb=l['rgb']
            if mean is not None:m=rgb[l['a']>.6].mean(0);rgb=rgb*(1+.65*(w0/m-1))
            if mean is not None:
                rgb=rgb*(k*.75+.25*k.mean()) if False else rgb*k
            t=np.concatenate([rgb,l['a'][...,None],l['n']],-1).reshape(-1,7).astype(np.float32);s.off.append(s.n);s.dim.append((h,w));s.t.append(t);ids.append(len(s.dim)-1);s.n+=len(t)
        s.by[name]=ids;return ids
    def done(s):s.tex=np.concatenate(s.t);s.o=np.array(s.off);s.d=np.array(s.dim)
def needle(w=9,h=64,rgb=(.05,.08,.03)):
    x=(np.arange(w)+.5)/w*2-1;y=1-(np.arange(h)+.5)/h;X,Y=np.meshgrid(x,y);wid=np.clip(1.05-np.maximum(0,(Y-.55)/.45)**2.4,.05,1)*np.clip(.62+Y*6,0,1);a=(abs(X)<wid)*1.;n=np.stack([X/np.maximum(wid,.05)*.85,0*X,np.sqrt(np.clip(1-(X*.85)**2,.1,1))],-1);c=np.ones((h,w,3))*np.array(rgb)*(1.06-.22*(abs(X)<.28))[...,None]*(.92+.16*Y)[...,None]
    return dict(rgb=c.astype(np.float32),a=a.astype(np.float32),n=n.astype(np.float32))
def stick(rgb):
    w,h=12,32;x=(np.arange(w)+.5)/w*2-1;X=np.repeat(x[None],h,0);rs=np.random.RandomState(1);c=np.ones((h,w,3))*np.array(rgb)*(.75+.5*rs.rand(h,w,1));n=np.stack([X*.95,0*X,np.sqrt(np.clip(1-X*X*.9,.05,1))],-1);return dict(rgb=c.astype(np.float32),a=np.ones((h,w),np.float32),n=n.astype(np.float32))
class Twig:
    def __init__(s,lib,seed,S):s.lib=lib;s.R=np.random.RandomState(seed);s.S=S;s.P=[]
    def quad(s,pic,foot,dirv,up,L,tint=(1,1,1),fold=.25,bend=.0,wide=1.):
        B=np.array(dirv,float);B/=np.linalg.norm(B);N=np.array(up,float);N=N-B*N.dot(B);N/=np.linalg.norm(N)+1e-9;T=np.cross(B,N);h,w=s.lib.dim[pic];W=L*w/h*wide
        s.P.append([pic,*foot,*T,*B,*N,W,L,*tint,fold,bend])
    def line(s,pts,r0,r1,pic):
        for i in range(len(pts)-1):
            a,b=np.array(pts[i]),np.array(pts[i+1]);d=b-a;l=np.linalg.norm(d);r=r0+(r1-r0)*i/max(1,len(pts)-1);h,w=s.lib.dim[pic];s.quad(pic,a-d*.06,d,(0,0,1),l*1.12,fold=0,wide=2*r/(l*1.12)*h/w)
    def bake(s,res=512,ss=4):
        if res>512:ss=2
        Q=np.array(s.P,np.float64);ex=max(np.abs(Q[:,1]+Q[:,7]*Q[:,14]).max(),np.abs(Q[:,1]).max())+.01*s.S;ey=(Q[:,2]+np.maximum(0,Q[:,8]*Q[:,14])).max();f=min(1.,.49*s.S/ex,.985*s.S/ey) if res<=512 else 1.;s.fit=f
        for p in s.P:
            for j in(1,2,3,13,14):p[j]*=f
        R=res*ss;rgb=np.zeros((R,R,3),np.float32);nor=np.zeros((R,R,3),np.float32);nor[...,2]=1;zb=np.full((R,R),-9.,np.float32);cnt=np.zeros((R,R),np.float32);P=np.array(s.P,np.float64)
        draw(P,s.lib.o,s.lib.d,s.lib.tex,rgb,nor,zb,cnt,R,s.S);return finish(rgb,nor,zb,cnt,res,ss,s.S)
def finish(rgb,nor,zb,cnt,res,ss,S,wrap=False):
    import cv2
    a=(zb>-8).astype(np.float32);b=lambda x:x.reshape(res,ss,res,ss,-1).mean((1,3));A=b(a)[...,0];W=np.maximum(A,1e-4)[...,None]
    # shade: how much lies in front of a point nearby
    k=int(S and .05/S*res*ss)|1;zf=np.where(a>0,zb,-.3).astype(np.float32);m=cv2.blur(np.maximum(zf,-.3),(k,k),borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT);ao=np.clip(1-np.maximum(0,m-zf)*9.,.25,1);thin=np.exp(-.85*np.maximum(0,cnt-1))
    c=b(rgb*a[...,None])/W;n=b(nor*a[...,None])/W;n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-6;o=b(ao*a)/W;t=b(thin*a)/W
    # colours run on into the gaps, so that smaller versions have no dark seams
    from scipy import ndimage as nd
    idx=nd.distance_transform_edt(A<.25,return_distances=False,return_indices=True);f=lambda x:x[idx[0],idx[1]]
    return dict(rgb=f(c)[::-1],a=A[::-1],n=f(n)[::-1],ao=f(o)[...,0][::-1],thin=f(t)[...,0][::-1])
