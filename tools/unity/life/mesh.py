"""Small mesh builder: corners (place, normal, material, picture place, colour) and triangles."""
import numpy as np,math
def nz(v):v=np.asarray(v,float);l=np.linalg.norm(v,axis=-1,keepdims=True);return v/np.maximum(l,1e-9)
class Mesh:
    def __init__(s):s.P=[];s.N=[];s.M=[];s.U=[];s.C=[];s.I=[];s.n=0
    def add(s,p,n,m,c,i,ao=1.,u=None):
        p=np.asarray(p,float).reshape(-1,3);k=len(p);n=np.broadcast_to(np.asarray(n,float),(k,3));c=np.asarray(c,float);c=np.broadcast_to(c,(k,3)) if c.ndim<2 else c;ao=np.broadcast_to(np.asarray(ao,float),(k,))
        s.P.append(p);s.N.append(nz(n));s.M.append(np.full(k,m,np.uint8));s.U.append(np.zeros((k,2)) if u is None else np.asarray(u,float));s.C.append(np.c_[c/255.,ao]);s.I.append(np.asarray(i,int)+s.n);s.n+=k
    def quad(s,a,b,c,d,m,col,n=None,ao=1.):
        """corners in order round the face; the side with the normal is the front"""
        a,b,c,d=[np.asarray(v,float) for v in(a,b,c,d)];g=nz(np.cross(b-a,d-a));g=g if n is None else np.asarray(n,float);w=np.cross(b-a,c-a)@g;s.add([a,b,c,d],g,m,col,[0,1,2,0,2,3] if w>0 else [0,2,1,0,3,2],ao)
    def box(s,x0,x1,y0,y1,z0,z1,m,col,skip='',R=None,o=(0,0,0),ao=1.):
        o=np.asarray(o,float);R=np.eye(3) if R is None else R;f=lambda *p:R@np.array(p,float)+o
        for k,n,q in(('r',(1,0,0),((x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0))),('l',(-1,0,0),((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0))),('t',(0,1,0),((x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1))),('b',(0,-1,0),((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1))),('f',(0,0,1),((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))),('k',(0,0,-1),((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)))):
            if k not in skip:s.quad(*[f(*p) for p in q],m,col,R@np.array(n,float),ao)
    def tube(s,a,b,r0,r1,m,col,k=10,cap=True,ao=1.):
        a,b=np.asarray(a,float),np.asarray(b,float);d=nz(b-a);e=nz(np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0)));f=np.cross(d,e);t=np.arange(k+1)/k*2*math.pi;n=e*np.cos(t)[:,None]+f*np.sin(t)[:,None];P=np.concatenate([a+n*r0,b+n*r1]);I=[]
        for i in range(k):I+=[i,k+1+i,i+1,i+1,k+1+i,k+2+i]
        q=np.array(I).reshape(-1,3);w=np.einsum('ij,ij->i',np.cross(P[q[:,1]]-P[q[:,0]],P[q[:,2]]-P[q[:,0]]),np.concatenate([n,n])[q[:,0]]);q[w<0]=q[w<0][:,[0,2,1]];s.add(P,np.concatenate([n,n]),m,col,q.ravel(),ao)
        if cap:
            for c,r,g in((a,r0,-d),(b,r1,d)):
                if r<.002:continue
                P=np.concatenate([[c],c+n[:-1]*r]);I=[]
                for i in range(k):I+=[0,1+i,1+(i+1)%k]
                q=np.array(I).reshape(-1,3);w=np.cross(P[q[:,1]]-P[q[:,0]],P[q[:,2]]-P[q[:,0]])@g;q[w<0]=q[w<0][:,[0,2,1]];s.add(P,g,m,col,q.ravel(),ao)
    def done(s):
        return tuple(np.concatenate(v).astype(t) for v,t in((s.P,'f4'),(s.N,'f4'),(s.M,'u1'),(s.U,'f4'),(s.C,'f4'),(s.I,'u4')))
